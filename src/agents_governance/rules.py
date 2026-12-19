"""Strict registry-free discovery of canonical engineering rules."""

# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT

import dataclasses
import json
import re
import stat
from collections.abc import Mapping
from enum import StrEnum
from pathlib import Path, PurePosixPath
from typing import cast

from agents_governance.approvals import APPROVAL_NAMESPACES, resolve_approval_tags
from agents_governance.frontmatter import parse_frontmatter
from agents_governance.markdown_references import (
    local_reference_targets,
    resolve_physical_reference,
)
from agents_governance.resources import CatalogResource, catalog_members, source_text

_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
_SCHEME = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*:")
_DATED_OPERATOR_SLUG = re.compile(
    r"operator-(?:order|ruling|decision)-\d{4}-\d{2}-\d{2}"
)
_FRONTMATTER_FIELDS = frozenset({
    "capsule_summary",
    "description",
    "globs",
    "metadata",
})
_METADATA_FIELDS = frozenset({"aihub.tags"})
_PROMPT_DEFENSE_IDENTITY = "security/prompt-defense"


class RuleActivation(StrEnum):
    """When a rule applies to the current project."""

    ALWAYS = "always"
    PATH_SCOPED = "path-scoped"


class RuleDistribution(StrEnum):
    """Target scope of a canonical rule."""

    PERSONAL = "personal"
    PROJECT = "project"
    BOTH = "both"


_ROUTES = frozenset(f"route:{distribution.value}" for distribution in RuleDistribution)


@dataclasses.dataclass(frozen=True)
class RuleSpec:
    """An immutable rule with resolved identity, references and routing."""

    path: Path
    identity: str
    description: str | None
    activation: RuleActivation
    globs: tuple[str, ...]
    references: tuple[str, ...]
    body: str
    tags: tuple[str, ...] = ()
    capsule_summary: str | None = None
    """Short standing form of this rule, rendered into the session capsule.

    Claude Code truncates hook output above 10,000 characters, so the capsule
    cannot carry full rule bodies once a handful of rules are bootstrapped. A
    bootstrap rule declares its own summary; the body stays canonical and is
    loaded by routing.
    """

    def __post_init__(self) -> None:
        """Validate the contract before exposing the immutable record."""
        _validate_spec(self)

    @property
    def category(self) -> str:
        """The category derived from the canonical rule path."""
        parts = PurePosixPath(self.identity).parts
        return parts[0] if len(parts) > 1 else "root"

    @property
    def distribution(self) -> RuleDistribution:
        """Distribution scope selected by the route tag."""
        routes = tuple(tag for tag in self.tags if tag.startswith("route:"))
        return (
            RuleDistribution(routes[0].removeprefix("route:"))
            if routes
            else RuleDistribution.BOTH
        )


def _identity(path: Path, rules: Path) -> str:
    return path.relative_to(rules).with_suffix("").as_posix()


def _identity_valid(identity: str) -> bool:
    return all(_SLUG.fullmatch(part) for part in PurePosixPath(identity).parts)


def _description_valid(value: str) -> bool:
    return (
        value == value.strip()
        and bool(value)
        and "\n" not in value
        and "\r" not in value
    )


def _validate_glob(value: str) -> None:
    if value != value.strip() or not value:
        msg = "rule path scope must be a non-empty trimmed string"
        raise ValueError(msg)
    if (
        value.startswith(("/", "~"))
        or any(token in value for token in ("\\", "//", "$", "\x00"))
        or _SCHEME.match(value)
        or any(part in {"", ".", ".."} for part in PurePosixPath(value).parts)
    ):
        msg = f"rule path scope must remain repository-local: {value!r}"
        raise ValueError(msg)


def _validate_spec(spec: RuleSpec) -> None:
    if (
        not _identity_valid(spec.identity)
        or PurePosixPath(spec.identity).name != spec.path.stem
    ):
        msg = "rule identity must be path-derived from lowercase slugs"
        raise ValueError(msg)
    if spec.description is not None and not _description_valid(spec.description):
        msg = "rule description must be one non-empty trimmed line"
        raise ValueError(msg)
    if not spec.body.strip():
        msg = "rule body must be non-empty"
        raise ValueError(msg)
    if spec.capsule_summary is not None and _DATED_OPERATOR_SLUG.search(
        spec.capsule_summary
    ):
        msg = "capsule_summary must not contain dated operator slugs"
        raise ValueError(msg)
    _validate_activation(spec)
    _validate_links_and_tags(spec)


