"""Strict provider-neutral command discovery."""

# Copyright 2026 Datacosmos. SPDX-License-Identifier: MIT

from __future__ import annotations

import json
import re
import stat
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import cast

from agents_governance.approvals import core_tags, resolve_approval_tags
from agents_governance.frontmatter import cast_mapping, parse_frontmatter
from agents_governance.resources import CatalogResource, source_text

_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
_DESCRIPTION_LIMIT = 160
_TOP_LEVEL_FIELDS = frozenset({"name", "description", "argument-hint", "metadata"})
_METADATA_FIELDS = frozenset({"aihub.tags"})
_ARGUMENTS = "$ARGUMENTS"


class CommandRoute(StrEnum):
    AGENT = "agent"
    PROJECT = "project"


@dataclass(frozen=True)
class CommandSpec:
    path: Path
    name: str
    description: str
    argument_hint: str | None
    tags: tuple[str, ...]
    route: CommandRoute
    body: str

    def __post_init__(self) -> None:
        _validate_spec(self)

    @property
    def uses_arguments(self) -> bool:
        return _ARGUMENTS in self.body


def _short_sentence(value: str) -> bool:
    return (
        value == value.strip()
        and 0 < len(value) <= _DESCRIPTION_LIMIT
        and "\n" not in value
        and "\r" not in value
        and value[-1] in ".!?"
        and not any(mark in value[:-1] for mark in ".!?")
    )


def _argument_hint_valid(value: str) -> bool:
    return (
        value == value.strip()
        and bool(value)
        and len(value) <= _DESCRIPTION_LIMIT
        and "\n" not in value
        and "\r" not in value
    )


def _validate_spec(spec: CommandSpec) -> None:
    if (
        not isinstance(spec.name, str)
        or _SLUG.fullmatch(spec.name) is None
        or spec.path.stem != spec.name
    ):
        raise ValueError("command name must equal its lowercase filename slug")
    if not isinstance(spec.description, str) or not _short_sentence(spec.description):
        raise ValueError("command description must be one short sentence")
    if spec.argument_hint is not None and (
        not isinstance(spec.argument_hint, str)
        or not _argument_hint_valid(spec.argument_hint)
    ):
        raise ValueError("command argument-hint must be one short non-empty line")
    if not spec.body.strip():
        raise ValueError("command body must be non-empty")
    if spec.uses_arguments and spec.argument_hint is None:
        raise ValueError("command argument-hint is required with $ARGUMENTS")
    if not isinstance(spec.route, CommandRoute):
        raise TypeError("command route must be typed")
    expected = {f"route:{spec.route.value}"}
    if len(spec.tags) != len(set(spec.tags)) or tuple(sorted(spec.tags)) != spec.tags:
        raise ValueError("command tags must be unique and sorted")
    if set(core_tags(spec.tags)) != expected:
        raise ValueError(
            "command tags must contain only the typed route value and approval tags"
        )


def _tags(path: Path, raw: object) -> tuple[tuple[str, ...], CommandRoute]:
    if not isinstance(raw, str):
        raise TypeError(f"{path}: metadata.aihub.tags must be a JSON string")
    decoded = json.loads(raw)
    if not isinstance(decoded, list) or not all(
        isinstance(item, str) for item in decoded
    ):
        raise TypeError(f"{path}: command tags must encode an array of strings")
    tags = tuple(cast(list[str], decoded))
    route_values = tuple(
        tag.removeprefix("route:") for tag in tags if tag.startswith("route:")
    )
    if len(route_values) != 1:
        raise ValueError(f"{path}: command requires exactly one route")
    route = CommandRoute(route_values[0])
    return tags, route


def _load_command(
    path: Path, captured: Mapping[Path, CatalogResource] | None = None
) -> CommandSpec:
    payload, body = parse_frontmatter(path, text=source_text(path, captured))
    unknown = frozenset(payload) - _TOP_LEVEL_FIELDS
    if unknown:
        raise ValueError(
            f"{path}: unknown command frontmatter fields: {', '.join(sorted(unknown))}"
        )
    if "name" not in payload:
        raise ValueError(f"{path}: command name is required")
    name = cast(str, payload["name"])
    if "description" not in payload:
        raise ValueError(f"{path}: command description is required")
    description = cast(str, payload["description"])
    argument_hint: str | None = None
    if "argument-hint" in payload:
        raw_hint = payload["argument-hint"]
        if raw_hint is None:
            raise ValueError(f"{path}: command argument-hint must be one short line")
        argument_hint = cast(str, raw_hint)
    if "metadata" not in payload:
        raise ValueError(f"{path}: command metadata is required")
    typed_metadata = cast_mapping(payload["metadata"], f"{path}: command metadata")
    if frozenset(typed_metadata) != _METADATA_FIELDS:
        raise ValueError(f"{path}: command metadata fields must equal aihub.tags")
    tags, route = _tags(path, typed_metadata["aihub.tags"])
    try:
        return CommandSpec(path, name, description, argument_hint, tags, route, body)
    except ValueError as failure:
        raise ValueError(f"{path}: {failure}") from failure


def audit_command_specs(
    root: Path,
    skill_names: Iterable[str] = (),
    *,
    captured: Mapping[Path, CatalogResource] | None = None,
) -> tuple[CommandSpec, ...]:
    """Return all commands or raise on the first source/layout/collision defect."""

    command_root = root / "commands"
    if command_root.is_symlink() or not command_root.is_dir():
        raise ValueError(f"command root must be a physical directory: {command_root}")
    collisions = frozenset(skill_names)
    commands: list[CommandSpec] = []
    for path in sorted(command_root.rglob("*.md"), key=lambda item: item.name):
        metadata = path.lstat()
        if path.is_symlink() or not stat.S_ISREG(metadata.st_mode):
            raise ValueError(f"command must be a physical regular file: {path}")
        rel = path.relative_to(command_root)
        if (
            not _SLUG.fullmatch(rel.parent.name)
            or path.suffix != ".md"
            or _SLUG.fullmatch(path.stem) is None
        ):
            raise ValueError(
                f"command must use commands/<category>/<slug>.md layout: {path}"
            )
        spec = _load_command(path, captured)
        resolve_approval_tags(root, spec.tags, path)
        if spec.name in collisions:
            raise ValueError(
                f"{path}: command slug collides with canonical skill: {spec.name}"
            )
        commands.append(spec)
    if not commands:
        raise ValueError(f"command inventory is empty: {command_root}")
    return tuple(commands)


__all__ = (
    "CommandRoute",
    "CommandSpec",
    "audit_command_specs",
)
