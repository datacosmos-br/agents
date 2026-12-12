"""Constants facade for agents-governance: the ``c.AgentsGovernance`` namespace.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_core import FlextConstants


class AgentsGovernanceConstants(FlextConstants):
    """Constants facade; project constants live under ``c.AgentsGovernance``."""

    class AgentsGovernance:
        """agents-governance constants namespace."""


c = AgentsGovernanceConstants

__all__: list[str] = ["AgentsGovernanceConstants", "c"]
