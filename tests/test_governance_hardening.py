# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Regression tests for bundle hardening, capsule budget, and shallow clones."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from flext_infra import c, m, u

from agents_governance import (
    ApprovedArtifact,
    GovernanceBundle,
    RuleActivation,
    RuleSpec,
    audit_delivery,
    audit_precedence,
    render_capsule,
)

_DATED_OPERATOR_SLUG = re.compile(
    r"operator-(?:order|ruling|decision)-\d{4}-\d{2}-\d{2}"
)


def _git(root: Path, *arguments: str) -> None:
    u.Cli.run(
        (
            "git",
            "-C",
            str(root),
            "-c",
            "user.name=hardening-test",
            "-c",
            "user.email=hardening-test@example.invalid",
            "-c",
            "commit.gpgsign=false",
            *arguments,
        ),
        m.Cli.RunRequest(output=c.Cli.ProcessOutputMode.BYTES),
    ).unwrap()


def test_shallow_clone_falls_back_to_active_inventory_proof(tmp_path: Path) -> None:
    """Shallow clones lack full history and must not fail precedence audits."""
    origin = tmp_path / "origin"
    origin.mkdir()
    _git(origin, "init", "--quiet")
    (origin / "rules").mkdir()
    (origin / "rules" / "old.md").write_text("# Old\n", encoding="utf-8")
    _git(origin, "add", "rules/old.md")
    _git(origin, "commit", "--quiet", "-m", "add old rule")
    _git(origin, "rm", "--quiet", "rules/old.md")
    _git(origin, "commit", "--quiet", "-m", "retire old rule")

    shallow = tmp_path / "shallow"
    u.Cli.run(
        ("git", "clone", "--depth", "1", origin.as_uri(), str(shallow), "--quiet"),
        m.Cli.RunRequest(output=c.Cli.ProcessOutputMode.BYTES),
    ).unwrap()
    artifact = ApprovedArtifact(
        identity="rule:new",
        tags=("supersedes:rule:old",),
        source=shallow / "rules" / "new.md",
    )
    audit_precedence(shallow, (artifact,))


def test_central_capsule_fits_within_delivery_ceiling(
    governance_bundle: GovernanceBundle,
) -> None:
    """Rendered central AGENTS.md must fit inside budget minus restore reserve."""
    capsule = render_capsule(governance_bundle)
    central_chars = len(governance_bundle.law.prelude) + 1 + len(capsule.text)
    contract = governance_bundle.delivery.contract
    ceiling = contract.capsule_budget_chars - contract.restore_list_reserve_chars
    assert central_chars <= ceiling, (
        f"central AGENTS.md ({central_chars}) exceeds ceiling ({ceiling})"
    )
    assert "<!-- aihub.approval:" not in capsule.body


def test_bundle_load_rejects_oversized_rendered_capsule(
    governance_source_fixture: Path,
) -> None:
    """Reject a bundle whose real rendered central AGENTS.md exceeds ceiling."""
    cmd_dir = governance_source_fixture / "commands" / "inspection"
    for idx in range(70):
        slug = f"extra-diagnostic-command-{idx:02d}"
        (cmd_dir / f"{slug}.md").write_text(
            "---\n"
            f"name: {slug}\n"
            'description: "Verify command budget enforcement."\n'
            "metadata:\n"
            '  aihub.tags: \'["decision:ADR-0038","effective:2026-12-01",'
            '"route:agent"]\'\n'
            "---\n\nRun check.\n",
            encoding="utf-8",
        )
    with pytest.raises(ValueError, match=r"rendered central AGENTS\.md exceeds"):
        GovernanceBundle.load(governance_source_fixture)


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
    with pytest.raises(ValueError, match="non-bootstrap rules must not declare"):
        audit_delivery(
            governance_bundle.config,
            governance_bundle.law,
            (*governance_bundle.rules, orphan),
            governance_bundle.skills,
        )


def test_capsule_summaries_contain_no_dated_operator_slugs(
    governance_bundle: GovernanceBundle,
) -> None:
    """Law 12 forbids dated operator slugs inside always-on capsule summaries."""
    for rule in governance_bundle.rules:
        if rule.capsule_summary is None:
            continue
        assert not _DATED_OPERATOR_SLUG.search(rule.capsule_summary), (
            f"{rule.identity} capsule_summary contains dated operator slug"
        )


def test_rules_reject_dated_operator_slugs_in_capsule_summary(tmp_path: Path) -> None:
    """Rule parser must reject dated operator slugs inside capsule_summary."""
    rule_dir = tmp_path / "rules" / "workflow"
    rule_dir.mkdir(parents=True)
    rule_path = rule_dir / "dated.md"
    rule_path.write_text(
        "---\ndescription: Test rule\ncapsule_summary: >-\n"
        "  Summary (operator-order-2026-12-01-test).\n---\n\n# Rule\n\nBody.\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="dated operator slugs"):
        RuleSpec(
            path=rule_path,
            identity="workflow/dated",
            description="Test rule",
            activation=RuleActivation.ALWAYS,
            globs=(),
            references=(),
            body="Body.",
            capsule_summary="Summary (operator-order-2026-12-01-test).",
        )


def test_no_broken_gc_mail_skill_reference_in_rules(
    governance_bundle: GovernanceBundle,
) -> None:
    """Rules must not reference removed skill `gc-mail`."""
    for rule in governance_bundle.rules:
        assert "skill `gc-mail`" not in rule.body, (
            f"{rule.identity} still references removed skill `gc-mail`"
        )


def test_observable_runtime_rule_is_path_scoped(
    governance_bundle: GovernanceBundle,
) -> None:
    """Keep testing/observable-runtime path-scoped to test files."""
    by_id = {rule.identity: rule for rule in governance_bundle.rules}
    rule = by_id["testing/observable-runtime"]
    assert rule.activation is RuleActivation.PATH_SCOPED
    assert rule.globs


def test_data_integrity_rule_is_portuguese(
    governance_bundle: GovernanceBundle,
) -> None:
    """Law 12 requires rule bodies to use Portuguese unless declared otherwise."""
    by_id = {rule.identity: rule for rule in governance_bundle.rules}
    rule = by_id["architecture/data-integrity"]
    assert "## Regra" in rule.body
    assert "## Rule" not in rule.body
