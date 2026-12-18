"""Regression tests for governance bundle hardening, capsule budget, and shallow clones.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from agents_governance.approvals import _history_available
from agents_governance.bundle import GovernanceBundle
from agents_governance.capsule import render_capsule
from agents_governance.delivery import audit_delivery
from agents_governance.rules import RuleActivation, RuleSpec


def test_history_available_returns_false_for_shallow_clone(tmp_path: Path) -> None:
    """Shallow clones lack full history and must not crash GovernanceBundle.load()."""
    origin = tmp_path / "origin"
    origin.mkdir()
    subprocess.run(["git", "init", "--quiet"], cwd=origin, check=True)
    subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "--allow-empty", "-m", "one", "--quiet"],
        cwd=origin,
        check=True,
    )
    subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "--allow-empty", "-m", "two", "--quiet"],
        cwd=origin,
        check=True,
    )
    shallow = tmp_path / "shallow"
    subprocess.run(
        ["git", "clone", "--depth", "1", f"file://{origin}", str(shallow), "--quiet"],
        check=True,
    )
    assert _history_available(shallow) is False


def test_central_capsule_fits_within_delivery_ceiling(
    governance_bundle: GovernanceBundle,
) -> None:
    """Rendered central AGENTS.md (prelude + capsule) must fit inside budget - reserve."""
    capsule = render_capsule(governance_bundle)
    central_chars = len(governance_bundle.law.prelude) + 1 + len(capsule.text)
    contract = governance_bundle.delivery.contract
    ceiling = contract.capsule_budget_chars - contract.restore_list_reserve_chars
    assert central_chars <= ceiling, (
        f"central AGENTS.md ({central_chars} chars) exceeds ceiling ({ceiling} chars)"
    )


def test_audit_delivery_rejects_orphan_capsule_summary(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Non-bootstrap rules must not declare capsule_summary."""
    orphan = RuleSpec(
        path=tmp_path / "rules" / "workflow" / "orphan.md",
        identity="workflow/orphan",
        description="Orphan summary rule",
        activation=RuleActivation.ALWAYS,
        globs=(),
        references=(),
        body="Body text.",
        tags=("decision:ADR-0038", "effective:2026-12-01", "route:both"),
        capsule_summary="Orphan summary that is never rendered.",
    )
    with pytest.raises(ValueError, match="non-bootstrap rules must not declare capsule_summary"):
        audit_delivery(
            governance_bundle.config,
            governance_bundle.law,
            (*governance_bundle.rules, orphan),
            governance_bundle.skills,
        )


def test_no_broken_gc_mail_skill_reference_in_rules(
    governance_bundle: GovernanceBundle,
) -> None:
    """Rules must not reference removed skill `gc-mail`."""
    for rule in governance_bundle.rules:
        assert "skill `gc-mail`" not in rule.body, (
            f"{rule.identity} still references removed skill `gc-mail`"
        )
