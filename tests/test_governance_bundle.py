"""Observable contract tests for the public semantic bundle facade."""

# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT

from __future__ import annotations

import asyncio
import hashlib
import json
import stat
import sys
from dataclasses import replace
from importlib.metadata import distribution
from pathlib import Path

import pytest
from flext_infra import c, m, u

from agents_governance import (
    BUNDLE_SCHEMA_VERSION,
    CAPSULE_MARKER,
    CatalogResource,
    EvalPolicy,
    GovernanceBundle,
    SkillCategory,
    __version__,
    catalog_resources,
    published_sha,
    render_capsule,
)
from agents_governance.delivery import DeliveryContract
from agents_governance.frontmatter import parse_frontmatter
from agents_governance.resources import bytecode_cache
from agents_governance.skill_resources import ResourcePolicy

pytestmark = pytest.mark.slow


def test_public_bundle_is_complete_and_versioned(
    governance_bundle: GovernanceBundle,
) -> None:
    """Expose the installed version and every required catalog section."""
    assert governance_bundle.schema_version == BUNDLE_SCHEMA_VERSION
    assert governance_bundle.distribution_version == __version__
    assert isinstance(governance_bundle.eval_policy, EvalPolicy)
    assert governance_bundle.root.is_dir()
    assert governance_bundle.skills
    assert governance_bundle.commands
    assert governance_bundle.agents
    assert governance_bundle.rules
    assert governance_bundle.config.guarantees
    assert governance_bundle.law.prelude


def test_public_capsule_is_content_addressed(
    governance_bundle: GovernanceBundle,
) -> None:
    """Bind the capsule header to the exact body and enrolled rules."""
    capsule = render_capsule(governance_bundle)

    assert capsule.header == f"<!-- {CAPSULE_MARKER} sha256:{capsule.digest} -->"
    assert capsule.text == f"{capsule.header}\n{capsule.body}\n"
    assert hashlib.sha256(capsule.body.encode("utf-8")).hexdigest() == capsule.digest
    assert "AI Hub owns publication and provider activation." in capsule.body
    for identity in governance_bundle.config.bootstrap_rules:
        assert f"## Rule `{identity}`" in capsule.body


def test_public_inventories_have_unique_physical_owners(
    governance_bundle: GovernanceBundle,
) -> None:
    """Require distinct physical paths for every declared owner."""
    skills = {skill.name: skill.directory for skill in governance_bundle.skills}
    commands = {command.name: command.path for command in governance_bundle.commands}
    agents = {agent.name: agent.path for agent in governance_bundle.agents}
    rules = {rule.identity: rule.path for rule in governance_bundle.rules}

    assert len(skills) == len(governance_bundle.skills)
    assert len(commands) == len(governance_bundle.commands)
    assert len(agents) == len(governance_bundle.agents)
    assert len(rules) == len(governance_bundle.rules)
    assert all(path.is_dir() and not path.is_symlink() for path in skills.values())
    assert all(path.is_file() and not path.is_symlink() for path in commands.values())
    assert all(path.is_file() and not path.is_symlink() for path in agents.values())
    assert all(path.is_file() and not path.is_symlink() for path in rules.values())


def test_distribution_exposes_no_runtime_executable() -> None:
    """Keep runtime entry points outside the governance package."""
    metadata = distribution("agents-governance")
    assert not metadata.entry_points


def test_neutral_catalog_excludes_repository_local_instructions(
    governance_source_fixture: Path,
) -> None:
    """Publish only the neutral prelude and capsule in AGENTS.md."""
    root = governance_source_fixture
    instructions = root / "AGENTS.md"
    local_instruction = "Repository-local instruction: do not publish this sentence."
    instructions.write_text(
        instructions.read_text() + "\n" + local_instruction + "\n",
        encoding="utf-8",
    )
    bundle = GovernanceBundle.load(root)
    resources = catalog_resources(bundle)
    assert bundle.catalog_inputs == resources
    identities = [resource.relative_path for resource in resources]
    assert identities == sorted(set(identities))
    neutral = next(
        item.content for item in resources if item.relative_path == "AGENTS.md"
    )
    assert local_instruction.encode() not in neutral
    assert bundle.law.prelude.encode() in neutral
    assert CAPSULE_MARKER.encode() in neutral


