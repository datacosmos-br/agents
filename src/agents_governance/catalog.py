"""Strict semantic discovery and deterministic skill inventory."""

# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT

from __future__ import annotations

import json
import re
import stat
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path, PurePosixPath
from typing import cast

from agents_governance.approvals import APPROVAL_NAMESPACES, resolve_approval_tags
from agents_governance.frontmatter import (
    cast_mapping,
    parse_frontmatter,
    require_exact_fields,
)
from agents_governance.markdown_references import (
    local_reference_targets,
    resolve_physical_reference,
)
from agents_governance.resources import CatalogResource, catalog_members, source_text
from agents_governance.skill_resources import ResourcePolicy, SkillResource

NON_PORTABLE_PROJECT_REFERENCE = re.compile(
    r"(?:"
    r"~[/\\]"
    r"|\$(?:HOME\b|\{HOME\})"
    r"|(?<![A-Za-z0-9._/-])/(?:home/[^/\s`'\"()]+|Users/[^/\s`'\"()]+|root)(?:[/\\]|\b)"
    r"|(?i:[A-Z]:\\Users\\[^\\\s`'\"()]+(?:\\|\b))"
    r"|(?i:file:///)"
    r"|(?<![A-Za-z0-9_.-])\.(?:agents|beads|claude)(?:[/\\]|\b)"
    r"|(?i:\b(?:Gas[ -]?(?:Town|City)|AI[ -]Hub|Beads|Dolt)\b)"
    r")"
)

_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
_TAG = re.compile(r"[a-z][a-z0-9-]*(?::[^\s,\[\]\"']+)+\Z")
_TAG_NAMESPACES = (
    frozenset({
        "activation",
        "detect",
        "extends",
        "route",
        "subject",
        "usage",
    })
    | APPROVAL_NAMESPACES
)
_FRONTMATTER_FIELDS = frozenset({
    "allowed-tools",
    "compatibility",
    "description",
    "license",
    "metadata",
    "name",
})
_OPTIONAL_STRING_FIELDS = frozenset({"allowed-tools", "compatibility", "license"})
_BUDGET_FIELDS = frozenset({
    "router_tokens",
    "frozen_tokens",
    "on_demand_tokens",
    "max_lines",
})
_POLICY_VERSION = 3
_DETECTOR_FIELDS = 3
_DEPENDENCY_FIELDS = 4
_DESCRIPTION_LIMITS = (40, 320)
_DESCRIPTION_TRIGGER = re.compile(
    r"\bDO\s+NOT\s+USE FOR:.*?(?=$|[.!?]\s|;)|"
    r"(?P<positive>\b(?:USE FOR:|Use (?:quando|when)\b))"
    r"\s*(?!\s|(?:DO\s+NOT\s+)?USE FOR:|Use (?:quando|when)\b)\S",
    re.IGNORECASE,
)


class SkillCategory(StrEnum):
    """The path-owned primary semantic category of a skill."""

    AGENT_WIDE = "agent-wide"
    PROJECT_WIDE = "project-wide"
    TECHNOLOGY = "technology"
    FRAMEWORK = "framework"
    TOOL = "tool"
    DOMAIN = "domain"

    @property
    def conditional(self) -> bool:
        """Whether this category requires explicit routing and activation."""
        return self not in {self.AGENT_WIDE, self.PROJECT_WIDE}


@dataclass(frozen=True)
class SkillRecord:
    """One fully validated canonical skill source."""

    name: str
    category: SkillCategory
    directory: Path
    description: str
    tags: tuple[str, ...]
    usage: str
    routes: tuple[str, ...]
    activation: str | None
    subjects: tuple[str, ...]
    detectors: tuple[str, ...]
    parents: tuple[str, ...]
    resources: tuple[SkillResource, ...]


