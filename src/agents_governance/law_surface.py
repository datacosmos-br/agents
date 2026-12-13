# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Canonical strict-prelude semantic source."""

from __future__ import annotations

import hashlib
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from agents_governance.resources import CatalogResource, source_text

PRELUDE_START = "<!-- AIHUB-INVIOLABLE-LAW-PRELUDE v1 -->"
PRELUDE_END = "<!-- /AIHUB-INVIOLABLE-LAW-PRELUDE -->"


@dataclass(frozen=True)
class LawSurface:
    """Exact Agents-owned prelude exposed to a delivery consumer."""

    prelude: str
    digest: str

    @classmethod
    def load(
        cls, root: Path, *, captured: Mapping[Path, CatalogResource] | None = None
    ) -> LawSurface:
        """Load the canonical law prelude and calculate its digest.

        Returns:
            The exact prelude and its SHA-256 digest.

        Raises:
            ValueError: The prelude markers or following blank line are invalid.

        """
        source = root / "AGENTS.md"
        content = source_text(source, captured)
        if not content.startswith(PRELUDE_START + "\n"):
            msg = f"canonical AGENTS.md must start with {PRELUDE_START}: {source}"
            raise ValueError(msg)
        end = content.find(PRELUDE_END)
        if end < 0:
            msg = f"canonical AGENTS.md is missing {PRELUDE_END}: {source}"
            raise ValueError(msg)
        boundary = end + len(PRELUDE_END)
        prelude = content[:boundary] + "\n"
        if content[boundary : boundary + 2] != "\n\n":
            msg = f"canonical law prelude must be followed by one blank line: {source}"
            raise ValueError(msg)
        return cls(prelude, hashlib.sha256(prelude.encode()).hexdigest())


__all__ = ("PRELUDE_END", "PRELUDE_START", "LawSurface")
