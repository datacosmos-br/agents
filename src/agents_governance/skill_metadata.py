# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Strict validation for optional provider UI metadata."""

from __future__ import annotations

import re
import stat
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import cast

import yaml
from yaml.nodes import MappingNode, Node, ScalarNode, SequenceNode

from agents_governance.frontmatter import cast_mapping
from agents_governance.resources import CatalogResource, source_text

_TOP_LEVEL_FIELDS = frozenset({"dependencies", "interface", "policy"})
_LEGACY_TOP_LEVEL_FIELDS = frozenset({"description", "model", "name", "tools"})
_INTERFACE_FIELDS = frozenset({
    "brand_color",
    "default_prompt",
    "display_name",
    "icon_large",
    "icon_small",
    "short_description",
})
_DEPENDENCIES_FIELDS = frozenset({"tools"})
_TOOL_FIELDS = frozenset({"description", "transport", "type", "url", "value"})
_POLICY_FIELDS = frozenset({"allow_implicit_invocation"})
_BRAND_COLOR = re.compile(r"#[0-9A-Fa-f]{6}\Z")
_SHORT_DESCRIPTION_MIN = 25
_SHORT_DESCRIPTION_MAX = 64
_YAML_STRING_TAG = "tag:yaml.org,2002:str"


@dataclass(frozen=True)
class InterfaceMetadata:
    """Optional presentation fields from a skill's interface declaration."""

    display_name: str | None
    short_description: str | None
    icon_small: str | None
    icon_large: str | None
    brand_color: str | None
    default_prompt: str | None


@dataclass(frozen=True)
class ToolDependency:
    """A validated tool requirement identified by its type and value."""

    kind: str
    value: str
    description: str | None
    transport: str | None
    url: str | None


@dataclass(frozen=True)
class SkillMetadata:
    """The interface, dependencies and invocation policy of a skill."""

    path: Path
    interface: InterfaceMetadata | None
    tools: tuple[ToolDependency, ...]
    allow_implicit_invocation: bool | None


def _known_fields(
    value: dict[str, object],
    allowed: frozenset[str],
    field: str,
    *,
    legacy: frozenset[str] = frozenset(),
) -> None:
    unknown = tuple(sorted(frozenset(value) - allowed))
    if not unknown:
        return
    key = unknown[0]
    if key in legacy:
        msg = f"{field}.{key} is a legacy field"
        raise ValueError(msg)
    msg = f"{field}.{key} is not documented"
    raise ValueError(msg)


def _string(value: dict[str, object], key: str, field: str) -> str | None:
    return _required_string(value, key, field) if key in value else None


def _required_string(value: dict[str, object], key: str, field: str) -> str:
    if key not in value:
        msg = f"{field}.{key} is required"
        raise ValueError(msg)
    raw = value[key]
    if not isinstance(raw, str):
        msg = f"{field}.{key} must be a string"
        raise TypeError(msg)
    if not raw.strip():
        msg = f"{field}.{key} must not be empty"
        raise ValueError(msg)
    return raw


def _physical_asset(metadata_path: Path, value: str, field: str) -> None:
    portable = PurePosixPath(value)
    if (
        portable.is_absolute()
        or not value.startswith("./assets/")
        or ".." in portable.parts
        or "\\" in value
    ):
        msg = f"interface.{field} must be a contained ./assets/ path"
        raise ValueError(msg)
    skill = metadata_path.parents[1]
    assets = skill / "assets"
    asset = skill.joinpath(*portable.parts)
    cursor = skill
    for part in portable.parts:
        cursor /= part
        if cursor.is_symlink():
            msg = f"interface.{field} must not traverse a symlink"
            raise ValueError(msg)
    asset.resolve(strict=True).relative_to(assets.resolve(strict=True))
    if not stat.S_ISREG(asset.lstat().st_mode):
        msg = f"interface.{field} must be a regular file"
        raise ValueError(msg)


def _interface(
    metadata_path: Path, skill_name: str, value: object
) -> InterfaceMetadata:
    section = cast_mapping(value, "interface")
    _known_fields(section, _INTERFACE_FIELDS, "interface")
    display_name = _string(section, "display_name", "interface")
    short_description = _string(section, "short_description", "interface")
    icon_small = _string(section, "icon_small", "interface")
    icon_large = _string(section, "icon_large", "interface")
    brand_color = _string(section, "brand_color", "interface")
    default_prompt = _string(section, "default_prompt", "interface")
    if short_description is not None and not (
        _SHORT_DESCRIPTION_MIN <= len(short_description) <= _SHORT_DESCRIPTION_MAX
    ):
        msg = (
            "interface.short_description must contain "
            f"{_SHORT_DESCRIPTION_MIN}-{_SHORT_DESCRIPTION_MAX} characters"
        )
        raise ValueError(msg)
    if brand_color is not None and _BRAND_COLOR.fullmatch(brand_color) is None:
        msg = "interface.brand_color must be a six-digit hexadecimal color"
        raise ValueError(msg)
    if default_prompt is not None:
        reference = re.compile(
            rf"(?<![A-Za-z0-9_-])\${re.escape(skill_name)}(?![A-Za-z0-9_-])"
        )
        if reference.search(default_prompt) is None:
            msg = f"interface.default_prompt must mention ${skill_name} exactly"
            raise ValueError(msg)
    if icon_small is not None:
        _physical_asset(metadata_path, icon_small, "icon_small")
    if icon_large is not None:
        _physical_asset(metadata_path, icon_large, "icon_large")
    return InterfaceMetadata(
        display_name,
        short_description,
        icon_small,
        icon_large,
        brand_color,
        default_prompt,
    )


