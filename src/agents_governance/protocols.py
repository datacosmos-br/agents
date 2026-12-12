"""Protocols facade for agents-governance: the ``p.AgentsGovernance`` namespace.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_core import FlextProtocols


class AgentsGovernanceProtocols(FlextProtocols):
    """Protocols facade; project protocols live under ``p.AgentsGovernance``."""

    class AgentsGovernance:
        """agents-governance protocol namespace."""


p = AgentsGovernanceProtocols

__all__: list[str] = ["AgentsGovernanceProtocols", "p"]
