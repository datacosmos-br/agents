"""The governance catalog's packaged paths: one declaration, read by path.

Dependency-free by contract: the Hatch build hook loads this module from its
source file inside the build environment, where the package is not installed.
The catalog reader consumes the same declaration (ADR-0044: the generated
pyproject owns the build tables; this repository owns only its data set).

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

CATALOG_PREFIX = "agents_governance/_data"
"""Wheel location of the bundled catalog, relative to the wheel root."""

CATALOG_PATHS: tuple[str, ...] = (
    "config",
    "skills",
    "rules",
    "commands",
    "evals",
    "agents",
    "docs/adr",
    "docs/research",
    "AGENTS.md",
    "README.md",
    "docs/security",
    "pyproject.toml",
)
"""Repository-relative catalog inputs, in their historical enrollment order."""

__all__ = ("CATALOG_PATHS", "CATALOG_PREFIX")
