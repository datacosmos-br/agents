"""Models facade for agents-governance: the ``m.AgentsGovernance`` namespace.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_core import FlextModels


class AgentsGovernanceModels(FlextModels):
    """Models facade; project models live under ``m.AgentsGovernance``."""

    class AgentsGovernance:
        """agents-governance model namespace."""


m = AgentsGovernanceModels

__all__: list[str] = ["AgentsGovernanceModels", "m"]
