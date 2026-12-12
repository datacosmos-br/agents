"""Test protocol definitions for agentsgovernance."""

from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_tests import p as test_p

from agents_governance import p as source_p


class TestsAgentsGovernanceProtocols(source_p):
    """Test protocol definitions for agentsgovernance."""

    class TestsAgentsGovernance(test_p.Tests):
        """Test namespace composed from shared and project contracts."""


p = TestsAgentsGovernanceProtocols

__all__: list[str] = ["TestsAgentsGovernanceProtocols", "p"]
