# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Prove the CLI/API boundary gate on its packaged catalog and fixtures."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import pytest
import yaml

from agents_governance.cli_api_boundary import (
    BoundaryConfig,
    BoundaryFinding,
    SubprocessAstGrep,
    scan,
)

_REPO_ROOT = Path(__file__).resolve().parent.parent
_FIXTURES = Path(__file__).resolve().parent / "fixtures" / "cli_api_boundary"
_CATALOG = (
    _REPO_ROOT
    / "skills"
    / "framework"
    / "flext-cli"
    / "references"
    / "cli-api-boundary"
)


def _materialize(name: str, destination: Path) -> Path:
    target = destination / name
    for source in sorted((_FIXTURES / name).rglob("*.py.fixture")):
        relative = source.relative_to(_FIXTURES / name)
        written = target / relative.with_name(relative.name.removesuffix(".fixture"))
        written.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, written)
    return target


def _run(name: str, destination: Path) -> tuple[BoundaryFinding, ...]:
    assert shutil.which("ast-grep"), "ast-grep is declared in the project toolchain"
    population = _materialize(name, destination)
    return scan(
        population,
        catalog_root=_REPO_ROOT,
        runner=SubprocessAstGrep(),
    )


def test_config_declares_every_packaged_rule() -> None:
    """Every shipped rule file is declared by the generic config."""
    config = BoundaryConfig.load(_CATALOG / "config.yaml")
    for rule_file in sorted((_CATALOG / "rules").glob("*.yml")):
        document: Any = yaml.safe_load(rule_file.read_text(encoding="utf-8"))
        assert document["id"] in config.rules, rule_file.name


def test_scope_rejects_scalar_before_scanning(tmp_path: Path) -> None:
    """Report the malformed scope at the configuration boundary."""
    source = _CATALOG / "config.yaml"
    config = BoundaryConfig.load(source)
    code, scope = next(iter(config.rules.items()))
    document = yaml.safe_load(source.read_text(encoding="utf-8"))
    document["rules"][code]["applies_to"] = scope.applies_to[0]
    invalid = tmp_path / source.name
    invalid.write_text(yaml.safe_dump(document), encoding="utf-8")
    with pytest.raises(TypeError, match="applies_to") as error:
        BoundaryConfig.load(invalid)
    assert code in str(error.value)


def test_gate_accepts_conforming_fixture(tmp_path: Path) -> None:
    """A conforming CLI/API tree produces no finding."""
    assert _run("conforming", tmp_path) == ()


def test_gate_rejects_every_violation_class(tmp_path: Path) -> None:
    """The violating tree reports exactly the declared violation classes."""
    findings = _run("violating", tmp_path)
    config = BoundaryConfig.load(_CATALOG / "config.yaml")
    assert {finding.code for finding in findings} == config.rules.keys()