class Catalog:
    """Discover and validate every canonical skill before returning any record."""

    def __init__(
        self, root: Path, *, captured: Mapping[Path, CatalogResource] | None = None
    ) -> None:
        """Load the catalog and verify ownership of all resources."""
        self.root = root.resolve(strict=True)
        self._captured = captured
        policy_path = self.root / "config" / "skills.json"
        self._policy = self._load_policy(policy_path, captured)
        self._resource_policy = ResourcePolicy.parse(self._policy["resources"])
        (
            self._usage_tags,
            self._route_tags,
            self._activation_tags,
            self._subjects,
        ) = self._load_vocabulary(
            self._policy["vocabulary"], f"{policy_path}: vocabulary"
        )
        self._records = self._discover()
        self._resource_policy.validate_inventory(
            self.root,
            tuple(
                resource for record in self._records for resource in record.resources
            ),
        )
        self._validate_hierarchy()
        self._validate_tree()
        for record in self._records:
            resolve_approval_tags(self.root, record.tags, record.directory / "SKILL.md")

    @staticmethod
    def _load_policy(
        path: Path, captured: Mapping[Path, CatalogResource] | None = None
    ) -> dict[str, object]:
        if path.is_symlink() or not path.is_file():
            msg = f"skills policy must be a physical file: {path}"
            raise ValueError(msg)
        loaded = cast_mapping(json.loads(source_text(path, captured)), str(path))
        require_exact_fields(
            loaded,
            frozenset({"version", "budgets", "resources", "vocabulary"}),
            str(path),
        )
        if loaded["version"] != _POLICY_VERSION:
            msg = f"skills policy version must be {_POLICY_VERSION}: {path}"
            raise ValueError(msg)
        budgets = cast_mapping(loaded["budgets"], f"{path}: budgets")
        require_exact_fields(budgets, _BUDGET_FIELDS, f"{path}: budgets")
        for key in sorted(_BUDGET_FIELDS):
            value = budgets[key]
            if type(value) is not int or value <= 0:
                msg = f"budgets.{key} must be a positive integer: {path}"
                raise TypeError(msg)
        return loaded

    @staticmethod
    def _load_vocabulary(
        value: object, context: str
    ) -> tuple[frozenset[str], frozenset[str], frozenset[str], frozenset[str]]:
        """Parse the config-owned closed tag vocabularies or raise on defect.

        Returns:
            Allowed usage, routing, activation and subject tags in policy order.

        """
        mapping = cast_mapping(value, context)
        require_exact_fields(
            mapping,
            frozenset({"usage", "routes", "activation", "subjects"}),
            context,
        )

        def entries(key: str, prefix: str | None) -> frozenset[str]:
            raw = mapping[key]
            if (
                not isinstance(raw, list)
                or not raw
                or not all(isinstance(item, str) for item in raw)
            ):
                msg = f"{context}: {key} must be a non-empty string list"
                raise TypeError(msg)
            if raw != sorted(set(raw)):
                msg = f"{context}: {key} must be sorted and unique"
                raise ValueError(msg)
            for item in raw:
                if prefix is not None:
                    if not item.startswith(prefix):
                        msg = (
                            f"{context}: {key} entries must start with "
                            f"{prefix!r}: {item}"
                        )
                        raise ValueError(msg)
                elif _NAME.fullmatch(item) is None:
                    msg = f"{context}: {key} entries must be slugs: {item}"
                    raise ValueError(msg)
            return frozenset(cast("list[str]", raw))

        return (
            entries("usage", "usage:"),
            entries("routes", "route:"),
            entries("activation", "activation:"),
            entries("subjects", None),
        )

    @staticmethod
    def require_skill_name(name: object, path: Path) -> None:
        """Validate a skill slug before using it as a directory name.

        Raises:
            ValueError: The name is not a canonical slug.

        """
        if not isinstance(name, str) or _NAME.fullmatch(name) is None:
            msg = f"{path}: invalid name"
            raise ValueError(msg)

    @staticmethod
    def read_skill_header(
        path: Path, captured: Mapping[Path, CatalogResource] | None = None
    ) -> dict[str, object]:
        """Read the shared authoring and catalog fields of a physical skill.

        Returns:
            The validated header for subsequent catalog-specific tag checks.

        """
        header, _ = Catalog._skill_document(path, source_text(path, captured))
        return header

    @staticmethod
    def _skill_document(path: Path, text: str) -> tuple[dict[str, object], str]:
        """Parse and validate the skill source once.

        Returns:
            The validated header and its original body.

        Raises:
            ValueError: The declared identity or metadata is invalid.
            TypeError: An optional field has the wrong type.

        """
        frontmatter, body = parse_frontmatter(path, text=text)
        if "name" not in frontmatter:
            msg = f"{path}: name is required"
            raise ValueError(msg)
        name = frontmatter["name"]
        Catalog.require_skill_name(name, path)
        if name != path.parent.name:
            msg = f"{path}: declared name {name!r} != {path.parent.name!r}"
            raise ValueError(msg)
        Catalog._require_description(frontmatter.get("description"), path)
        unknown = frozenset(frontmatter) - _FRONTMATTER_FIELDS
        if unknown:
            raise ValueError(
                f"{path}: unsupported skill frontmatter fields: "
                + ", ".join(sorted(unknown))
            )
        for field in sorted(_OPTIONAL_STRING_FIELDS):
            if field not in frontmatter:
                continue
            value = frontmatter[field]
            if not isinstance(value, str) or not value or value != value.strip():
                msg = f"{path}: {field} must be a non-empty trimmed string"
                raise TypeError(msg)
        return frontmatter, body

    @staticmethod
    def _require_description(value: object, path: Path) -> None:
        if not isinstance(value, str) or not value:
            msg = f"{path}: description is required"
            raise ValueError(msg)
        if value != value.strip() or "\n" in value or "\r" in value:
            msg = f"{path}: description must be one trimmed line"
            raise ValueError(msg)
        low, high = _DESCRIPTION_LIMITS
        if not low <= len(value) <= high:
            msg = f"{path}: description must contain {low}-{high} characters"
            raise ValueError(msg)
        if not any(
            match.group("positive") for match in _DESCRIPTION_TRIGGER.finditer(value)
        ):
            msg = (
                f"{path}: description must state what the skill does and"
                ' when to use it ("USE FOR: ..." or "Use quando ...")'
            )
            raise ValueError(msg)

    @staticmethod
    def physical_tree(directory: Path) -> tuple[Path, ...]:
        """List the portable members for catalog loading and ZIP export.

        Returns:
            Regular files and directories without bytecode caches.

        Raises:
            ValueError: The skill contains a link or non-regular resource.

        """
        if directory.is_symlink() or not directory.is_dir():
            msg = f"skill bundle must be a physical directory: {directory}"
            raise ValueError(msg)
        paths = catalog_members(directory)
        for path in paths:
            mode = path.lstat().st_mode
            if stat.S_ISLNK(mode):
                msg = f"symlink forbidden in skill bundle: {path}"
                raise ValueError(msg)
            if not stat.S_ISDIR(mode) and not stat.S_ISREG(mode):
                msg = f"unsupported skill resource type: {path}"
                raise ValueError(msg)
        return paths

    def _require_local_links(self, directory: Path, markdown: Path, text: str) -> None:
        for target in local_reference_targets(markdown, text):
            resolved = resolve_physical_reference(directory, markdown, target)
            resolved.relative_to(self.root)

    def _validate_record(self, record: SkillRecord, source: str, body: str) -> None:
        directory = record.directory
        skill_file = directory / "SKILL.md"
        budgets = cast(dict[str, int], self._policy["budgets"])
        if len(source.splitlines()) > budgets["max_lines"]:
            msg = f"{skill_file}: skill exceeds max_lines"
            raise ValueError(msg)
        project_distributed = record.category is SkillCategory.PROJECT_WIDE or (
            record.category.conditional
            and "project" in record.routes
            and record.activation != "opt-in"
        )
        textual = (
            skill_file,
            *(
                resource.path
                for resource in record.resources
                if resource.format == "utf-8"
            ),
        )
        for path in textual:
            text = source if path == skill_file else source_text(path, self._captured)
            # Portability covers prose. Link validation covers the whole source.
            prose = f"{record.description}\n{body}" if path == skill_file else text
            if project_distributed and NON_PORTABLE_PROJECT_REFERENCE.search(prose):
                msg = f"project-distributed skill is not portable: {path}"
                raise ValueError(msg)
            if path.suffix == ".md":
                self._require_local_links(directory, path, text)

    def _validate_tree(self) -> None:
        skills_root = self.root / "skills"
        allowed_root_files = {skills_root / "README.md"}
        category_roots = {skills_root / category.value for category in SkillCategory}
        for entry in skills_root.iterdir():
            if entry in allowed_root_files:
                if entry.is_symlink() or not entry.is_file():
                    msg = f"skill root document must be physical: {entry}"
                    raise ValueError(msg)
                continue
            if entry not in category_roots:
                msg = f"unknown skill root entry: {entry}"
                raise ValueError(msg)
        # Owner lookup is a set, not a scan. Membership was
        # `any(resolved.is_relative_to(owner) for owner in owners)`, which is
        # O(files x owners) of an expensive path comparison; on this bundle it
        # was 22_783 calls and about 6.9s of the load. Walking the resolved
        # path's own parents is O(depth) of hash lookups instead.
        owners = frozenset(
            record.directory.resolve(strict=True) for record in self._records
        )
        for category_root in sorted(category_roots):
            self._validate_category(category_root, owners)

    @staticmethod
    def _validate_category(category_root: Path, owners: frozenset[Path]) -> None:
        if category_root.is_symlink() or not category_root.is_dir():
            msg = f"skill category must be physical: {category_root}"
            raise ValueError(msg)
        for path in catalog_members(category_root):
            mode = path.lstat().st_mode
            if stat.S_ISLNK(mode):
                msg = f"symlink forbidden in skills tree: {path}"
                raise ValueError(msg)
            if stat.S_ISDIR(mode):
                if not any(path.iterdir()):
                    msg = f"empty skill directory is forbidden: {path}"
                    raise ValueError(msg)
                continue
            if not stat.S_ISREG(mode):
                msg = f"unsupported skill resource type: {path}"
                raise ValueError(msg)
            resolved = path.resolve(strict=True)
            if resolved not in owners and not any(
                parent in owners for parent in resolved.parents
            ):
                msg = f"orphan skill resource has no SKILL.md owner: {path}"
                raise ValueError(msg)

    @staticmethod
    def _one_tag(
        path: Path, tags: tuple[str, ...], prefix: str, allowed: frozenset[str]
    ) -> str:
        selected = tuple(tag for tag in tags if tag.startswith(f"{prefix}:"))
        if len(selected) != 1:
            msg = f"{path}: expected exactly one {prefix}:* tag; got {len(selected)}"
            raise ValueError(msg)
        if selected[0] not in allowed:
            msg = f"{path}: unsupported tag: {selected[0]}"
            raise ValueError(msg)
        return selected[0].split(":", 1)[1]

    @staticmethod
    def _validate_detector(path: Path, tag: str) -> None:
        parts = tag.split(":", 3)
        if len(parts) < _DETECTOR_FIELDS:
            msg = f"{path}: invalid detector tag: {tag}"
            raise ValueError(msg)
        kind = parts[1]
        value = ":".join(parts[2:])
        if kind == "marker":
            marker = PurePosixPath(value)
            if (
                marker.is_absolute()
                or marker == PurePosixPath()
                or ".." in marker.parts
            ):
                msg = f"{path}: detector marker escapes project: {tag}"
                raise ValueError(msg)
            return
        if kind == "dependency":
            if len(parts) != _DEPENDENCY_FIELDS or not parts[2] or not parts[3]:
                msg = f"{path}: dependency detector requires ecosystem and name: {tag}"
                raise ValueError(msg)
            return
        if kind == "owned-extension":
            if "/" in value or not value.startswith(".") or value in {".", ".."}:
                msg = f"{path}: invalid owned extension detector: {tag}"
                raise ValueError(msg)
            return
        if kind not in {"owned-glob", "opt-in", "selected-tag"} or not value:
            msg = f"{path}: unsupported detector tag: {tag}"
            raise ValueError(msg)

    @staticmethod
    def _skill_tags(
        skill_file: Path, frontmatter: Mapping[str, object]
    ) -> tuple[str, ...]:
        if "metadata" not in frontmatter:
            msg = f"{skill_file}: metadata is required"
            raise ValueError(msg)
        metadata = cast_mapping(frontmatter["metadata"], f"{skill_file}: metadata")
        if "aihub.tags" not in metadata:
            msg = f"{skill_file}: metadata.aihub.tags is required"
            raise ValueError(msg)
        raw_tags = metadata["aihub.tags"]
        if not isinstance(raw_tags, str):
            msg = f"{skill_file}: metadata.aihub.tags must be a JSON string"
            raise TypeError(msg)
        decoded = json.loads(raw_tags)
        if not isinstance(decoded, list) or not all(
            isinstance(item, str) for item in decoded
        ):
            msg = f"{skill_file}: metadata.aihub.tags must encode strings"
            raise TypeError(msg)
        tags = tuple(cast(list[str], decoded))
        Catalog._validate_tag_names(skill_file, tags)
        return tags

    @staticmethod
    def _validate_tag_names(skill_file: Path, tags: tuple[str, ...]) -> None:
        if len(tags) != len(set(tags)):
            msg = f"{skill_file}: tags must be unique"
            raise ValueError(msg)
        if tags != tuple(sorted(tags)):
            msg = f"{skill_file}: tags must be sorted"
            raise ValueError(msg)
        for tag in tags:
            if _TAG.fullmatch(tag) is None:
                msg = f"{skill_file}: invalid tag: {tag}"
                raise ValueError(msg)
            if tag.split(":", 1)[0] not in _TAG_NAMESPACES:
                msg = f"{skill_file}: unsupported tag namespace: {tag}"
                raise ValueError(msg)

    def _validate_activation(
        self, skill_file: Path, activation: str, detectors: tuple[str, ...]
    ) -> None:
        requires_runtime = activation in {"detected", "detected-or-opt-in"}
        if requires_runtime and not any(
            not tag.startswith("detect:opt-in:") for tag in detectors
        ):
            msg = f"{skill_file}: activation:{activation} requires runtime detector"
            raise ValueError(msg)
        if activation in {"opt-in", "detected-or-opt-in"} and not any(
            tag.startswith("detect:opt-in:") for tag in detectors
        ):
            msg = f"{skill_file}: activation:{activation} requires opt-in detector"
            raise ValueError(msg)
        for detector in detectors:
            self._validate_detector(skill_file, detector)

    def _routing(
        self, skill_file: Path, category: SkillCategory, tags: tuple[str, ...]
    ) -> tuple[tuple[str, ...], str | None, tuple[str, ...], tuple[str, ...]]:
        route_tags = tuple(tag for tag in tags if tag.startswith("route:"))
        activation_tags = tuple(tag for tag in tags if tag.startswith("activation:"))
        detectors = tuple(tag for tag in tags if tag.startswith("detect:"))
        subjects = tuple(
            tag.split(":", 1)[1] for tag in tags if tag.startswith("subject:")
        )
        routes: tuple[str, ...] = ()
        activation: str | None = None
        if category.conditional:
            if not route_tags or any(tag not in self._route_tags for tag in route_tags):
                msg = (
                    f"{skill_file}: conditional skill requires at least one of "
                    f"{', '.join(sorted(self._route_tags))}; got "
                    f"{', '.join(route_tags) or 'none'}"
                )
                raise ValueError(msg)
            routes = tuple(tag.split(":", 1)[1] for tag in route_tags)
            activation = self._one_tag(
                skill_file, tags, "activation", self._activation_tags
            )
            if not subjects:
                msg = (
                    f"{skill_file}: conditional skill requires at least one "
                    f"subject:* tag"
                )
                raise ValueError(msg)
            unknown_subjects = frozenset(subjects) - self._subjects
            if unknown_subjects:
                raise ValueError(
                    f"{skill_file}: unsupported subjects: "
                    + ", ".join(sorted(unknown_subjects))
                )
            self._validate_activation(skill_file, activation, detectors)
        elif route_tags or activation_tags or detectors or subjects:
            msg = f"{skill_file}: {category.value} distribution is path-owned"
            raise ValueError(msg)

        return routes, activation, subjects, detectors

    def _record(
        self, skill_file: Path, category: SkillCategory, slug: str
    ) -> SkillRecord:
        source = source_text(skill_file, self._captured)
        frontmatter, body = self._skill_document(skill_file, source)
        tags = self._skill_tags(skill_file, frontmatter)
        usage = self._one_tag(skill_file, tags, "usage", self._usage_tags)

        parents = tuple(
            tag.split(":", 1)[1] for tag in tags if tag.startswith("extends:")
        )
        if any(_NAME.fullmatch(parent) is None for parent in parents):
            msg = f"{skill_file}: invalid extends:* skill name"
            raise ValueError(msg)
        if slug in parents:
            msg = f"{skill_file}: a skill cannot extend itself"
            raise ValueError(msg)
        routes, activation, subjects, detectors = self._routing(
            skill_file, category, tags
        )
        record = SkillRecord(
            slug,
            category,
            skill_file.parent,
            cast(str, frontmatter["description"]),
            tags,
            usage,
            routes,
            activation,
            subjects,
            detectors,
            parents,
            tuple(
                self._resource_policy.resource(self.root, path, captured=self._captured)
                for path in self.physical_tree(skill_file.parent)
                if path.is_file() and path != skill_file
            ),
        )
        self._validate_record(record, source, body)
        return record

    def _discover(self) -> tuple[SkillRecord, ...]:
        skills_root = self.root / "skills"
        if skills_root.is_symlink() or not skills_root.is_dir():
            msg = f"skills root must be a physical directory: {skills_root}"
            raise ValueError(msg)
        skill_files = tuple(sorted(skills_root.rglob("SKILL.md")))
        if not skill_files:
            msg = f"skill inventory is empty: {skills_root}"
            raise ValueError(msg)
        records: list[SkillRecord] = []
        names: set[str] = set()
        for skill_file in skill_files:
            relative = skill_file.relative_to(skills_root)
            if len(relative.parts) not in {3, 4}:
                msg = (
                    f"{skill_file}: skill path must be <category>/<slug>/SKILL.md "
                    "or <category>/<subcategory>/<slug>/SKILL.md"
                )
                raise ValueError(msg)
            raw_category, *_, slug, filename = relative.parts
            if filename != "SKILL.md" or skill_file.is_symlink():
                msg = f"{skill_file}: skill source must be physical SKILL.md"
                raise ValueError(msg)
            category = SkillCategory(raw_category)
            record = self._record(skill_file, category, slug)
            if record.name in names:
                msg = f"{skill_file}: duplicate skill name: {record.name}"
                raise ValueError(msg)
            names.add(record.name)
            records.append(record)
        return tuple(sorted(records, key=lambda record: record.name))

    def _validate_hierarchy(self) -> None:
        """Validate the explicit general-to-specialized skill dependency DAG.

        Raises:
            ValueError: If a parent is missing, too specific or absent from the router.

        """
        by_name = {record.name: record for record in self._records}
        ranks = {
            SkillCategory.AGENT_WIDE: 0,
            SkillCategory.PROJECT_WIDE: 0,
            SkillCategory.TECHNOLOGY: 1,
            SkillCategory.FRAMEWORK: 2,
            SkillCategory.TOOL: 2,
            SkillCategory.DOMAIN: 2,
        }
        for record in self._records:
            router = source_text(record.directory / "SKILL.md", self._captured)
            for parent_name in record.parents:
                parent = by_name.get(parent_name)
                if parent is None:
                    msg = (
                        f"{record.directory / 'SKILL.md'}: unknown parent skill: "
                        f"{parent_name}"
                    )
                    raise ValueError(msg)
                if ranks[parent.category] > ranks[record.category]:
                    msg = (
                        f"{record.directory / 'SKILL.md'}: parent {parent_name!r} is "
                        "more specialized than its child"
                    )
                    raise ValueError(msg)
                if f"${parent_name}" not in router:
                    msg = (
                        f"{record.directory / 'SKILL.md'}: parent ${parent_name} must "
                        "be referenced explicitly"
                    )
                    raise ValueError(msg)

        self._validate_cycles(by_name)

    @staticmethod
    def _validate_cycles(by_name: Mapping[str, SkillRecord]) -> None:
        visited: set[str] = set()
        active: list[str] = []

        def visit(name: str) -> None:
            if name in visited:
                return
            if name in active:
                start = active.index(name)
                cycle = " -> ".join((*active[start:], name))
                msg = f"cyclic skill hierarchy: {cycle}"
                raise ValueError(msg)
            active.append(name)
            for parent_name in by_name[name].parents:
                visit(parent_name)
            active.pop()
            visited.add(name)

        for name in sorted(by_name):
            visit(name)

    def records(self) -> tuple[SkillRecord, ...]:
        """Return the validated inventory in name order."""
        return self._records


__all__ = (
    "NON_PORTABLE_PROJECT_REFERENCE",
    "Catalog",
    "SkillCategory",
    "SkillRecord",
)