def test_catalog_retains_bootstrap_rule_bytes_and_mode_after_source_edit(
    governance_source_fixture: Path,
) -> None:
    """Retain the loaded rule snapshot until the next explicit reload."""
    root = governance_source_fixture
    bundle = GovernanceBundle.load(root)
    original = catalog_resources(bundle)
    by_identity = {resource.relative_path: resource for resource in original}
    rule = next(
        rule
        for rule in bundle.rules
        if rule.identity == bundle.config.bootstrap_rules[0]
    )
    identity = rule.path.relative_to(root).as_posix()
    metadata, body = parse_frontmatter(rule.path)
    summary = "The revised rule summary belongs to the next loaded snapshot."
    metadata["capsule_summary"] = summary
    rule.path.write_text(
        f"---\n{json.dumps(metadata)}\n---\n\n{body}", encoding="utf-8"
    )
    rule.path.chmod(by_identity[identity].mode ^ stat.S_IROTH)

    assert catalog_resources(bundle) == original
    assert summary.encode() not in by_identity["AGENTS.md"].content
    assert by_identity[identity].content != rule.path.read_bytes()
    assert by_identity[identity].mode != stat.S_IMODE(rule.path.stat().st_mode)
    updated = {
        resource.relative_path: resource
        for resource in catalog_resources(GovernanceBundle.load(root))
    }
    assert summary.encode() in updated["AGENTS.md"].content
    assert updated[identity].content == rule.path.read_bytes()
    assert updated[identity].mode == stat.S_IMODE(rule.path.stat().st_mode)


def test_catalog_retains_inventory_when_a_skill_resource_is_added_after_load(
    governance_source_fixture: Path,
) -> None:
    """Enroll files added after loading only in the next snapshot."""
    root = governance_source_fixture
    bundle = GovernanceBundle.load(root)
    original = catalog_resources(bundle)
    added = bundle.skills[0].directory / "references" / "catalog-snapshot-probe.md"
    added.parent.mkdir(exist_ok=True)
    added.write_text("Added after the first snapshot.\n", encoding="utf-8")
    policy = ResourcePolicy.parse(
        json.loads((root / "config/skills.json").read_text())["resources"]
    )
    added.chmod(policy.file_mode)
    identity = added.relative_to(root).as_posix()

    assert catalog_resources(bundle) == original
    assert identity not in {resource.relative_path for resource in original}
    updated = {
        resource.relative_path: resource
        for resource in catalog_resources(GovernanceBundle.load(root))
    }
    assert updated[identity].content == added.read_bytes()
    assert updated[identity].mode == policy.file_mode
    assert len(updated) == len(original) + 1


def test_catalog_ignores_python_bytecode_caches_in_skill_bundles(
    governance_source_fixture: Path,
) -> None:
    """An installer that compiles bundled scripts adds no catalog resource."""
    root = governance_source_fixture
    bundle = GovernanceBundle.load(root)
    original = catalog_resources(bundle)
    cache = (
        bundle.skills[0].directory / "scripts" / "__pycache__" / "probe.cpython-313.pyc"
    )
    cache.parent.mkdir(parents=True)
    # The CPython 3.13 bytecode magic: not UTF-8, as in an installed wheel.
    cache.write_bytes(b"\xf3\r\r\n" + bytes(12))

    loaded = catalog_resources(GovernanceBundle.load(root))

    assert loaded == original
    assert all("__pycache__" not in resource.relative_path for resource in loaded)


@pytest.mark.parametrize("identity", ["../escape", "/escape"])
def test_public_catalog_record_rejects_invalid_identity(
    governance_bundle: GovernanceBundle,
    identity: str,
) -> None:
    """Reject absolute paths and paths that escape the catalog root."""
    original: CatalogResource = catalog_resources(governance_bundle)[0]
    with pytest.raises(ValueError, match="catalog path must be portable and relative"):
        replace(original, relative_path=identity)


@pytest.mark.parametrize("mode", [-1, stat.S_IFREG, True])
def test_public_catalog_record_rejects_invalid_mode(
    governance_bundle: GovernanceBundle,
    mode: int,
) -> None:
    """Require integer permission bits without file-type flags."""
    original = catalog_resources(governance_bundle)[0]
    with pytest.raises(ValueError, match="mode must contain permission bits only"):
        replace(original, mode=mode)


def test_public_catalog_record_rejects_inconsistent_digest(
    governance_bundle: GovernanceBundle,
) -> None:
    """Verify the digest against the exact immutable payload."""
    original = catalog_resources(governance_bundle)[0]
    with pytest.raises(ValueError, match="digest must match its immutable bytes"):
        replace(original, sha256="inconsistent digest")