def _dependencies(value: object) -> tuple[ToolDependency, ...]:
    section = cast_mapping(value, "dependencies")
    _known_fields(section, _DEPENDENCIES_FIELDS, "dependencies")
    if "tools" not in section:
        return ()
    raw_tools = section["tools"]
    if not isinstance(raw_tools, list):
        msg = "dependencies.tools must be a list"
        raise TypeError(msg)
    tools: list[ToolDependency] = []
    identities: set[tuple[str, str]] = set()
    for index, raw_tool in enumerate(cast(list[object], raw_tools)):
        field = f"dependencies.tools[{index}]"
        tool = cast_mapping(raw_tool, field)
        _known_fields(tool, _TOOL_FIELDS, field)
        kind = _required_string(tool, "type", field)
        dependency = _required_string(tool, "value", field)
        if kind != "mcp":
            msg = f"{field}.type supports only the documented mcp value"
            raise ValueError(msg)
        identity = kind, dependency
        if identity in identities:
            msg = f"{field} duplicates an earlier dependency"
            raise ValueError(msg)
        identities.add(identity)
        tools.append(
            ToolDependency(
                kind,
                dependency,
                _string(tool, "description", field),
                _string(tool, "transport", field),
                _string(tool, "url", field),
            )
        )
    return tuple(tools)


def _policy(value: object) -> bool | None:
    section = cast_mapping(value, "policy")
    _known_fields(section, _POLICY_FIELDS, "policy")
    if "allow_implicit_invocation" not in section:
        return None
    invocation = section["allow_implicit_invocation"]
    if not isinstance(invocation, bool):
        msg = "policy.allow_implicit_invocation must be a boolean"
        raise TypeError(msg)
    return invocation


def _structure(node: Node, field: str = "document") -> None:
    if isinstance(node, MappingNode):
        seen: set[tuple[str, str]] = set()
        for key_node, value_node in node.value:
            if not isinstance(key_node, ScalarNode):
                msg = f"{field} key must be a scalar"
                raise TypeError(msg)
            identity = key_node.tag, key_node.value
            if identity in seen:
                msg = f"{field}.{key_node.value} is duplicated"
                raise ValueError(msg)
            seen.add(identity)
            # A plain scalar reports style ``None`` under the pure-Python
            # loader and ``""`` under LibYAML. Test for plain explicitly so the
            # rule means the same thing whichever loader parsed the document.
            if key_node.style not in {None, ""}:
                msg = f"{field}.{key_node.value} key must be unquoted"
                raise ValueError(msg)
            _structure(value_node, f"{field}.{key_node.value}")
        return
    if isinstance(node, SequenceNode):
        for index, child in enumerate(node.value):
            _structure(child, f"{field}[{index}]")
        return
    if (
        isinstance(node, ScalarNode)
        and node.tag == _YAML_STRING_TAG
        and node.style not in {"'", '"'}
    ):
        msg = f"{field} string must be quoted"
        raise ValueError(msg)


def _load(
    root: Path,
    path: Path,
    skill_name: str,
    captured: Mapping[Path, CatalogResource] | None = None,
) -> SkillMetadata | None:
    if path.parent.is_symlink() or path.parents[1].is_symlink() or path.is_symlink():
        msg = f"metadata path must be physical: {path.relative_to(root)}"
        raise ValueError(msg)
    if not path.exists():
        return None
    if not stat.S_ISREG(path.lstat().st_mode):
        msg = f"metadata must be a regular file: {path.relative_to(root)}"
        raise ValueError(msg)
    text = source_text(path, captured)
    # One parse, through LibYAML; the node and the document come from the same
    # loader instead of parsing every metadata file twice in pure Python.
    loader = yaml.CSafeLoader(text)
    try:
        node = loader.get_single_node()
        if not isinstance(node, MappingNode):
            msg = f"metadata document must be a mapping: {path.relative_to(root)}"
            raise TypeError(msg)
        payload = loader.construct_document(node)
    finally:
        loader.dispose()
    _structure(node)
    document = cast_mapping(payload, "document")
    _known_fields(
        document,
        _TOP_LEVEL_FIELDS,
        "document",
        legacy=_LEGACY_TOP_LEVEL_FIELDS,
    )
    interface = (
        _interface(path, skill_name, document["interface"])
        if "interface" in document
        else None
    )
    tools = (
        _dependencies(document["dependencies"]) if "dependencies" in document else ()
    )
    invocation = _policy(document["policy"]) if "policy" in document else None
    return SkillMetadata(path, interface, tools, invocation)


def validate(
    root: Path, *, captured: Mapping[Path, CatalogResource] | None = None
) -> tuple[SkillMetadata, ...]:
    """Return all optional metadata documents or raise on the first defect.

    Parsers propagate ``TypeError`` for invalid document, key or field types.

    Raises:
        ValueError: The metadata tree or an enrolled document violates the schema.

    """
    canonical_root = root.resolve(strict=True)
    skills_root = canonical_root / "skills"
    if skills_root.is_symlink() or not skills_root.is_dir():
        msg = f"skills root must be a physical directory: {skills_root}"
        raise ValueError(msg)
    documents: list[SkillMetadata] = []
    for skill_file in sorted(skills_root.rglob("SKILL.md")):
        if skill_file.is_symlink() or not stat.S_ISREG(skill_file.lstat().st_mode):
            msg = f"skill source must be a physical file: {skill_file}"
            raise ValueError(msg)
        metadata = _load(
            canonical_root,
            skill_file.parent / "agents" / "openai.yaml",
            skill_file.parent.name,
            captured,
        )
        if metadata is not None:
            documents.append(metadata)
    return tuple(documents)


__all__ = (
    "InterfaceMetadata",
    "SkillMetadata",
    "ToolDependency",
    "validate",
)
