"""Strict provider-neutral command discovery."""

# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT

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
    """Supported routing destinations for a command."""

    AGENT = "agent"
    PROJECT = "project"


@dataclass(frozen=True)
class CommandSpec:
    """A parsed command and the constraints declared in its source."""

    path: Path
    name: str
    description: str
    argument_hint: str | None
    tags: tuple[str, ...]
    route: CommandRoute
    body: str

    def __post_init__(self) -> None:
        """Validate the contract before exposing the immutable record."""
        _validate_spec(self)

    @property
    def uses_arguments(self) -> bool:
        """Whether the command body expands its argument placeholder."""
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
        msg = "command name must equal its lowercase filename slug"
        raise ValueError(msg)
    if not isinstance(spec.description, str) or not _short_sentence(spec.description):
        msg = "command description must be one short sentence"
        raise ValueError(msg)
    if spec.argument_hint is not None and (
        not isinstance(spec.argument_hint, str)
        or not _argument_hint_valid(spec.argument_hint)
    ):
        msg = "command argument-hint must be one short non-empty line"
        raise ValueError(msg)
    if not spec.body.strip():
        msg = "command body must be non-empty"
        raise ValueError(msg)
    if spec.uses_arguments and spec.argument_hint is None:
        msg = "command argument-hint is required with $ARGUMENTS"
        raise ValueError(msg)
    if not isinstance(spec.route, CommandRoute):
        msg = "command route must be typed"
        raise TypeError(msg)
    expected = {f"route:{spec.route.value}"}
    if len(spec.tags) != len(set(spec.tags)) or tuple(sorted(spec.tags)) != spec.tags:
        msg = "command tags must be unique and sorted"
        raise ValueError(msg)
    if set(core_tags(spec.tags)) != expected:
        msg = "command tags must contain only the typed route value and approval tags"
        raise ValueError(msg)


def _tags(path: Path, raw: object) -> tuple[tuple[str, ...], CommandRoute]:
    if not isinstance(raw, str):
        msg = f"{path}: metadata.aihub.tags must be a JSON string"
        raise TypeError(msg)
    decoded = json.loads(raw)
    if not isinstance(decoded, list) or not all(
        isinstance(item, str) for item in decoded
    ):
        msg = f"{path}: command tags must encode an array of strings"
        raise TypeError(msg)
    tags = tuple(cast(list[str], decoded))
    route_values = tuple(
        tag.removeprefix("route:") for tag in tags if tag.startswith("route:")
    )
    if len(route_values) != 1:
        msg = f"{path}: command requires exactly one route"
        raise ValueError(msg)
    route = CommandRoute(route_values[0])
    return tags, route


def _load_command(
    path: Path, captured: Mapping[Path, CatalogResource] | None = None
) -> CommandSpec:
    payload, body = parse_frontmatter(path, text=source_text(path, captured))
    unknown = frozenset(payload) - _TOP_LEVEL_FIELDS
    if unknown:
        msg = (
            f"{path}: unknown command frontmatter fields: {', '.join(sorted(unknown))}"
        )
        raise ValueError(msg)
    if "name" not in payload:
        msg = f"{path}: command name is required"
        raise ValueError(msg)
    name = cast(str, payload["name"])
    if "description" not in payload:
        msg = f"{path}: command description is required"
        raise ValueError(msg)
    description = cast(str, payload["description"])
    argument_hint: str | None = None
    if "argument-hint" in payload:
        raw_hint = payload["argument-hint"]
        if raw_hint is None:
            msg = f"{path}: command argument-hint must be one short line"
            raise ValueError(msg)
        argument_hint = cast(str, raw_hint)
    if "metadata" not in payload:
        msg = f"{path}: command metadata is required"
        raise ValueError(msg)
    typed_metadata = cast_mapping(payload["metadata"], f"{path}: command metadata")
    if frozenset(typed_metadata) != _METADATA_FIELDS:
        msg = f"{path}: command metadata fields must equal aihub.tags"
        raise ValueError(msg)
    tags, route = _tags(path, typed_metadata["aihub.tags"])
    try:
        return CommandSpec(path, name, description, argument_hint, tags, route, body)
    except ValueError as failure:
        msg = f"{path}: {failure}"
        raise ValueError(msg) from failure


def audit_command_specs(
    root: Path,
    skill_names: Iterable[str] = (),
    *,
    captured: Mapping[Path, CatalogResource] | None = None,
) -> tuple[CommandSpec, ...]:
    """Return all commands or raise on the first source/layout/collision defect.

    Field and tag validators propagate ``TypeError`` for invalid types.

    Raises:
        ValueError: The command inventory has an invalid layout or name collision.

    """
    command_root = root / "commands"
    if command_root.is_symlink() or not command_root.is_dir():
        msg = f"command root must be a physical directory: {command_root}"
        raise ValueError(msg)
    collisions = frozenset(skill_names)
    commands: list[CommandSpec] = []
    for path in sorted(command_root.rglob("*.md"), key=lambda item: item.name):
        metadata = path.lstat()
        if path.is_symlink() or not stat.S_ISREG(metadata.st_mode):
            msg = f"command must be a physical regular file: {path}"
            raise ValueError(msg)
        rel = path.relative_to(command_root)
        if (
            not _SLUG.fullmatch(rel.parent.name)
            or path.suffix != ".md"
            or _SLUG.fullmatch(path.stem) is None
        ):
            msg = f"command must use commands/<category>/<slug>.md layout: {path}"
            raise ValueError(msg)
        spec = _load_command(path, captured)
        resolve_approval_tags(root, spec.tags, path)
        if spec.name in collisions:
            msg = f"{path}: command slug collides with canonical skill: {spec.name}"
            raise ValueError(msg)
        commands.append(spec)
    if not commands:
        msg = f"command inventory is empty: {command_root}"
        raise ValueError(msg)
    return tuple(commands)


__all__ = (
    "CommandRoute",
    "CommandSpec",
    "audit_command_specs",
)