def test_untyped_python_consumer_cannot_supply_mutable_catalog_bytes() -> None:
    """Reject mutable bytes even when a caller bypasses static typing."""
    consumer = (
        "from agents_governance import CatalogResource\n"
        "from hashlib import sha256\n"
        "from stat import S_IRUSR\n"
        "from unittest import TestCase\n"
        "payload = bytearray(b'mutable content')\n"
        "with TestCase().assertRaises(TypeError):\n"
        "    CatalogResource('entry.md', payload, S_IRUSR, "
        "sha256(payload).hexdigest())\n"
    )
    u.Cli.run(
        [sys.executable, "-I", "-c", consumer],
        m.Cli.RunRequest(output=c.Cli.ProcessOutputMode.INHERIT),
    ).unwrap()


def test_catalog_rejects_a_real_symlink_substitution(
    governance_source_fixture: Path,
    tmp_path: Path,
) -> None:
    """Preserve the snapshot and reject a symlink on the next load."""
    bundle = GovernanceBundle.load(governance_source_fixture)
    original = catalog_resources(bundle)
    foreign = tmp_path / "foreign.md"
    foreign.write_text("Foreign content must not enter the catalog.", encoding="utf-8")
    enrolled = bundle.root / "README.md"
    enrolled.unlink()
    enrolled.symlink_to(foreign)
    assert catalog_resources(bundle) == original
    with pytest.raises(ValueError, match="physical"):
        GovernanceBundle.load(governance_source_fixture)


def test_project_distributed_metadata_is_portable(
    governance_source_fixture: Path,
) -> None:
    """Structured metadata keys and semantic tags are not host references."""
    root = governance_source_fixture
    skill = next(
        record
        for record in GovernanceBundle.load(root).skills
        if record.category is SkillCategory.PROJECT_WIDE
    )
    header = (skill.directory / "SKILL.md").read_text(encoding="utf-8")
    assert "aihub.tags" in header


