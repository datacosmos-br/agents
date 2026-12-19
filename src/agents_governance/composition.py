# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Composition root wiring governance gate ports and services."""

from __future__ import annotations

from pathlib import Path

from agents_governance.services.gates import (
    GateRunnerPort,
    GovernanceGatePorts,
    GovernanceGatesService,
)

_DEFAULT_ROOT = Path(__file__).resolve().parents[2]


def compose_gates_service(
    *,
    ports: GateRunnerPort | None = None,
    repository_root: Path | None = None,
) -> GovernanceGatesService:
    """Compose the governance gates service with its runtime port adapter.

    Returns:
        Configured governance gates service.

    """
    return GovernanceGatesService(
        ports=ports if ports is not None else GovernanceGatePorts(),
        repository_root=repository_root or _DEFAULT_ROOT,
    )
