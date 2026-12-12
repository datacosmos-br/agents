"""Test domain models for agentsgovernance."""

from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_tests import m as test_m

from agents_governance import m as source_m


class TestsAgentsGovernanceModels(source_m):
    """Test domain models for agentsgovernance."""

    class TestsAgentsGovernance(test_m.Tests):
        """Test namespace composed from shared and project contracts."""


m = TestsAgentsGovernanceModels

__all__: list[str] = ["TestsAgentsGovernanceModels", "m"]