def _validate_activation(spec: RuleSpec) -> None:
    if len(spec.globs) != len(set(spec.globs)):
        msg = "rule path scopes must be unique"
        raise ValueError(msg)
    for glob in spec.globs:
        _validate_glob(glob)
    expected_activation = (
        RuleActivation.PATH_SCOPED if spec.globs else RuleActivation.ALWAYS
    )
    if spec.activation is not expected_activation:
        msg = "rule activation must be derived from path scopes"
        raise ValueError(msg)


def _validate_links_and_tags(spec: RuleSpec) -> None:
    if tuple(sorted(set(spec.references))) != spec.references:
        msg = "rule references must be unique and sorted"
        raise ValueError(msg)
    if any(
        not reference.startswith("rules/") or PurePosixPath(reference).suffix != ".md"
        for reference in spec.references
    ):
        msg = "rule references must target canonical Markdown rules"
        raise ValueError(msg)
    if len(spec.tags) != len(set(spec.tags)) or spec.tags != tuple(sorted(spec.tags)):
        msg = "rule tags must be unique and sorted"
        raise ValueError(msg)
    routes = tuple(tag for tag in spec.tags if tag.startswith("route:"))
    if spec.tags and (len(routes) != 1 or routes[0] not in _ROUTES):
        msg = "tagged rules require exactly one supported route tag"
        raise ValueError(msg)


def _rule_tags(path: Path, raw: dict[str, object]) -> tuple[str, ...]:
    tags: tuple[str, ...] = ()
    if "metadata" in raw:
        metadata = raw["metadata"]
        if not isinstance(metadata, dict) or frozenset(metadata) != _METADATA_FIELDS:
            msg = f"{path}: metadata must contain only aihub.tags"
            raise ValueError(msg)
        encoded = cast(dict[str, object], metadata)["aihub.tags"]
        if not isinstance(encoded, str):
            msg = f"{path}: metadata.aihub.tags must be a JSON string"
            raise TypeError(msg)
        decoded = json.loads(encoded)
        if not isinstance(decoded, list) or not all(
            isinstance(item, str) for item in decoded
        ):
            msg = f"{path}: rule tags must encode an array of strings"
            raise TypeError(msg)
        tags = tuple(cast(list[str], decoded))
        if not tags:
            msg = f"{path}: rule requires exactly one supported route tag"
            raise ValueError(msg)
        if any(
            not tag.startswith("route:")
            and tag.split(":", 1)[0] not in APPROVAL_NAMESPACES
            for tag in tags
        ):
            msg = f"{path}: rule tags support only route and approval tags"
            raise ValueError(msg)
    return tags


def _rule_globs(path: Path, raw: dict[str, object]) -> tuple[str, ...]:
    globs: tuple[str, ...] = ()
    if "globs" in raw:
        raw_globs = raw["globs"]
        if isinstance(raw_globs, str):
            globs = (raw_globs,)
        elif isinstance(raw_globs, list) and all(
            isinstance(item, str) for item in raw_globs
        ):
            globs = tuple(cast(list[str], raw_globs))
        else:
            msg = f"{path}: globs must be a string or string array"
            raise TypeError(msg)
        if not globs:
            msg = f"{path}: globs must not be empty"
            raise ValueError(msg)
    return globs


def _metadata(
    path: Path, raw: dict[str, object] | None
) -> tuple[str | None, tuple[str, ...], tuple[str, ...], str | None]:
    if raw is None:
        return None, (), (), None
    unknown = frozenset(raw) - _FRONTMATTER_FIELDS
    if unknown:
        msg = f"{path}: unknown rule fields: {', '.join(sorted(unknown))}"
        raise ValueError(msg)
    description: str | None = None
    if "description" in raw:
        value = raw["description"]
        if not isinstance(value, str):
            msg = f"{path}: description must be one non-empty trimmed line"
            raise ValueError(msg)
        description = value
    globs = _rule_globs(path, raw)
    tags = _rule_tags(path, raw)
    summary: str | None = None
    if "capsule_summary" in raw:
        value = raw["capsule_summary"]
        if not isinstance(value, str) or not value.strip():
            msg = f"{path}: capsule_summary must be non-empty text"
            raise ValueError(msg)
        summary = value.strip()
        if _DATED_OPERATOR_SLUG.search(summary):
            msg = f"{path}: capsule_summary must not contain dated operator slugs"
            raise ValueError(msg)
    return description, globs, tags, summary


