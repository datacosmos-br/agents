"""Test type aliases for agentsgovernance."""

from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_tests import t as test_t

from agents_governance import t as source_t


class TestsAgentsGovernanceTypes(source_t):
    """Test type aliases for agentsgovernance."""

    class TestsAgentsGovernance(test_t.Tests):
        """Test namespace composed from shared and project contracts."""


t = TestsAgentsGovernanceTypes

__all__: list[str] = ["TestsAgentsGovernanceTypes", "t"]
