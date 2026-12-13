"""Typings facade for agents-governance: the ``t.AgentsGovernance`` namespace.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_core import FlextTypes


class AgentsGovernanceTypes(FlextTypes):
    """Typings facade; project aliases live under ``t.AgentsGovernance``."""

    class AgentsGovernance:
        """agents-governance type alias namespace."""


t = AgentsGovernanceTypes

__all__: list[str] = ["AgentsGovernanceTypes", "t"]