def _references(root: Path, rules: Path, source: Path, body: str) -> tuple[str, ...]:
    references: set[str] = set()
    for target in local_reference_targets(source, body):
        reference = resolve_physical_reference(rules, source, target)
        if reference.suffix != ".md" or not stat.S_ISREG(reference.lstat().st_mode):
            msg = f"{source}: reference must target a physical Markdown rule"
            raise ValueError(msg)
        references.add(reference.relative_to(root).as_posix())
    return tuple(sorted(references))


def _walk(directory: Path) -> tuple[Path, ...]:
    files: list[Path] = []
    for path in catalog_members(directory):
        relative = path.relative_to(directory)
        metadata = path.lstat()
        if stat.S_ISLNK(metadata.st_mode):
            msg = f"rule source must be physical: {path}"
            raise ValueError(msg)
        if stat.S_ISDIR(metadata.st_mode):
            if _SLUG.fullmatch(path.name) is None:
                msg = f"rule directory must be a lowercase slug: {path}"
                raise ValueError(msg)
            continue
        if not stat.S_ISREG(metadata.st_mode) or path.suffix != ".md":
            msg = f"rules support only physical Markdown files: {path}"
            raise ValueError(msg)
        if any(
            _SLUG.fullmatch(part) is None for part in relative.with_suffix("").parts
        ):
            msg = f"rule identity must contain lowercase slugs: {path}"
            raise ValueError(msg)
        files.append(path)
    if not files:
        msg = f"rule inventory is empty: {directory}"
        raise ValueError(msg)
    return tuple(files)


def _register_body(path: Path, body: str, bodies: set[str]) -> None:
    normalized = body.strip()
    if normalized in bodies:
        msg = f"rule body duplicates another canonical source: {path}"
        raise ValueError(msg)
    bodies.add(normalized)


def audit_rule_specs(
    root: Path, *, captured: Mapping[Path, CatalogResource] | None = None
) -> tuple[RuleSpec, ...]:
    """Return every valid rule or raise on the first source defect.

    Rule validators propagate ``TypeError`` for mistyped globs or tags.

    Raises:
        ValueError: The rule tree, body or case-insensitive identity is invalid.

    """
    repository = root.resolve(strict=True)
    rules = repository / "rules"
    if rules.is_symlink() or not rules.is_dir():
        msg = f"rules root must be a physical directory: {rules}"
        raise ValueError(msg)
    specs: list[RuleSpec] = []
    identities: set[str] = set()
    bodies: set[str] = set()
    for path in _walk(rules):
        identity = _identity(path, rules)
        folded = identity.casefold()
        if folded in identities:
            msg = f"case-insensitive rule identity is duplicated: {identity}"
            raise ValueError(msg)
        identities.add(folded)
        raw, body = parse_frontmatter(
            path, required=False, text=source_text(path, captured)
        )
        description, globs, tags, capsule_summary = _metadata(path, raw)
        resolve_approval_tags(repository, tags, path)
        references = _references(repository, rules, path, body)
        _register_body(path, body, bodies)
        try:
            specs.append(
                RuleSpec(
                    path,
                    identity,
                    description,
                    RuleActivation.PATH_SCOPED if globs else RuleActivation.ALWAYS,
                    globs,
                    references,
                    body,
                    tags,
                    capsule_summary,
                )
            )
        except ValueError as failure:
            msg = f"{path}: {failure}"
            raise ValueError(msg) from failure
    return tuple(sorted(specs, key=lambda spec: spec.identity))


def prompt_defense_body(rules: tuple[RuleSpec, ...]) -> str:
    """Return the prompt-defense rule body or raise on the first contract defect.

    Raises:
        ValueError: The prompt defense owner cannot be uniquely resolved.

    """
    for rule in rules:
        if rule.identity == _PROMPT_DEFENSE_IDENTITY:
            return rule.body
    msg = "prompt-defense owner is missing from the rule inventory"
    raise ValueError(msg)


__all__ = (
    "RuleActivation",
    "RuleDistribution",
    "RuleSpec",
    "audit_rule_specs",
    "prompt_defense_body",
)
