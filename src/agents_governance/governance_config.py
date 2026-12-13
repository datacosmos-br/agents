# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Typed owner for composed governance and semantic guarantee coverage."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType

from agents_governance.catalog import Catalog
from agents_governance.commands import CommandSpec
from agents_governance.delivery import DeliveryContract
from agents_governance.frontmatter import (
    cast_mapping,
    require_exact_fields,
    string_array,
)
from agents_governance.resources import CatalogResource, source_text
from agents_governance.rules import RuleActivation, RuleSpec

_OWNER = re.compile(r"(rule|skill|command|document):([A-Za-z0-9][A-Za-z0-9./_-]*)\Z")
_GUARANTEE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
_CONFIG_VERSION = 2
_ROOT_FIELDS = frozenset({
    "bootstrap",
    "commands",
    "coordination",
    "delivery",
    "gates",
    "guarantees",
    "version",
})
_BOOTSTRAP_FIELDS = frozenset({"rules", "skills"})
_COMMAND_FIELDS = frozenset({"categories"})
_COORDINATION_FIELDS = frozenset({"abandonment_threshold_minutes"})
_GATE_FIELDS = frozenset({"pr_budget_minutes"})


@dataclass(frozen=True)
class CoordinationPolicy:
    """Tunable coordination values that rules reference by key, never by number."""

    abandonment_threshold_minutes: int


@dataclass(frozen=True)
class GatePolicy:
    """Tunable gate values that rules reference by key, never by number."""

    pr_budget_minutes: int


@dataclass(frozen=True)
class GovernanceConfig:
    """Complete immutable composition contract for distributed governance."""

    version: int
    bootstrap_rules: tuple[str, ...]
    bootstrap_skills: tuple[str, ...]
    guarantees: MappingProxyType[str, tuple[str, ...]]
    delivery: DeliveryContract
    coordination: CoordinationPolicy
    gates: GatePolicy
    command_categories: tuple[str, ...]


