# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""The checkout a repository gate operates on.

Stdlib-only by design: the docs gate must run without project provisioning.
Gates that read the checkout (``docs/``, ``rules/``, ...) are invoked from it,
so the working directory is the checkout; the package location is not, because
a non-editable install lives in ``site-packages``.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

_PROJECT = "agents-governance"


def checkout_root() -> Path:
    """Return the working directory, proven to be a checkout of this repository.

    Raises:
        ValueError: The working directory is not a checkout of this project.

    """
    root = Path.cwd().resolve()
    pyproject = root / "pyproject.toml"
    if not pyproject.is_file() or not (root / "docs").is_dir():
        msg = (
            f"{root} is not a {_PROJECT} checkout (needs pyproject.toml and docs/); "
            "run this command from the repository root"
        )
        raise ValueError(msg)
    name = (
        tomllib
        .loads(pyproject.read_text(encoding="utf-8"))
        .get("project", {})
        .get("name")
    )
    if name != _PROJECT:
        msg = f"{pyproject} names project {name!r}, expected {_PROJECT!r}"
        raise ValueError(msg)
    return root
