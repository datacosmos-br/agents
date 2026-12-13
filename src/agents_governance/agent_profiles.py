# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Strict provider-neutral agent-profile discovery."""

from __future__ import annotations

import json
import re
import stat
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import cast

from agents_governance.approvals import APPROVAL_NAMESPACES, resolve_approval_tags
from agents_governance.catalog import NON_PORTABLE_PROJECT_REFERENCE
from agents_governance.frontmatter import parse_frontmatter
from agents_governance.resources import CatalogResource, source_text

_DETECTOR_FIELDS = 3
_DISTRIBUTIONS = frozenset({"agent-wide", "project-wide"})
_ACTIVATIONS = frozenset({
    "activation:always",
    "activation:detected",
    "activation:opt-in",
})
_MODES = frozenset({
    "mode:debug",
    "mode:execute",
    "mode:operate",
    "mode:plan",
    "mode:review",
})
_PROMPT_DEFENSE_RULE = "rules/security/prompt-defense.md"
_INLINE_PROMPT_DEFENSE = "## Prompt Defense Baseline"
_TOP_LEVEL_FIELDS = frozenset({"name", "description", "tools", "metadata", "model"})
_TOOL = re.compile(r"[A-Za-z0-9_.:-]+\Z")
_MCP_CAPABILITY = re.compile(
    r"mcp:(?P<server>[a-z0-9][a-z0-9-]*):(?P<tool>[A-Za-z0-9][A-Za-z0-9_.-]*)\Z"
)
_CANONICAL_CAPABILITIES = frozenset({
    "filesystem:glob",
    "filesystem:grep",
    "filesystem:read",
    "filesystem:write",
    "shell:execute",
    "web:fetch",
    "web:search",
})


@dataclass(frozen=True)
class AgentProfile:
    """Provider-neutral instructions, activation metadata and capabilities."""

    path: Path
    name: str
    description: str
    distribution: str
    tags: tuple[str, ...]
    rule_paths: tuple[str, ...]
    tools: tuple[str, ...]
    activation: str
    mode: str
    detectors: tuple[str, ...]
    instructions: str


def _frontmatter(
    path: Path, captured: Mapping[Path, CatalogResource] | None = None
) -> tuple[dict[str, object], str]:
    metadata, instructions = parse_frontmatter(path, text=source_text(path, captured))
    unknown = frozenset(metadata) - _TOP_LEVEL_FIELDS
    if unknown:
        msg = f"{path}: unknown agent fields: {', '.join(sorted(unknown))}"
        raise ValueError(msg)
    return metadata, instructions


def _tag_values(path: Path, metadata: dict[str, object]) -> tuple[str, ...]:
    if "metadata" not in metadata:
        msg = f"{path}: metadata is required"
        raise ValueError(msg)
    container = metadata["metadata"]
    if not isinstance(container, dict) or frozenset(container) != {"aihub.tags"}:
        msg = f"{path}: metadata fields must equal aihub.tags"
        raise ValueError(msg)
    raw = cast(dict[str, object], container)["aihub.tags"]
    if not isinstance(raw, str):
        msg = f"{path}: metadata.aihub.tags must be a JSON string"
        raise TypeError(msg)
    loaded = json.loads(raw)
    if not isinstance(loaded, list) or not all(
        isinstance(item, str) and item and not any(char.isspace() for char in item)
        for item in loaded
    ):
        msg = f"{path}: agent tags must encode non-empty strings"
        raise TypeError(msg)
    tags = tuple(cast(list[str], loaded))
    if len(tags) != len(set(tags)):
        msg = f"{path}: agent tags must be unique"
        raise ValueError(msg)
    if tags != tuple(sorted(tags)):
        msg = f"{path}: agent tags must be sorted"
        raise ValueError(msg)
    return tags