def _positive_minutes(value: object, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        msg = f"governance {label} must be a positive int"
        raise ValueError(msg)
    return value


def _coordination_policy(value: object) -> CoordinationPolicy:
    mapping = cast_mapping(value, "governance coordination")
    require_exact_fields(mapping, _COORDINATION_FIELDS, "governance coordination")
    return CoordinationPolicy(
        _positive_minutes(
            mapping["abandonment_threshold_minutes"],
            "coordination abandonment_threshold_minutes",
        )
    )


def _gate_policy(value: object) -> GatePolicy:
    mapping = cast_mapping(value, "governance gates")
    require_exact_fields(mapping, _GATE_FIELDS, "governance gates")
    return GatePolicy(
        _positive_minutes(mapping["pr_budget_minutes"], "gates pr_budget_minutes")
    )


def load_governance_config(
    root: Path, *, captured: Mapping[Path, CatalogResource] | None = None
) -> GovernanceConfig:
    """Load the only accepted composed-governance schema.

    Returns:
        The bootstrap, ownership and delivery settings.

    Raises:
        ValueError: The source file, schema or policy settings are invalid.

    """
    path = root / "config" / "governance.json"
    if path.is_symlink() or not path.is_file():
        msg = "governance config must be a physical regular file"
        raise ValueError(msg)
    value = cast_mapping(json.loads(source_text(path, captured)), "governance config")
    require_exact_fields(value, _ROOT_FIELDS, "governance config")
    if value["version"] != _CONFIG_VERSION:
        msg = f"governance config version must equal {_CONFIG_VERSION}"
        raise ValueError(msg)
    bootstrap = cast_mapping(value["bootstrap"], "governance bootstrap")
    require_exact_fields(bootstrap, _BOOTSTRAP_FIELDS, "governance bootstrap")
    command_policy = cast_mapping(value["commands"], "governance commands")
    require_exact_fields(command_policy, _COMMAND_FIELDS, "governance commands")
    guarantees = cast_mapping(value["guarantees"], "governance guarantee map")
    if not guarantees:
        msg = "governance guarantee map must not be empty"
        raise ValueError(msg)
    if tuple(guarantees) != tuple(sorted(guarantees)):
        msg = "governance guarantees must be sorted"
        raise ValueError(msg)
    invalid = tuple(name for name in guarantees if _GUARANTEE.fullmatch(name) is None)
    if invalid:
        msg = f"invalid governance guarantee: {invalid[0]}"
        raise ValueError(msg)
    parsed_guarantees = {
        name: string_array(
            owners,
            f"governance guarantee {name}",
            require_sorted=True,
        )
        for name, owners in guarantees.items()
    }
    for guarantee, owners in parsed_guarantees.items():
        for owner in owners:
            if _OWNER.fullmatch(owner) is None:
                msg = f"governance guarantee {guarantee} has invalid owner: {owner}"
                raise ValueError(msg)
    return GovernanceConfig(
        _CONFIG_VERSION,
        string_array(
            bootstrap["rules"],
            "governance bootstrap rules",
            require_sorted=True,
        ),
        string_array(
            bootstrap["skills"],
            "governance bootstrap skills",
            require_sorted=True,
        ),
        MappingProxyType(dict(sorted(parsed_guarantees.items()))),
        DeliveryContract.from_mapping(
            value["delivery"], "governance delivery contract"
        ),
        _coordination_policy(value["coordination"]),
        _gate_policy(value["gates"]),
        string_array(
            command_policy["categories"],
            "governance command categories",
            require_sorted=True,
        ),
    )


def _audit_bootstrap(
    config: GovernanceConfig, rule_index: Mapping[str, RuleSpec], skill_names: set[str]
) -> None:
    for identity in config.bootstrap_rules:
        rule = rule_index.get(identity)
        if rule is None:
            msg = f"governance bootstrap rule is missing: {identity}"
            raise ValueError(msg)
        if rule.activation is not RuleActivation.ALWAYS:
            msg = f"governance bootstrap rule is not always-on: {identity}"
            raise ValueError(msg)
    for name in config.bootstrap_skills:
        if name not in skill_names:
            msg = f"governance bootstrap skill is missing: {name}"
            raise ValueError(msg)


def audit_governance_config(
    root: Path,
    config: GovernanceConfig,
    catalog: Catalog,
    commands: tuple[CommandSpec, ...],
    rules: tuple[RuleSpec, ...],
) -> None:
    """Resolve every mapped owner and require always-on bootstrap rules.

    Raises:
        ValueError: A category, bootstrap entry or owner cannot be resolved.

    """
    rule_index = {rule.identity: rule for rule in rules}
    skill_names = {record.name for record in catalog.records()}
    command_names = {command.name for command in commands}
    categories = {command.path.parent.name for command in commands}
    if categories != set(config.command_categories):
        mismatch = min(categories ^ set(config.command_categories))
        msg = f"command category is undeclared or unused: {mismatch}"
        raise ValueError(msg)
    _audit_bootstrap(config, rule_index, skill_names)
    for owners in config.guarantees.values():
        for owner in owners:
            kind, identity = owner.split(":", 1)
            if kind == "rule" and identity not in rule_index:
                msg = f"governance owner rule is missing: {identity}"
                raise ValueError(msg)
            if kind == "skill" and identity not in skill_names:
                msg = f"governance owner skill is missing: {identity}"
                raise ValueError(msg)
            if kind == "command" and identity not in command_names:
                msg = f"governance owner command is missing: {identity}"
                raise ValueError(msg)
            if kind == "document":
                document = root / identity
                if document.is_symlink() or not document.is_file():
                    msg = f"governance owner document is missing: {identity}"
                    raise ValueError(msg)


__all__ = (
    "CoordinationPolicy",
    "GatePolicy",
    "GovernanceConfig",
    "audit_governance_config",
    "load_governance_config",
)
