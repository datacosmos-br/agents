# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Validate the same public helper import used by the evaluation resource."""

from __future__ import annotations

import asyncio
import importlib.util
import shutil
import sys
from pathlib import Path
from types import ModuleType

import pytest

from agents_governance import GovernanceBundle


@pytest.fixture
def connections(governance_bundle: GovernanceBundle, tmp_path: Path) -> ModuleType:
    """Load the exact packaged client into a private directory.

    Returns:
        The staged MCP client module.

    """
    skill = next(
        item for item in governance_bundle.skills if item.name == "mcp-builder"
    )
    resource = next(
        item for item in skill.resources if item.path.name == "connections.py"
    )
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    staged = scripts / resource.path.name
    shutil.copy2(resource.path, staged)
    assert staged.read_bytes() == resource.path.read_bytes()
    spec = importlib.util.spec_from_file_location("connections", staged)
    assert spec is not None
    assert spec.loader is not None
    connections = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(connections)
    return connections


@pytest.mark.slow
def test_optional_tool_description_is_not_normalized(
    connections: ModuleType,
    capfd: pytest.CaptureFixture[str],
) -> None:
    """Keep an absent description distinct from an explicit empty string."""
    server = Path(__file__).parent / "fixtures" / "mcp_metadata_server.py"

    async def list_metadata() -> list[dict[str, object]]:
        async with (
            asyncio.timeout(20),
            connections.create_connection(
                "stdio", command=sys.executable, args=[str(server)]
            ) as connection,
        ):
            return await connection.list_tools()

    metadata = {tool["name"]: tool for tool in asyncio.run(list_metadata())}
    assert "description" not in metadata["absent"]
    empty = metadata["empty"]["description"]
    assert isinstance(empty, str)
    assert not empty
    assert metadata["described"]["description"] == "Read metadata"
    assert "warning" not in capfd.readouterr().err.lower()