def _one_tag(
    path: Path,
    tags: tuple[str, ...],
    prefix: str,
    allowed: frozenset[str] | None = None,
) -> str:
    selected = tuple(tag for tag in tags if tag.startswith(prefix))
    if len(selected) != 1:
        msg = f"{path}: exactly one {prefix} tag is required"
        raise ValueError(msg)
    if allowed is not None and selected[0] not in allowed:
        msg = f"{path}: unsupported tag: {selected[0]}"
        raise ValueError(msg)
    if selected[0] == prefix:
        msg = f"{path}: empty {prefix} tag is forbidden"
        raise ValueError(msg)
    return selected[0]


def _validate_detector(path: Path, detector: str) -> None:
    parts = detector.split(":", 2)
    if (
        len(parts) != _DETECTOR_FIELDS
        or parts[1] not in {"dependency", "extension", "marker"}
        or not parts[2]
    ):
        msg = f"{path}: unsupported detector tag: {detector}"
        raise ValueError(msg)
    value = parts[2]
    if parts[1] == "marker":
        marker = PurePosixPath(value)
        if marker.is_absolute() or marker == PurePosixPath() or ".." in marker.parts:
            msg = f"{path}: detector marker escapes project: {detector}"
            raise ValueError(msg)
    elif "/" in value or "\\" in value or any(char.isspace() for char in value):
        msg = f"{path}: invalid detector value: {detector}"
        raise ValueError(msg)


def _validate_tags(
    root: Path, path: Path, distribution: str, tags: tuple[str, ...]
) -> tuple[str, str, tuple[str, ...]]:
    activation_tag = _one_tag(path, tags, "activation:", _ACTIVATIONS)
    mode_tag = _one_tag(path, tags, "mode:", _MODES)
    detectors = tuple(tag for tag in tags if tag.startswith("detect:"))
    if distribution == "agent-wide" and activation_tag != "activation:always":
        msg = f"{path}: agent-wide profiles require activation:always"
        raise ValueError(msg)
    if distribution == "project-wide" and activation_tag == "activation:always":
        msg = f"{path}: project-wide profiles forbid activation:always"
        raise ValueError(msg)
    if activation_tag == "activation:detected" and not detectors:
        msg = f"{path}: detected profiles require a detector"
        raise ValueError(msg)
    if activation_tag != "activation:detected" and detectors:
        msg = f"{path}: detectors require activation:detected"
        raise ValueError(msg)
    for detector in detectors:
        _validate_detector(path, detector)
    resolve_approval_tags(root, tags, path)
    approval = frozenset(
        tag for tag in tags if tag.split(":", 1)[0] in APPROVAL_NAMESPACES
    )
    known = {activation_tag, mode_tag, *detectors, *approval}
    if set(tags) != known:
        msg = f"{path}: unsupported agent tag"
        raise ValueError(msg)
    return (
        activation_tag.removeprefix("activation:"),
        mode_tag.removeprefix("mode:"),
        detectors,
    )


def _tools(path: Path, raw: object) -> tuple[str, ...]:
    if raw is None:
        return ()
    if isinstance(raw, str):
        values = tuple(part.strip() for part in raw.split(","))
    elif isinstance(raw, list) and all(isinstance(item, str) for item in raw):
        values = tuple(cast(list[str], raw))
    else:
        msg = f"{path}: tools must be a string or string array"
        raise TypeError(msg)
    if not values or any(
        value != value.strip() or _TOOL.fullmatch(value) is None for value in values
    ):
        msg = f"{path}: tools must be provider-neutral capability names"
        raise ValueError(msg)
    if len(values) != len(set(values)):
        msg = f"{path}: tools must be unique"
        raise ValueError(msg)
    for value in values:
        if (
            value not in _CANONICAL_CAPABILITIES
            and _MCP_CAPABILITY.fullmatch(value) is None
        ):
            msg = f"{path}: unsupported provider-neutral capability: {value}"
            raise ValueError(msg)
    return values


