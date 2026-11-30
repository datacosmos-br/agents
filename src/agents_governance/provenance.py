"""PEP 610 provenance: resolve version and source identity from installed metadata.

For a release wheel the distribution version equals the GitHub tag.  For an
editable / development install, ``direct_url.json`` records the source checkout
as a ``file://`` URL with ``dir_info.editable = true``.
"""

from __future__ import annotations

import json
import subprocess
from importlib.metadata import distribution
from pathlib import Path
from urllib.parse import unquote, urlparse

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
    """

    direct_url_text = distribution(_PACKAGE).read_text("direct_url.json")
    if direct_url_text is None:
        raise ValueError(
            "agents-governance installation has no PEP 610 direct_url.json"
        )
    direct_url = json.loads(direct_url_text)
    directory_info = direct_url.get("dir_info")
    if (
        not isinstance(directory_info, dict)
        or directory_info.get("editable") is not True
    ):
        raise ValueError(
            "agents-governance must be installed from an editable source "
            "checkout or a release wheel"
        )
    parsed = urlparse(direct_url["url"])
    if parsed.scheme != "file":
        raise ValueError("agents-governance editable source must use a file URL")
    return Path(unquote(parsed.path)).resolve(strict=True)


def published_sha() -> str | None:
    """Return the source checkout git HEAD SHA when available.

    For an editable / development install this is the published revision
    consumers bind acceptance to. A release wheel has no git checkout and
    returns ``None``.
    """

    try:
        root = source_root()
    except (ValueError, OSError):
        return None
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    sha = result.stdout.strip()
    return sha or None


__all__ = ("published_sha", "source_root", "version")
