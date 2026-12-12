"""Test utility functions for agentsgovernance."""

from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_tests import u as test_u

from agents_governance import u as source_u


class TestsAgentsGovernanceUtilities(source_u):
    """Test utility functions for agentsgovernance."""

    class TestsAgentsGovernance(test_u.Tests):
        """Test namespace composed from shared and project contracts."""


u = TestsAgentsGovernanceUtilities

__all__: list[str] = ["TestsAgentsGovernanceUtilities", "u"]
