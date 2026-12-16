"""Typed public fixtures and the root test-verb execution guard."""

# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT

from __future__ import annotations

import hashlib
import json
import os
import shutil
from collections.abc import Generator
from pathlib import Path
from typing import cast

import pytest

from agents_governance import GovernanceBundle, catalog_resources
from agents_governance.catalog_paths import CATALOG_PATHS

_BUNDLE = pytest.StashKey[GovernanceBundle]()


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config: pytest.Config) -> None:
    """Check the Testmon contract of the generated test verbs.

    Incremental workers may run a selection resolved by the controller.
    Full runs record the entire suite without selecting by impact.

    Raises:
        pytest.UsageError: If the requested mode and Testmon options disagree.

    """
    mode = os.environ.get("TESTMON_MODE")
    if mode not in {"full", "incremental"}:
        message = "tests must run through `make tests` or `make tests-full`"
        raise pytest.UsageError(message)
    if (
        not config.pluginmanager.hasplugin("pytest-testmon")
        or not config.getoption("testmon")
        or config.getoption("no-testmon")
    ):
        message = f"{mode} requires the active pytest-testmon plugin"
        raise pytest.UsageError(message)
    if mode == "full" and (
        not config.getoption("testmon_noselect")
        or config.getoption("testmon_forceselect")
        or config.getoption("testmon_nocollect")
    ):
        message = "tests-full must record every test with --testmon-noselect"
        raise pytest.UsageError(message)
    # Testmon tracks Python dependencies. Include the public catalog so edits
    # to shell scripts and prose also invalidate the affected environment.
    bundle = GovernanceBundle.load(config.rootpath)
    config.stash[_BUNDLE] = bundle
    identities = tuple(
        (item.relative_path, item.mode, item.sha256)
        for item in catalog_resources(bundle)
    )
    digest = hashlib.sha256(
        json.dumps(identities, separators=(",", ":")).encode("utf-8"),
    ).hexdigest()
    scope = config.getoption("environment_expression")
    config.option.environment_expression = f"{scope or mode}-{digest}"


@pytest.fixture(scope="session")
def governance_bundle(pytestconfig: pytest.Config) -> GovernanceBundle:
    """Return the validated snapshot used for test selection."""
    return pytestconfig.stash[_BUNDLE]


@pytest.fixture
def governance_source_fixture(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> Generator[Path]:
    """Copy only the package's configured data inputs into a test-owned root.

    Yields:
        The private copy of the declared bundle inputs.

    """
    root = tmp_path / "bundle"
    root.mkdir()
    try:
        for relative in CATALOG_PATHS:
            source = governance_bundle.root / relative
            target = root / relative
            if source.is_dir():
                shutil.copytree(source, target, symlinks=True)
            else:
                shutil.copy2(source, target, follow_symlinks=False)
        yield root
    finally:
        shutil.rmtree(root)


@pytest.fixture
def editable_bundle(governance_source_fixture: Path) -> GovernanceBundle:
    """Prepare a private source tree for mutation tests.

    Returns:
        The snapshot captured before the test changes its sources.

    """
    return GovernanceBundle.load(governance_source_fixture)


@pytest.fixture(params=[None, 0, 2])
def cli_return_code(request: pytest.FixtureRequest) -> int | None:
    """Return a controlled exit code for the public CLI boundary."""
    return cast(int | None, request.param)


@pytest.fixture(params=[False, True])
def cli_verbose(request: pytest.FixtureRequest) -> bool:
    """Return whether the CLI should expose the traceback."""
    return cast(bool, request.param)


@pytest.fixture(params=[("--help", 0), ("--invalid", 2)])
def cli_argument_case(request: pytest.FixtureRequest) -> tuple[str, int]:
    """Return a parser argument and its expected exit code."""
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
    """Return a SystemExit expression, status and expected summary."""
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
            ("USE WHEN a tarefa exigir a rotina.", True),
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
        pytest.param(
            ("DO NOT USE FOR: Use when executar a rotina.", False),
            id="nested-use-when-in-negative",
        ),
        pytest.param(
            ("DO NOT USE FOR: Use quando a tarefa exigir a rotina.", False),
            id="nested-use-quando-in-negative",
        ),
        pytest.param(
            ("DO NOT USE FOR: USE FOR: executar a rotina.", False),
            id="nested-use-for-in-negative",
        ),
        pytest.param(
            ("DO NOT USE FOR: .env com Use when executar a rotina.", False),
            id="nested-marker-after-dotfile",
        ),
        pytest.param(
            (
                ("DO NOT USE FOR: outro domínio; Use quando a tarefa exigir a rotina."),
                True,
            ),
            id="negative-then-positive-semicolon",
        ),
        pytest.param(
            (
                (
                    "DO NOT USE FOR: interpretar a expressão A | Use when executar a "
                    "rotina."
                ),
                False,
            ),
            id="nested-marker-after-technical-pipe",
        ),
        pytest.param(
            ("DO NOT USE FOR: outro domínio! Use when a tarefa exigir a rotina.", True),
            id="negative-then-positive-sentence",
        ),
        pytest.param(
            ("A rotina atende o pedido e Use quando a tarefa exigir a rotina.", True),
            id="positive-inline-prose",
        ),
        pytest.param(
            ("USE FOR: “erro de carga” aparecer no log.", True),
            id="positive-quoted-prose",
        ),
        pytest.param(
            (
                "USE FOR: \u00d7 ou ÷ aparecerem na expressão a revisar.",
                True,
            ),
            id="positive-unicode-operator-prose",
        ),
    ],
)
def skill_description_case(request: pytest.FixtureRequest) -> tuple[str, bool]:
    """Return a skill description and the expected activation verdict."""
    trigger, accepted = cast(tuple[str, bool], request.param)
    return f"Executa a operação descrita no contrato. {trigger}", accepted
