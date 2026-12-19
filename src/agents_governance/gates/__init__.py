# AUTO-GENERATED FILE — Regenerate with: make check
"""Agents Governance.gates package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from agents_governance.gates.strict_subprocess import (
        CommandError,
        capture_strict,
        describe,
        publish,
        run_main,
        run_strict,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "CommandError": ".strict_subprocess",
    "capture_strict": ".strict_subprocess",
    "describe": ".strict_subprocess",
    "publish": ".strict_subprocess",
    "run_main": ".strict_subprocess",
    "run_strict": ".strict_subprocess",
}
__all__ = (
    "CommandError",
    "capture_strict",
    "describe",
    "publish",
    "run_main",
    "run_strict",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