def _candidate_paths(agents: Path) -> tuple[Path, ...]:
    entries = tuple(sorted(agents.iterdir(), key=lambda path: path.name))
    if {entry.name for entry in entries} != _DISTRIBUTIONS:
        msg = "agents root must contain exactly agent-wide and project-wide"
        raise ValueError(msg)
    candidates: list[Path] = []
    for distribution in entries:
        if distribution.is_symlink() or not distribution.is_dir():
            msg = f"agent distribution must be physical: {distribution}"
            raise ValueError(msg)
        for path in sorted(distribution.iterdir(), key=lambda item: item.name):
            metadata = path.lstat()
            if (
                path.is_symlink()
                or not stat.S_ISREG(metadata.st_mode)
                or path.suffix != ".md"
            ):
                msg = f"agent profile must be a flat physical Markdown file: {path}"
                raise ValueError(msg)
            candidates.append(path)
    if not candidates:
        msg = f"agent profile inventory is empty: {agents}"
        raise ValueError(msg)
    return tuple(candidates)


def _profile(
    repository: Path, path: Path, metadata: dict[str, object], instructions: str
) -> AgentProfile:
    if "description" not in metadata:
        msg = f"{path}: description is required"
        raise ValueError(msg)
    description = metadata["description"]
    if (
        not isinstance(description, str)
        or not description
        or description != description.strip()
    ):
        msg = f"{path}: description must be non-empty and trimmed"
        raise ValueError(msg)
    if "model" in metadata:
        msg = f"{path}: provider-neutral agents must not declare model"
        raise ValueError(msg)
    distribution = path.parent.name
    if distribution == "project-wide" and NON_PORTABLE_PROJECT_REFERENCE.search(
        f"{description}\n{instructions}"
    ):
        msg = f"{path}: project-wide profile is not portable"
        raise ValueError(msg)
    if _INLINE_PROMPT_DEFENSE in instructions:
        msg = f"{path}: prompt defense must be composed from its owner"
        raise ValueError(msg)
    tags = _tag_values(path, metadata)
    activation, mode, detectors = _validate_tags(repository, path, distribution, tags)
    return AgentProfile(
        path,
        path.stem,
        description,
        distribution,
        tags,
        (_PROMPT_DEFENSE_RULE,),
        _tools(path, metadata.get("tools")),
        activation,
        mode,
        detectors,
        instructions,
    )


def audit_agent_profiles(
    root: Path, *, captured: Mapping[Path, CatalogResource] | None = None
) -> tuple[AgentProfile, ...]:
    """Return every agent profile or raise on the first contract defect.

    The metadata validators propagate ``TypeError`` for invalid tags or tools.

    Raises:
        ValueError: If the source, defense rule or a profile identity is invalid.

    """
    repository = root.resolve(strict=True)
    agents = repository / "agents"
    if agents.is_symlink() or not agents.is_dir():
        msg = f"agents root must be a physical directory: {agents}"
        raise ValueError(msg)
    rule = repository / _PROMPT_DEFENSE_RULE
    if rule.is_symlink() or not rule.is_file():
        msg = f"prompt-defense owner must be a physical file: {rule}"
        raise ValueError(msg)
    profiles: list[AgentProfile] = []
    names: set[str] = set()
    for path in _candidate_paths(agents):
        metadata, instructions = _frontmatter(path, captured)
        if "name" not in metadata:
            msg = f"{path}: name is required"
            raise ValueError(msg)
        name = metadata["name"]
        if not isinstance(name, str) or name != path.stem:
            msg = f"{path}: name must equal filename {path.stem!r}"
            raise ValueError(msg)
        if name in names:
            msg = f"{path}: duplicate agent profile name: {name}"
            raise ValueError(msg)
        names.add(name)
        profiles.append(_profile(repository, path, metadata, instructions))
    return tuple(profiles)


__all__ = (
    "AgentProfile",
    "audit_agent_profiles",
)
