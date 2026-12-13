# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""PEP 610 provenance: resolve version and source identity from installed metadata.

For a release wheel the distribution version equals the GitHub tag.  For an
editable / development install, ``direct_url.json`` records the source checkout
as a ``file://`` URL with ``dir_info.editable = true``.
"""

from __future__ import annotations

import json
from importlib.metadata import distribution
from pathlib import Path
from urllib.parse import unquote, urlparse

from agents_governance._git import checked_git

_PACKAGE = "agents-governance"


def version() -> str:
    """Return the installed distribution version (= release tag)."""
    return distribution(_PACKAGE).version


def source_root() -> Path:
    """Return the physical source root for an editable / development install.

    A release wheel never reaches this path because :func:`resources.resource_root`
    returns the bundled ``_data`` directory first.  This function is only the
    explicit editable-install path, where ``direct_url.json`` must record a
    ``file://`` source with ``dir_info.editable = true``.

    Raises:
        ValueError: The installation metadata does not identify a local source tree.

    """
    direct_url_text = distribution(_PACKAGE).read_text("direct_url.json")
    if direct_url_text is None:
        msg = "agents-governance installation has no PEP 610 direct_url.json"
        raise ValueError(msg)
    direct_url = json.loads(direct_url_text)
    directory_info = direct_url.get("dir_info")
    if (
        not isinstance(directory_info, dict)
        or directory_info.get("editable") is not True
    ):
        msg = (
            "agents-governance must be installed from an editable source "
            "checkout or a release wheel"
        )
        raise ValueError(msg)
    parsed = urlparse(direct_url["url"])
    if parsed.scheme != "file":
        msg = "agents-governance editable source must use a file URL"
        raise ValueError(msg)
    return Path(unquote(parsed.path)).resolve(strict=True)


def published_sha() -> str | None:
    """Return the source checkout git HEAD SHA of an editable install.

    An install without PEP 610 ``direct_url.json``, or whose record names an
    archive or VCS source, is not editable and returns ``None``. Unreadable or
    malformed metadata and every failure of an editable install escape with
    their cause.

    Git failures propagate as ``ChildProcessError`` for editable installs.

    Raises:
        TypeError: The PEP 610 directory flags have invalid types.

    """
    record = next(
        (
            entry
            for entry in distribution(_PACKAGE).files or ()
            if entry.name == "direct_url.json" and entry.parent.suffix == ".dist-info"
        ),
        None,
    )
    if record is None:
        return None
    direct_url = json.loads(Path(record.locate()).read_text(encoding="utf-8"))
    if "dir_info" not in direct_url:
        return None
    directory_info = direct_url["dir_info"]
    if not isinstance(directory_info, dict):
        msg = "PEP 610 dir_info must be an object"
        raise TypeError(msg)
    editable = directory_info.get("editable", False)
    if not isinstance(editable, bool):
        msg = "PEP 610 dir_info.editable must be a boolean"
        raise TypeError(msg)
    if not editable:
        return None
    return checked_git(source_root(), "rev-parse", "HEAD").strip()


__version__ = version()

__all__ = ("__version__", "published_sha", "source_root", "version")
