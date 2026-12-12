"""Test constants for agentsgovernance."""

from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_tests import c as test_c

from agents_governance import c as source_c


class TestsAgentsGovernanceConstants(source_c):
    """Test constants for agentsgovernance."""

    class TestsAgentsGovernance(test_c.Tests):
        """Test namespace composed from shared and project contracts."""


c = TestsAgentsGovernanceConstants

__all__: list[str] = ["TestsAgentsGovernanceConstants", "c"]
