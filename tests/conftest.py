"""Typed public fixtures and the root test-verb execution guard."""

# Copyright 2026 Datacosmos.

from __future__ import annotations

import os
import subprocess
import tomllib
from pathlib import Path
from typing import cast

import pytest

from agents_governance import GovernanceBundle


def pytest_configure(config: pytest.Config) -> None:
    """Reject every pytest path outside the root test verbs.

    ``make test`` runs with testmon against its default database;
    ``make test-full`` disables its plugin, so the optional plugin flag is absent.
    """

    mode = os.environ.get("TESTMON_MODE")
    if mode not in {"full", "incremental"}:
        raise pytest.UsageError(
            "tests must run through `make test` or `make test-full`"
        )
    incremental = mode == "incremental"
    if config.pluginmanager.hasplugin("pytest-testmon") is not incremental:
        raise pytest.UsageError(f"testmon plugin is not canonical for {mode}")
    if bool(config.getoption("testmon", default=False)) is not incremental:
        raise pytest.UsageError(f"testmon activation is not canonical for {mode}")


@pytest.fixture(scope="session")
def governance_bundle() -> GovernanceBundle:
    """Load the same immutable public facade used by every consumer."""

    return GovernanceBundle.load()


@pytest.fixture
def governance_source_fixture(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> Path:
    """Copy only the package's configured data inputs into a test-owned root."""
    repository = Path(__file__).resolve().parents[1]
    configuration = tomllib.loads((repository / "pyproject.toml").read_text())
    inputs = configuration["tool"]["hatch"]["build"]["targets"]["wheel"][
        "force-include"
    ]
    root = tmp_path / "bundle"
    root.mkdir()
    subprocess.run(
        ("cp", "-a", "--reflink=auto", "--parents", "--", *inputs, str(root)),
        cwd=governance_bundle.root,
        check=True,
    )
    return root


@pytest.fixture(params=[None, 0, 2])
def cli_return_code(request: pytest.FixtureRequest) -> int | None:
    """Controlled return values at the public CLI boundary."""
    return cast(int | None, request.param)


@pytest.fixture(params=[False, True])
def cli_verbose(request: pytest.FixtureRequest) -> bool:
    """Both supported traceback modes."""
    return cast(bool, request.param)


@pytest.fixture(params=[("--help", 0), ("--invalid", 2)])
def cli_argument_case(request: pytest.FixtureRequest) -> tuple[str, int]:
    """Native argument-parser success and failure scenarios."""
    return cast(tuple[str, int], request.param)


@pytest.fixture(
    params=[
        ("None", 0, ""),
        ("0", 0, ""),
        ("2", 2, "exit 2"),
        ("''", 1, "exit 1: "),
        ("0.0", 1, "exit 1: 0.0"),
        ("'motivo'", 1, "exit 1: motivo"),
    ],
)
def cli_system_exit_case(request: pytest.FixtureRequest) -> tuple[str, int, str]:
    """Native SystemExit status and its expected public failure summary."""
    return cast(tuple[str, int, str], request.param)


@pytest.fixture(
    params=[
        pytest.param(
            ("USE FOR: executar a rotina solicitada.", True),
            id="use-for",
        ),
        pytest.param(
            ("use quando a tarefa exigir a rotina.", True),
            id="use-quando-case-insensitive",
        ),
        pytest.param(
            ("USE WHEN the task requires the routine.", True),
            id="use-when-case-insensitive",
        ),
        pytest.param(
            ("USE FOR: executar a rotina. DO NOT USE FOR: outro domínio.", True),
            id="positive-then-negative",
        ),
        pytest.param(
            ("DO NOT USE FOR: outro domínio. use for: executar a rotina.", True),
            id="negative-then-positive",
        ),
        pytest.param(
            ("DO NOT USE FOR: qualquer tarefa.", False),
            id="negative-only",
        ),
        pytest.param(
            ("do  not  use for: qualquer tarefa.", False),
            id="negative-only-spaced-case-insensitive",
        ),
        pytest.param(
            ("USE FOR:", False),
            id="empty-use-for",
        ),
        pytest.param(
            ("Use quando", False),
            id="empty-use-quando",
        ),
        pytest.param(
            ("Use when", False),
            id="empty-use-when",
        ),
        pytest.param(
            ("USE FOR: DO NOT USE FOR: qualquer tarefa.", False),
            id="empty-positive-before-negative",
        ),
        pytest.param(
            ("Use quando DO NOT USE FOR: qualquer tarefa.", False),
            id="empty-prose-before-negative",
        ),
        pytest.param(
            ("USE FOR: Use quando", False),
            id="only-empty-positive-markers",
        ),
        pytest.param(
            ("Use antes de executar uma operação.", False),
            id="unsupported-antes",
        ),
        pytest.param(
            ("Use em qualquer cenário.", False),
            id="unsupported-em",
        ),
        pytest.param(
            ("Use no domínio atual.", False),
            id="unsupported-no",
        ),
        pytest.param(
            ("Use before executing an operation.", False),
            id="unsupported-before",
        ),
        pytest.param(
            ("A tarefa tem somente uma descrição genérica.", False),
            id="no-trigger",
        ),
    ],
)
def skill_description_case(request: pytest.FixtureRequest) -> tuple[str, bool]:
    """Descriptions accepted or rejected by the approved activation contract."""
    trigger, accepted = cast(tuple[str, bool], request.param)
    return f"Executa a operação descrita no contrato. {trigger}", accepted