def test_project_distributed_body_reference_is_rejected(
    governance_source_fixture: Path,
) -> None:
    """A host path in distributed prose stays non-portable."""
    root = governance_source_fixture
    skill = next(
        record
        for record in GovernanceBundle.load(root).skills
        if record.category is SkillCategory.PROJECT_WIDE
    )
    path = skill.directory / "SKILL.md"
    path.write_text(
        path.read_text(encoding="utf-8") + "\nSee ~/private for details.\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="not portable"):
        GovernanceBundle.load(root)


@pytest.mark.parametrize(
    "unsafe_bits", [0o020, 0o002, 0o4000, 0o2000, 0o100, 0o010, 0o001]
)
def test_catalog_rejects_an_unsafe_file_mode(
    governance_source_fixture: Path,
    unsafe_bits: int,
) -> None:
    """Reject unsafe permissions at the publication boundary."""
    enrolled = governance_source_fixture / "README.md"
    enrolled.chmod(stat.S_IMODE(enrolled.stat().st_mode) | unsafe_bits)
    bundle = GovernanceBundle.load(governance_source_fixture)
    with pytest.raises(ValueError, match="mode is unsafe"):
        catalog_resources(bundle)


def test_resources_preserve_declared_policy_and_content(
    governance_bundle: GovernanceBundle,
) -> None:
    """Check every bundled file against its declared policy and digest."""
    document = json.loads((governance_bundle.root / "config/skills.json").read_text())
    policy = ResourcePolicy.parse(document["resources"])
    for skill in governance_bundle.skills:
        paths = {resource.path for resource in skill.resources}
        expected = {
            path
            for path in skill.directory.rglob("*")
            if path.is_file()
            and path.name != "SKILL.md"
            and not bytecode_cache(path.relative_to(skill.directory))
        }
        assert paths == expected
        for resource in skill.resources:
            assert resource == policy.resource(governance_bundle.root, resource.path)
            assert (
                resource.sha256
                == hashlib.sha256(resource.path.read_bytes()).hexdigest()
            )
            assert bool(resource.mode & 0o100) == resource.executable


def test_binary_policy_is_explicit_and_unknown_override_fails(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Require an explicit owner and format for binary assets."""
    document = json.loads((governance_bundle.root / "config/skills.json").read_text())
    section = document["resources"]
    identity = "tool/probe/assets/data.bin"
    section["overrides"] = {identity: {"format": "binary", "executable": False}}
    path = tmp_path / "skills" / identity
    path.parent.mkdir(parents=True)
    payload = b"\x00\xff\x80resource"
    path.write_bytes(payload)
    policy = ResourcePolicy.parse(section)
    resource = policy.resource(tmp_path, path)
    assert resource.sha256 == hashlib.sha256(payload).hexdigest()
    policy.validate_inventory(tmp_path, (resource,))
    with pytest.raises(ValueError, match="no catalog owner"):
        policy.validate_inventory(tmp_path, ())
    section["overrides"] = {}
    with pytest.raises(UnicodeDecodeError):
        ResourcePolicy.parse(section).resource(tmp_path, path)


def test_public_bundle_preserves_non_utf8_resource_and_policy(
    governance_source_fixture: Path, governance_bundle: GovernanceBundle
) -> None:
    """Keep the binary payload and executable mode through a full load."""
    root = governance_source_fixture
    skill = governance_bundle.skills[0]
    relative = skill.directory.relative_to(governance_bundle.root)
    path = root / relative / "assets" / "binary-probe.bin"
    path.parent.mkdir(exist_ok=True)
    payload = b"\x00\xff\x80full-binary-payload"
    path.write_bytes(payload)
    config_path = root / "config/skills.json"
    document = json.loads(config_path.read_text())
    document["resources"]["overrides"][path.relative_to(root / "skills").as_posix()] = {
        "format": "binary",
        "executable": True,
    }
    config_path.write_text(json.dumps(document))
    policy = ResourcePolicy.parse(document["resources"])
    path.chmod(policy.executable_mode)

    loaded = GovernanceBundle.load(root)
    resource = next(
        resource
        for record in loaded.skills
        for resource in record.resources
        if resource.path == path
    )
    assert resource.format == "binary"
    assert resource.executable
    assert resource.mode == policy.executable_mode
    assert resource.path.read_bytes() == payload
    assert resource.sha256 == hashlib.sha256(payload).hexdigest()
    document["resources"]["overrides"].pop(path.relative_to(root / "skills").as_posix())
    config_path.write_text(json.dumps(document))
    with pytest.raises(UnicodeDecodeError):
        GovernanceBundle.load(root)


def test_resource_policy_owns_an_immutable_copy(
    governance_bundle: GovernanceBundle,
) -> None:
    """Isolate parsed overrides from mutations to the input mapping."""
    document = json.loads((governance_bundle.root / "config/skills.json").read_text())
    section = document["resources"]
    policy = ResourcePolicy.parse(section)
    expected = dict(policy.overrides)
    section["overrides"].clear()
    assert dict(policy.overrides) == expected
    assert not hasattr(policy.overrides, "clear")


def test_delivery_budget_holds_with_measured_composition(
    governance_bundle: GovernanceBundle,
) -> None:
    """Account for the prelude, rules and index before reserving space."""
    delivery = governance_bundle.delivery
    contract = delivery.contract

    assert contract.capsule_budget_chars > contract.restore_list_reserve_chars > 0
    assert contract.events
    assert delivery.total_chars == (
        delivery.prelude_chars
        + delivery.rule_summary_chars
        + delivery.skill_index_chars
    )
    assert delivery.total_chars <= contract.capsule_budget_chars - (
        contract.restore_list_reserve_chars
    )
    assert delivery.headroom_chars >= 0


def test_coordination_policy_is_a_positive_configured_threshold(
    governance_bundle: GovernanceBundle,
) -> None:
    """Require a positive abandonment interval in whole minutes."""
    threshold = governance_bundle.config.coordination.abandonment_threshold_minutes

    assert isinstance(threshold, int)
    assert not isinstance(threshold, bool)
    assert threshold > 0


@pytest.mark.parametrize(
    ("coordination", "message"),
    [
        ({"abandonment_threshold_minutes": 0}, "positive int"),
        ({"abandonment_threshold_minutes": True}, "positive int"),
        ({"abandonment_threshold_minutes": "1h"}, "positive int"),
        (
            {"abandonment_threshold_minutes": 1, "abandonment_hours": 1},
            "coordination",
        ),
    ],
)
def test_coordination_policy_rejects_values_outside_its_contract(
    governance_source_fixture: Path,
    coordination: dict[str, object],
    message: str,
) -> None:
    """Reject invalid minutes and conflicting coordination keys."""
    config_path = governance_source_fixture / "config/governance.json"
    document = json.loads(config_path.read_text())
    document["coordination"] = coordination
    config_path.write_text(json.dumps(document))

    with pytest.raises(ValueError, match=message):
        GovernanceBundle.load(governance_source_fixture)


def test_gate_policy_is_a_positive_configured_pr_budget(
    governance_bundle: GovernanceBundle,
) -> None:
    """Read the PR budget as a positive integer number of minutes."""
    budget = governance_bundle.config.gates.pr_budget_minutes

    assert isinstance(budget, int)
    assert not isinstance(budget, bool)
    assert budget > 0


@pytest.mark.parametrize(
    ("gates", "message"),
    [
        ({"pr_budget_minutes": 0}, "positive int"),
        ({"pr_budget_minutes": False}, "positive int"),
        ({"pr_budget_minutes": "10m"}, "positive int"),
        ({"pr_budget_minutes": 1, "pr_budget_seconds": 60}, "gates"),
        ({}, "gates"),
    ],
)
def test_gate_policy_rejects_values_outside_its_contract(
    governance_source_fixture: Path,
    gates: dict[str, object],
    message: str,
) -> None:
    """Reject malformed or conflicting PR budget declarations."""
    config_path = governance_source_fixture / "config/governance.json"
    document = json.loads(config_path.read_text())
    document["gates"] = gates
    config_path.write_text(json.dumps(document))

    with pytest.raises(ValueError, match=message):
        GovernanceBundle.load(governance_source_fixture)


def test_governance_config_requires_the_gates_section(
    governance_source_fixture: Path,
) -> None:
    """Fail loading if the governance configuration omits its gates."""
    config_path = governance_source_fixture / "config/governance.json"
    document = json.loads(config_path.read_text())
    del document["gates"]
    config_path.write_text(json.dumps(document))

    with pytest.raises(ValueError, match="governance config"):
        GovernanceBundle.load(governance_source_fixture)


def test_command_category_outside_the_declared_taxonomy_is_rejected(
    governance_source_fixture: Path,
) -> None:
    """Reject a command moved into an undeclared category."""
    source = governance_source_fixture / "commands/inspection/pr-list.md"
    target = governance_source_fixture / "commands/flext/pr-list.md"
    target.parent.mkdir()
    source.rename(target)

    with pytest.raises(ValueError, match="command category is undeclared or unused"):
        GovernanceBundle.load(governance_source_fixture)


@pytest.fixture
def artifact_source(
    governance_bundle: GovernanceBundle,
    governance_source_fixture: Path,
    artifact: str,
) -> tuple[Path, tuple[str, ...]]:
    """Return the editable path and original tags for the selected artifact."""
    record = (
        governance_bundle.commands[0]
        if artifact == "command"
        else next(rule for rule in governance_bundle.rules if rule.tags)
    )
    path = governance_source_fixture / record.path.relative_to(governance_bundle.root)
    return path, record.tags


@pytest.mark.parametrize(
    ("artifact", "field", "value", "message"),
    [
        ("command", "name", "Not-A-Slug", "command name"),
        ("command", "name", 123, "command name"),
        ("command", "description", False, "command description"),
        ("command", "argument-hint", [], "argument-hint"),
        ("command", "argument-hint", None, "argument-hint"),
        ("command", "description", "Two. Sentences.", "command description"),
        ("command", "description", "Unterminated", "command description"),
        ("command", "description", " ", "command description"),
        ("command", "description", "x" * 160 + ".", "command description"),
        ("command", "argument-hint", " ", "argument-hint"),
        ("command", "argument-hint", "first\nsecond", "argument-hint"),
        ("command", "body", " ", "command body"),
        ("command", "body", "Apply $ARGUMENTS.", "argument-hint"),
        ("rule", "description", " first ", "description"),
        ("rule", "description", "first\nsecond", "description"),
        ("rule", "globs", [], "globs"),
        ("rule", "globs", ["src/**", "src/**"], "scopes must be unique"),
        ("rule", "globs", "../outside/**", "repository-local"),
        ("rule", "globs", "/outside/**", "repository-local"),
    ]
    + [
        (artifact, "tags", tags, message)
        for artifact in ("command", "rule")
        for tags, message in (
            (list[str](), "route"),
            (["route:agent", "route:agent"], "(route|unique)"),
            (["route:project"], "sorted"),
            (["route:unknown"], "(route|CommandRoute)"),
            (["route:project", "subject:python"], "tags"),
        )
    ],
)
def test_command_and_rule_invariants_are_enforced_by_public_loading(
    artifact_source: tuple[Path, tuple[str, ...]],
    governance_source_fixture: Path,
    field: str,
    value: str | int | list[str] | None,
    message: str,
) -> None:
    """Validate the edited artifact through the public bundle loader."""
    path, original_tags = artifact_source
    metadata, body = parse_frontmatter(path)
    if field == "body":
        assert isinstance(value, str)
        metadata.pop("argument-hint", None)
        body = value
    elif field == "tags":
        assert isinstance(value, list)
        tags = sorted(
            [tag for tag in original_tags if not tag.startswith("route:")] + value
        )
        if message == "sorted":
            tags.reverse()
        metadata["metadata"] = {"aihub.tags": json.dumps(tags)}
    else:
        metadata[field] = value
    path.write_text(f"---\n{json.dumps(metadata)}\n---\n{body}", encoding="utf-8")

    with pytest.raises(ValueError, match=message):
        GovernanceBundle.load(governance_source_fixture)


def test_delivery_contract_rejects_payload_outside_grammar() -> None:
    """Restrict event entries to the declared payload grammar."""
    with pytest.raises(ValueError, match="payload:<slug>"):
        DeliveryContract.from_mapping(
            {
                "capsule_budget_chars": 10000,
                "restore_list_reserve_chars": 512,
                "events": {
                    "instructions-loaded": ["rule-bodies-by-routing"],
                    "post-compact": ["payload:capsule-full", "payload:restore-list"],
                    "prompt-submit": ["payload:operator-precedence-reminder"],
                    "session-end": ["payload:findings-harvest"],
                    "session-start": ["payload:capsule-full"],
                    "subagent-start": ["payload:authority-subset"],
                },
            },
            "test",
        )


def test_delivery_contract_rejects_unsorted_events() -> None:
    """Require deterministic ordering of delivery events."""
    with pytest.raises(ValueError, match="events must be sorted"):
        DeliveryContract.from_mapping(
            {
                "capsule_budget_chars": 10000,
                "restore_list_reserve_chars": 512,
                "events": {
                    "session-start": ["payload:capsule-full"],
                    "instructions-loaded": ["payload:rule-bodies-by-routing"],
                    "post-compact": ["payload:capsule-full", "payload:restore-list"],
                    "prompt-submit": ["payload:operator-precedence-reminder"],
                    "session-end": ["payload:findings-harvest"],
                    "subagent-start": ["payload:authority-subset"],
                },
            },
            "test",
        )


def test_agent_approval_lineage_is_complete(
    governance_bundle: GovernanceBundle,
) -> None:
    """Require decision and effective-date tags for each approved agent."""
    for agent in governance_bundle.agents:
        namespaces = {tag.split(":", 1)[0] for tag in agent.tags}
        assert {"decision", "effective"} <= namespaces


@pytest.mark.asyncio
async def test_load_from_running_event_loop(
    governance_bundle: GovernanceBundle,
) -> None:
    """Run Git history probes through the same public API as async providers."""
    expected = await asyncio.to_thread(catalog_resources, governance_bundle)
    loaded = GovernanceBundle.load(governance_bundle.root)
    assert loaded.published_sha == governance_bundle.published_sha
    assert catalog_resources(loaded) == expected


def test_published_head_matches_the_installation_mode(
    governance_bundle: GovernanceBundle,
) -> None:
    """Only editable installations publish the source checkout's HEAD."""
    root = Path(__file__).resolve().parents[1]
    metadata = distribution("agents-governance").read_text("direct_url.json")
    assert metadata is not None
    origin = json.loads(metadata)
    assert origin["url"].rstrip("/") == root.as_uri()
    head = None
    if origin["dir_info"].get("editable", False):
        command = ["git", "-C", str(root), "rev-parse", "HEAD"]
        head = u.Cli.run(command).unwrap().stdout.strip()
    assert published_sha() == head
    assert governance_bundle.published_sha == head


def test_skill_description_activation_is_enforced_by_public_loading(
    governance_bundle: GovernanceBundle,
    governance_source_fixture: Path,
    skill_description_case: tuple[str, bool],
) -> None:
    """Preserve valid triggers and reject incomplete activation clauses."""
    description, accepted = skill_description_case
    record = governance_bundle.skills[0]
    path = (
        governance_source_fixture
        / record.directory.relative_to(governance_bundle.root)
        / "SKILL.md"
    )
    metadata, body = parse_frontmatter(path)
    metadata["description"] = description
    path.write_text(f"---\n{json.dumps(metadata)}\n---\n{body}", encoding="utf-8")

    if not accepted:
        with pytest.raises(ValueError, match="description must state"):
            GovernanceBundle.load(governance_source_fixture)
        return

    loaded = GovernanceBundle.load(governance_source_fixture)
    skill = next(skill for skill in loaded.skills if skill.name == record.name)
    assert skill.description == description
