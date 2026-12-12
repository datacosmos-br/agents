"""Utilities facade for agents-governance: the ``u.AgentsGovernance`` namespace.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_core import FlextUtilities


class AgentsGovernanceUtilities(FlextUtilities):
    """Utilities facade; project helpers live under ``u.AgentsGovernance``."""

    class AgentsGovernance:
        """agents-governance utility namespace."""


u = AgentsGovernanceUtilities

__all__: list[str] = ["AgentsGovernanceUtilities", "u"]
