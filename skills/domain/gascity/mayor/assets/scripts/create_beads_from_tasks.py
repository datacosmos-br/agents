#!/usr/bin/env python3
"""Create Gas City beads and convoys from an approved task plan.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import asyncio
import getopt
import json
import re
import shlex
import sys
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import TypeAlias

PayloadValue: TypeAlias = str | list["PayloadValue"] | dict[str, "PayloadValue"] | None
_QUOTE_PAIR_LENGTH = 2
_LEGACY_COLUMNS = 2
_CREATED_COLUMNS = 4
EXTERNAL_EXECUTABLES = frozenset({"gc"})


PAYLOAD_RE = re.compile(
    r"^## Bead Creation Payload\s*?\n```ya?ml\s*\n(?P<body>.*?)\n```",
    re.MULTILINE | re.DOTALL,
)
CREATED_RE = re.compile(
    r"^## Created Beads\s*?\n.*?(?=^## |\Z)", re.MULTILINE | re.DOTALL
)
FRONT_MATTER_RE = re.compile(r"\A---\n(?P<body>.*?)\n---\n", re.DOTALL)
VALID_TYPES = {"feature", "bug", "task", "chore", "docs"}
VALID_PRIORITIES = {"0", "1", "2", "3", "4", "P0", "P1", "P2", "P3", "P4"}
LEGACY_WORK_OPTION_METADATA = {
    "gc.model": "opt_model",
    "gc.reasoning": "opt_effort",
    "gc.effort": "opt_effort",
}


class PlanError(Exception):
    """Report an invalid task plan or a failed Gas City command."""


def _strip_comment(text: str) -> str:
    quote = ""
    index = 0
    while index < len(text):
        char = text[index]
        if quote:
            if quote == "'" and char == "'":
                if text[index : index + 2] == "''":
                    index += 2
                    continue
                quote = ""
            elif quote == '"' and char == '"':
                quote = ""
            elif quote == '"' and char == "\\":
                index += 2
                continue
        elif char in {"'", '"'}:
            quote = char
        elif char == "#" and (index == 0 or text[index - 1] in " \t"):
            return text[:index].rstrip()
        index += 1
    return text.rstrip()


def _unquote(text: str) -> str:
    if len(text) >= _QUOTE_PAIR_LENGTH and text[0] == text[-1] == "'":
        return text[1:-1].replace("''", "'")
    if len(text) >= _QUOTE_PAIR_LENGTH and text[0] == text[-1] == '"':
        try:
            return json.loads(text)
        except json.JSONDecodeError as exc:
            message = f"invalid quoted scalar {text!r}: {exc}"
            raise PlanError(message) from exc
    return text


def _parse_scalar(raw: str) -> str | None:
    text = raw.strip()
    if not text:
        return None
    if text[0] in "[{":
        message = f"flow collections are not supported: {text!r}"
        raise PlanError(message)
    if text[0] in "&*!|>":
        message = f"unsupported YAML syntax: {text!r}"
        raise PlanError(message)
    return _unquote(text)


def _split_pair(content: str) -> tuple[str, str] | None:
    quote = ""
    for index, char in enumerate(content):
        if quote:
            if (quote == "'" and char == "'") or (quote == '"' and char == '"'):
                quote = ""
        elif char in {"'", '"'}:
            quote = char
        elif char == ":" and (index + 1 == len(content) or content[index + 1] in " \t"):
            return _unquote(content[:index].strip()), content[index + 1 :].strip()
    return None


def _payload_lines(text: str) -> list[tuple[int, str]]:
    lines: list[tuple[int, str]] = []
    for raw in text.splitlines():
        leading = raw[: len(raw) - len(raw.lstrip())]
        if "\t" in leading:
            message = "tab indentation is not supported in YAML payloads"
            raise PlanError(message)
        content = _strip_comment(raw[len(leading) :])
        if content:
            lines.append((len(leading), content))
    return lines


def _parse_node(
    lines: list[tuple[int, str]], pos: int, indent: int
) -> tuple[PayloadValue, int]:
    content = lines[pos][1]
    if content == "-" or content.startswith("- "):
        return _parse_sequence(lines, pos, indent)
    return _parse_mapping(lines, pos, indent)


def _parse_mapping(
    lines: list[tuple[int, str]], pos: int, indent: int
) -> tuple[dict[str, PayloadValue], int]:
    result: dict[str, PayloadValue] = {}
    while pos < len(lines):
        block_indent, content = lines[pos]
        if block_indent < indent:
            break
        if block_indent > indent:
            message = f"unexpected indentation: {content!r}"
            raise PlanError(message)
        if content == "-" or content.startswith("- "):
            break
        pair = _split_pair(content)
        if pair is None:
            message = f"expected 'key: value' mapping entry: {content!r}"
            raise PlanError(message)
        key, rest = pair
        if key in result:
            message = f"duplicate mapping key: {key!r}"
            raise PlanError(message)
        pos += 1
        if rest:
            result[key] = _parse_scalar(rest)
        elif pos < len(lines) and lines[pos][0] > indent:
            result[key], pos = _parse_node(lines, pos, lines[pos][0])
        elif (
            pos < len(lines)
            and lines[pos][0] == indent
            and (lines[pos][1] == "-" or lines[pos][1].startswith("- "))
        ):
            result[key], pos = _parse_sequence(lines, pos, indent)
        else:
            result[key] = None
    return result, pos


def _parse_sequence(
    lines: list[tuple[int, str]], pos: int, indent: int
) -> tuple[list[PayloadValue], int]:
    items: list[PayloadValue] = []
    while pos < len(lines):
        block_indent, content = lines[pos]
        if block_indent != indent or not (content == "-" or content.startswith("- ")):
            if block_indent > indent:
                message = f"unexpected indentation: {content!r}"
                raise PlanError(message)
            break
        if content == "-":
            pos += 1
            if pos < len(lines) and lines[pos][0] > indent:
                value, pos = _parse_node(lines, pos, lines[pos][0])
            else:
                message = "sequence item requires a nested block"
                raise PlanError(message)
            items.append(value)
            continue
        inline = content[2:].strip()
        if _split_pair(inline) is not None:
            lines[pos] = (indent + 2, inline)
            value, pos = _parse_mapping(lines, pos, indent + 2)
        else:
            value = _parse_scalar(inline)
            pos += 1
        items.append(value)
    return items, pos


def _parse_document(text: str) -> dict[str, PayloadValue]:
    lines = _payload_lines(text)
    if not lines:
        return {}
    if lines[0][0] != 0:
        message = "YAML document must start at column zero"
        raise PlanError(message)
    value, pos = _parse_node(lines, 0, 0)
    if pos != len(lines):
        message = f"unsupported YAML structure at: {lines[pos][1]!r}"
        raise PlanError(message)
    if not isinstance(value, dict):
        message = "YAML document must be a mapping"
        raise PlanError(message)
    return value


def _dump_mapping(data: dict[str, str]) -> str:
    return "\n".join(f"{key}: {json.dumps(value)}" for key, value in data.items())


@dataclass
class Runnable:
    """A single executable work item with local dependency keys."""

    key: str
    title: str
    type: str
    priority: str
    description: str
    acceptance_criteria: list[str]
    parent_convoy: str
    dependencies: list[str] = field(default_factory=list)
    labels: list[str] = field(default_factory=list)
    files: list[str] = field(default_factory=list)
    verification: list[str] = field(default_factory=list)
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass
class Convoy:
    """A named group of work items and nested convoys."""

    key: str
    title: str
    description: str
    parent_convoy: str = ""
    dependencies: list[str] = field(default_factory=list)
    labels: list[str] = field(default_factory=list)
    metadata: dict[str, str] = field(default_factory=dict)
    target: str = ""
    convoy_keys: list[str] = field(default_factory=list)
    bead_keys: list[str] = field(default_factory=list)


@dataclass
class Plan:
    """The validated work graph for one target rig."""

    target_rig: str
    labels: list[str]
    convoys: list[Convoy]
    runnables: list[Runnable]

    @property
    def items(self) -> list[Convoy | Runnable]:
        """The convoys followed by their runnable work items."""
        return [*self.convoys, *self.runnables]


@dataclass
class Runner:
    """Run declared Gas City commands or preview their shell-quoted arguments."""

    city: str | None
    rig: str
    dry_run: bool
    seeded_convoy_members: dict[str, str] = field(default_factory=dict, init=False)

    def bd_base(self) -> list[str]:
        """Return the Gas City Beads prefix for this city and rig."""
        cmd = ["gc", "bd"]
        if self.city:
            cmd.extend(["--city", self.city])
        cmd.extend(["--rig", self.rig])
        return cmd

    def convoy_base(self) -> list[str]:
        """Return the Gas City convoy prefix for this city and rig."""
        cmd = ["gc", "convoy"]
        if self.city:
            cmd.extend(["--city", self.city])
        cmd.extend(["--rig", self.rig])
        return cmd

    def run_bd(self, args: list[str]) -> str:
        """Run a Beads subcommand in this rig.

        Returns:
            Command output or an empty string during a preview.

        """
        return self.run([*self.bd_base(), *args])

    def run_convoy(self, args: list[str]) -> str:
        """Run a convoy subcommand in this rig.

        Returns:
            Command output or an empty string during a preview.

        """
        return self.run([*self.convoy_base(), *args])

    def run(self, cmd: list[str]) -> str:
        """Validate the executable before running or previewing a command.

        Returns:
            Standard output or an empty string during a preview.

        Raises:
            PlanError: The executable is undeclared or the command fails.

        """
        if not cmd or cmd[0] not in EXTERNAL_EXECUTABLES:
            declared = ", ".join(sorted(EXTERNAL_EXECUTABLES))
            message = (
                f"external executable is not declared: {cmd[0] if cmd else ''!r} "
                f"(declared: {declared})"
            )
            raise PlanError(message)
        if self.dry_run:
            sys.stdout.write(f"{shell_join(cmd)}\n")
            return ""
        return asyncio.run(self._execute(cmd))

    @staticmethod
    async def _execute(cmd: list[str]) -> str:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        if proc.returncode != 0:
            message = (
                f"command failed ({proc.returncode}): {shell_join(cmd)}\n"
                f"{stderr.decode().strip()}"
            )
            raise PlanError(message)
        return stdout.decode()


def shell_join(args: list[str]) -> str:
    """Quote each argument for a reproducible shell preview.

    Returns:
        A command line safe to display with argument boundaries intact.

    """
    return shlex.join(args)


def extract_payload(markdown: str) -> dict[str, PayloadValue]:
    """Read the fenced YAML payload from a task document.

    Returns:
        The top-level mapping of the creation request.

    Raises:
        PlanError: The payload is missing or is not a supported YAML mapping.

    """
    match = PAYLOAD_RE.search(markdown)
    if not match:
        message = "missing ## Bead Creation Payload fenced yaml block"
        raise PlanError(message)
    payload = _parse_document(match.group("body"))
    if not isinstance(payload, dict):
        message = "bead creation payload must be a YAML mapping"
        raise PlanError(message)
    return payload


def string_list(value: PayloadValue, field_name: str) -> list[str]:
    """Normalize an optional sequence of nonempty strings.

    Returns:
        Trimmed strings in input order or an empty list for missing data.

    Raises:
        PlanError: The input is not a list of nonempty strings.

    """
    if value is None:
        return []
    if not isinstance(value, list):
        message = f"{field_name} must be a list"
        raise PlanError(message)
    out: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item.strip():
            message = f"{field_name} must contain only non-empty strings"
            raise PlanError(message)
        out.append(item.strip())
    return out


def metadata_map(value: PayloadValue, field_name: str) -> dict[str, str]:
    """Normalize metadata keys and give current work options precedence.

    Returns:
        Canonical keys and their textual values.

    Raises:
        PlanError: The input is not a mapping with nonempty string keys.

    """
    if value is None:
        return {}
    if not isinstance(value, dict):
        message = f"{field_name} must be a mapping"
        raise PlanError(message)
    out: dict[str, str] = {}
    for key, val in value.items():
        if not isinstance(key, str) or not key.strip():
            message = f"{field_name} keys must be non-empty strings"
            raise PlanError(message)
        raw_key = key.strip()
        normalized_key = LEGACY_WORK_OPTION_METADATA.get(raw_key, raw_key)
        if raw_key in LEGACY_WORK_OPTION_METADATA and normalized_key in out:
            continue
        out[normalized_key] = str(val)
    return out


def required_string(
    raw: dict[str, PayloadValue], field_name: str, item_name: str
) -> str:
    """Read a mandatory nonempty text field.

    Returns:
        The field value without surrounding whitespace.

    Raises:
        PlanError: The field is absent, blank or not text.

    """
    value = raw.get(field_name)
    if not isinstance(value, str) or not value.strip():
        message = f"{item_name}: missing required string field {field_name}"
        raise PlanError(message)
    return value.strip()


def parse_runnable(
    raw: PayloadValue,
    index: int,
    *,
    parent_convoy: str,
    inherited_labels: list[str],
    inherited_metadata: dict[str, str],
) -> Runnable:
    """Read a runnable task with its inherited labels and metadata.

    Returns:
        A task ready for graph validation.

    Raises:
        PlanError: The task fields, type or priority are invalid.

    """
    name = f"beads[{index}]"
    if not isinstance(raw, dict):
        message = f"{name} must be a mapping"
        raise PlanError(message)
    key = required_string(raw, "key", name)
    item_type = str(raw.get("type", "")).strip()
    if item_type not in VALID_TYPES:
        message = f"{key}: unsupported type {item_type!r}"
        raise PlanError(message)
    priority = str(raw.get("priority", "2")).strip()
    if priority not in VALID_PRIORITIES:
        message = f"{key}: priority must be 0-4 or P0-P4"
        raise PlanError(message)
    metadata = {
        **inherited_metadata,
        **metadata_map(raw.get("metadata"), f"{key}.metadata"),
    }
    return Runnable(
        key=key,
        title=required_string(raw, "title", key),
        type=item_type,
        priority=priority,
        description=required_string(raw, "description", key),
        acceptance_criteria=string_list(
            raw.get("acceptance_criteria"), f"{key}.acceptance_criteria"
        ),
        parent_convoy=parent_convoy,
        dependencies=string_list(raw.get("dependencies"), f"{key}.dependencies"),
        labels=[*inherited_labels, *string_list(raw.get("labels"), f"{key}.labels")],
        files=string_list(raw.get("files"), f"{key}.files"),
        verification=string_list(raw.get("verification"), f"{key}.verification"),
        metadata=metadata,
    )


def parse_convoy(
    raw: PayloadValue,
    index: int,
    *,
    plan: Plan,
    parent: Convoy | None = None,
) -> None:
    """Add a convoy and its descendants to the plan in declaration order.

    Raises:
        PlanError: A group or member declaration is malformed.

    """
    name = f"convoys[{index}]"
    if not isinstance(raw, dict):
        message = f"{name} must be a mapping"
        raise PlanError(message)
    key = required_string(raw, "key", name)
    inherited_labels = parent.labels if parent else plan.labels
    labels = [*inherited_labels, *string_list(raw.get("labels"), f"{key}.labels")]
    metadata = {
        **(parent.metadata if parent else {}),
        **metadata_map(raw.get("metadata"), f"{key}.metadata"),
    }
    target = str(raw.get("target", parent.target if parent else "")).strip()
    convoy = Convoy(
        key=key,
        title=required_string(raw, "title", key),
        description=required_string(raw, "description", key),
        parent_convoy=parent.key if parent else "",
        dependencies=string_list(raw.get("dependencies"), f"{key}.dependencies"),
        labels=labels,
        metadata=metadata,
        target=target,
    )
    plan.convoys.append(convoy)

    children = raw.get("convoys") or []
    if not isinstance(children, list):
        message = f"{key}.convoys must be a list"
        raise PlanError(message)
    for child_index, child in enumerate(children):
        if not isinstance(child, dict):
            message = f"{key}.convoys[{child_index}] must be a mapping"
            raise PlanError(message)
        child_key = required_string(child, "key", f"{key}.convoys[{child_index}]")
        parse_convoy(child, child_index, plan=plan, parent=convoy)
        convoy.convoy_keys.append(child_key)

    raw_beads = raw.get("beads") or []
    if not isinstance(raw_beads, list):
        message = f"{key}.beads must be a list"
        raise PlanError(message)
    for bead_index, bead in enumerate(raw_beads):
        runnable = parse_runnable(
            bead,
            bead_index,
            parent_convoy=key,
            inherited_labels=labels,
            inherited_metadata=metadata,
        )
        plan.runnables.append(runnable)
        convoy.bead_keys.append(runnable.key)


def parse_plan(payload: dict[str, PayloadValue]) -> Plan:
    """Build and validate the work graph for a task document.

    Returns:
        The complete plan with resolved inheritance.

    Raises:
        PlanError: The payload is incomplete or its work graph is invalid.

    """
    target_rig = str(payload.get("target_rig", "")).strip()
    if not target_rig:
        message = "target_rig is required"
        raise PlanError(message)
    if "epics" in payload:
        message = "epics[] is not supported; use nested convoys[]"
        raise PlanError(message)
    raw_convoys = payload.get("convoys") or []
    raw_beads = payload.get("beads") or []
    if not isinstance(raw_convoys, list):
        message = "convoys must be a list"
        raise PlanError(message)
    if not isinstance(raw_beads, list):
        message = "beads must be a list"
        raise PlanError(message)
    plan = Plan(
        target_rig=target_rig,
        labels=string_list(payload.get("labels"), "labels"),
        convoys=[],
        runnables=[],
    )
    for index, raw in enumerate(raw_convoys):
        parse_convoy(raw, index, plan=plan)
    for index, raw in enumerate(raw_beads):
        plan.runnables.append(
            parse_runnable(
                raw,
                index,
                parent_convoy="",
                inherited_labels=plan.labels,
                inherited_metadata={},
            )
        )
    if not plan.runnables:
        message = (
            "beads must contain at least one runnable item, directly or inside convoys"
        )
        raise PlanError(message)
    validate_plan(plan)
    return plan


def validate_plan(plan: Plan) -> None:
    """Require unique keys, valid dependencies, nonempty convoys and no cycles.

    Raises:
        PlanError: A key, relationship or convoy violates the plan contract.

    """
    by_key: dict[str, Convoy | Runnable] = {}
    for item in plan.items:
        if item.key in by_key:
            message = f"duplicate key {item.key!r}"
            raise PlanError(message)
        by_key[item.key] = item
    for item in plan.items:
        for dep in item.dependencies:
            if dep not in by_key:
                message = f"{item.key}: unknown dependency {dep!r}"
                raise PlanError(message)
    for convoy in plan.convoys:
        if not convoy.convoy_keys and not convoy.bead_keys:
            message = (
                f"{convoy.key}: convoy must contain at least one bead or nested convoy"
            )
            raise PlanError(message)
    topo_order(plan.runnables, expanded_dependency_edges(plan))


def descendants(plan: Plan, convoy_key: str) -> set[str]:
    """Collect every item key nested under a convoy.

    Returns:
        All nested convoy keys and their task keys.

    """
    result: set[str] = set()
    for convoy in plan.convoys:
        if convoy.parent_convoy == convoy_key:
            result.add(convoy.key)
            result.update(descendants(plan, convoy.key))
    for runnable in plan.runnables:
        if runnable.parent_convoy == convoy_key:
            result.add(runnable.key)
    return result


def runnable_descendants(plan: Plan, key: str) -> list[str]:
    """Resolve a key to its runnable tasks in plan order.

    Returns:
        The task itself or the tasks grouped under the given convoy.

    """
    item = item_map(plan)[key]
    if isinstance(item, Runnable):
        return [key]
    nested = descendants(plan, key)
    return [runnable.key for runnable in plan.runnables if runnable.key in nested]


def root_runnables(plan: Plan, key: str) -> list[str]:
    """Find tasks with no prerequisite inside the selected group.

    Returns:
        Entry points for dependencies on another group.

    """
    runnable_keys = set(runnable_descendants(plan, key))
    edges = explicit_runnable_edges(plan)
    blocked = {
        child for child, dep in edges if child in runnable_keys and dep in runnable_keys
    }
    return [
        runnable.key
        for runnable in plan.runnables
        if runnable.key in runnable_keys and runnable.key not in blocked
    ]


def terminal_runnables(plan: Plan, key: str) -> list[str]:
    """Find tasks with no dependent inside the selected group.

    Returns:
        Tasks whose completion unblocks dependents of the group.

    """
    runnable_keys = set(runnable_descendants(plan, key))
    edges = explicit_runnable_edges(plan)
    predecessors = {
        dep for child, dep in edges if child in runnable_keys and dep in runnable_keys
    }
    return [
        runnable.key
        for runnable in plan.runnables
        if runnable.key in runnable_keys and runnable.key not in predecessors
    ]


def item_map(plan: Plan) -> dict[str, Convoy | Runnable]:
    """Index every convoy and runnable by its local key.

    Returns:
        The mapping from a local key to its work item.

    """
    return {item.key: item for item in plan.items}


def explicit_runnable_edges(plan: Plan) -> set[tuple[str, str]]:
    """Collect direct dependencies between runnable tasks.

    Returns:
        Pairs of dependent and prerequisite task keys.

    """
    by_key = item_map(plan)
    edges: set[tuple[str, str]] = set()
    for runnable in plan.runnables:
        for dep in runnable.dependencies:
            dep_item = by_key[dep]
            if isinstance(dep_item, Runnable):
                edges.add((runnable.key, dep))
    return edges


def expanded_dependency_edges(plan: Plan) -> set[tuple[str, str]]:
    """Expand convoy dependencies from group roots to terminal tasks.

    Returns:
        The deduplicated set of directed task dependencies.

    """
    by_key = item_map(plan)
    edges = explicit_runnable_edges(plan)

    def add_expanded(dependent_key: str, dependency_key: str) -> None:
        dependent = by_key[dependent_key]
        dependency = by_key[dependency_key]
        dependent_roots = (
            [dependent.key]
            if isinstance(dependent, Runnable)
            else root_runnables(plan, dependent.key)
        )
        dependency_terms = (
            [dependency.key]
            if isinstance(dependency, Runnable)
            else terminal_runnables(plan, dependency.key)
        )
        for child in dependent_roots:
            for dep in dependency_terms:
                if child != dep:
                    edges.add((child, dep))

    for item in plan.items:
        for dep in item.dependencies:
            add_expanded(item.key, dep)
    return edges


def topo_order(
    items: list[Runnable], edges: set[tuple[str, str]] | None = None
) -> list[Runnable]:
    """Order tasks after their dependencies and reject cycles.

    Returns:
        A stable, prerequisite-first ordering of the runnable tasks.

    """
    by_key = {item.key: item for item in items}
    ordered: list[Runnable] = []
    temporary: set[str] = set()
    permanent: set[str] = set()
    edges = edges or explicit_edges_for_items(items)

    def visit(key: str) -> None:
        if key in permanent:
            return
        if key in temporary:
            message = f"dependency cycle involving {key!r}"
            raise PlanError(message)
        temporary.add(key)
        for child, dep in sorted(edges):
            if child == key and dep in by_key:
                visit(dep)
        temporary.remove(key)
        permanent.add(key)
        ordered.append(by_key[key])

    for item in items:
        visit(item.key)
    return ordered


def explicit_edges_for_items(items: list[Runnable]) -> set[tuple[str, str]]:
    """Collect explicit dependencies within the supplied task list.

    Returns:
        Pairs whose endpoints both belong to the supplied tasks.

    """
    keys = {item.key for item in items}
    return {
        (item.key, dep) for item in items for dep in item.dependencies if dep in keys
    }


def front_matter_status(markdown: str) -> str:
    """Read the current creation status from the task document.

    Returns:
        The trimmed status or an empty string when absent.

    """
    match = FRONT_MATTER_RE.match(markdown)
    if not match:
        return ""
    data = _parse_document(match.group("body"))
    return str(data.get("status", "") or "").strip()


def update_front_matter(markdown: str, updates: dict[str, str]) -> str:
    """Merge status fields into existing YAML front matter.

    Returns:
        The updated document or the original if it has no front matter.

    """
    match = FRONT_MATTER_RE.match(markdown)
    if not match:
        return markdown
    data = {
        key: str(value) for key, value in _parse_document(match.group("body")).items()
    }
    data.update(updates)
    rendered = _dump_mapping(data)
    return f"---\n{rendered}\n---\n" + markdown[match.end() :]


def parse_created_mappings(markdown: str) -> dict[str, str]:
    """Read current and legacy tables of previously created Beads.

    Returns:
        Existing identifiers keyed by their original plan keys.

    """
    match = CREATED_RE.search(markdown)
    if not match:
        return {}
    mappings: dict[str, str] = {}
    for line in match.group(0).splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < _LEGACY_COLUMNS or cells[0] in {"Key", "---"}:
            continue
        if len(cells) >= _CREATED_COLUMNS and cells[0] and cells[2]:
            mappings[cells[0]] = cells[2]
        elif cells[0] and cells[1]:
            mappings[cells[0]] = cells[1]
    return mappings


def render_created_section(plan: Plan, mappings: dict[str, str]) -> str:
    """Render the created identifiers in plan order.

    Returns:
        A Markdown section listing each mapped work item.

    """
    titles = {item.key: item.title for item in plan.items}
    kinds = {convoy.key: "convoy" for convoy in plan.convoys}
    kinds.update({runnable.key: "bead" for runnable in plan.runnables})
    ordered_keys = [item.key for item in plan.items if item.key in mappings]
    lines = [
        "## Created Beads",
        "",
        "| Key | Kind | Bead ID | Title |",
        "|---|---|---|---|",
    ]
    lines.extend(
        f"| {key} | {kinds[key]} | {mappings[key]} | {titles.get(key, '')} |"
        for key in ordered_keys
    )
    return "\n".join(lines) + "\n"


def update_created_section(
    markdown: str, plan: Plan, mappings: dict[str, str], status: str
) -> str:
    """Record the completed work and its UTC timestamp in the task document.

    Returns:
        The document with its new status and identifier table.

    """
    section = render_created_section(plan, mappings)
    if CREATED_RE.search(markdown):
        markdown = CREATED_RE.sub(section, markdown)
    else:
        markdown = markdown.rstrip() + "\n\n" + section
    now = datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    updates = {"status": status, "updated_at": now}
    if status == "created":
        updates["created_beads_at"] = now
    return update_front_matter(markdown, updates)


def build_description(item: Runnable) -> str:
    """Include suggested files and verification steps in the task description.

    Returns:
        The command description, preserving the original task text.

    """
    parts = [item.description]
    if item.files:
        parts.append(
            "Suggested files/modules:\n" + "\n".join(f"- {path}" for path in item.files)
        )
    if item.verification:
        parts.append(
            "Verification:\n" + "\n".join(f"- {check}" for check in item.verification)
        )
    return "\n\n".join(parts)


def parse_create_output(output: str) -> str:
    """Extract the identifier from a Gas City creation response.

    Returns:
        The Bead or convoy identifier.

    Raises:
        PlanError: The response lacks a valid JSON object or identifier.

    """
    start = output.find("{")
    if start < 0:
        message = f"create output did not contain JSON: {output!r}"
        raise PlanError(message)
    try:
        data, _ = json.JSONDecoder().raw_decode(output[start:])
    except json.JSONDecodeError as exc:
        message = f"create output did not contain valid JSON: {output!r}"
        raise PlanError(message) from exc
    if not isinstance(data, dict):
        message = f"create JSON was not an object: {output!r}"
        raise PlanError(message)
    bead_id = str(
        data.get("id") or data.get("bead_id") or data.get("convoy_id") or ""
    ).strip()
    if not bead_id:
        message = f"create JSON missing id: {output!r}"
        raise PlanError(message)
    return bead_id


def create_runnable(runner: Runner, item: Runnable, mappings: dict[str, str]) -> str:
    """Verify an existing Bead or create the declared task.

    Returns:
        An existing, newly created or preview identifier.

    """
    if item.key in mappings:
        runner.run_bd(["show", mappings[item.key], "--json"])
        return mappings[item.key]
    metadata = {"gc.plan.key": item.key, "gc.plan.kind": "bead"}
    if item.parent_convoy:
        metadata["gc.plan.parent_convoy"] = item.parent_convoy
    metadata.update(item.metadata)
    args = [
        "create",
        "--json",
        item.title,
        "-t",
        item.type,
        "-p",
        item.priority,
        "--description",
        build_description(item),
        "--acceptance",
        "\n".join(f"- {criterion}" for criterion in item.acceptance_criteria),
        "--metadata",
        json.dumps(metadata, sort_keys=True),
    ]
    if item.labels:
        args.extend(["--labels", ",".join(dict.fromkeys(item.labels))])
    output = runner.run_bd(args)
    if runner.dry_run:
        return f"<{item.key}>"
    bead_id = parse_create_output(output)
    mappings[item.key] = bead_id
    return bead_id


def create_convoy(runner: Runner, convoy: Convoy, mappings: dict[str, str]) -> str:
    """Verify or create a convoy and record its first member.

    Returns:
        An existing, newly created or preview convoy identifier.

    Raises:
        PlanError: The convoy has no member to seed it.

    """
    member_keys = [*convoy.convoy_keys, *convoy.bead_keys]
    if convoy.key in mappings:
        runner.run_bd(["show", mappings[convoy.key], "--json"])
        if member_keys:
            runner.seeded_convoy_members[convoy.key] = member_keys[0]
        update_convoy_metadata(runner, convoy, mappings[convoy.key])
        return mappings[convoy.key]
    if not member_keys:
        message = (
            f"{convoy.key}: convoy must contain at least one bead or nested convoy"
        )
        raise PlanError(message)
    args = ["create", "--json"]
    if convoy.target:
        args.extend(["--target", convoy.target])
    args.append(convoy.title)
    seed_key = member_keys[0]
    args.append(mappings[seed_key])
    output = runner.run_convoy(args)
    convoy_id = f"<{convoy.key}>" if runner.dry_run else parse_create_output(output)
    mappings[convoy.key] = convoy_id
    runner.seeded_convoy_members[convoy.key] = seed_key
    update_convoy_metadata(runner, convoy, convoy_id)
    return convoy_id


def update_convoy_metadata(runner: Runner, convoy: Convoy, convoy_id: str) -> None:
    """Attach the local plan identity and inherited metadata to a convoy."""
    metadata = {
        "gc.plan.key": convoy.key,
        "gc.plan.kind": "convoy",
        **convoy.metadata,
    }
    if convoy.parent_convoy:
        metadata["gc.plan.parent_convoy"] = convoy.parent_convoy
    runner.run_bd([
        "update",
        convoy_id,
        "--metadata",
        json.dumps(metadata, sort_keys=True),
    ])


def link_memberships(runner: Runner, plan: Plan, mappings: dict[str, str]) -> None:
    """Link each missing member to its owning convoy exactly once."""
    for convoy in plan.convoys:
        convoy_id = mappings[convoy.key]
        seeded_key = runner.seeded_convoy_members.get(convoy.key)
        existing_member_ids = existing_convoy_members(runner, convoy_id)
        for key in [*convoy.convoy_keys, *convoy.bead_keys]:
            if key == seeded_key:
                continue
            member_id = mappings[key]
            if member_id in existing_member_ids:
                continue
            runner.run_convoy(["add", convoy_id, member_id])
            existing_member_ids.add(member_id)


def existing_convoy_members(runner: Runner, convoy_id: str) -> set[str]:
    """Collect existing membership identifiers from tracking dependencies.

    Returns:
        Identifiers currently tracked by the convoy.

    """
    if runner.dry_run:
        return set()
    output = runner.run_bd(["dep", "list", convoy_id, "--type", "tracks", "--json"])
    try:
        deps = json.loads(output)
    except json.JSONDecodeError:
        return set()
    if not isinstance(deps, list):
        return set()
    member_ids: set[str] = set()
    for dep in deps:
        if not isinstance(dep, dict):
            continue
        dep_type = str(dep.get("type") or dep.get("dependency_type") or "").strip()
        if dep_type and dep_type != "tracks":
            continue
        dep_id = str(dep.get("depends_on_id") or "").strip()
        if not dep_id:
            dep_id = str(
                dep.get("target_id")
                or dep.get("to_id")
                or dep.get("issue_id")
                or dep.get("id")
                or ""
            ).strip()
        if dep_id:
            member_ids.add(dep_id)
    return member_ids


def dependency_exists(runner: Runner, issue_id: str, depends_on_id: str) -> bool:
    """Check whether the prerequisite already blocks the issue.

    Returns:
        Whether a matching blocking relationship was found.

    """
    output = runner.run_bd(["dep", "list", issue_id, "--json"])
    if runner.dry_run:
        return False
    try:
        deps = json.loads(output)
    except json.JSONDecodeError:
        return False
    if not isinstance(deps, list):
        return False
    for dep in deps:
        if not isinstance(dep, dict):
            continue
        dep_id = str(dep.get("depends_on_id") or dep.get("id") or "").strip()
        dep_type = str(
            dep.get("type") or dep.get("dependency_type") or "blocks"
        ).strip()
        if dep_id == depends_on_id and dep_type == "blocks":
            return True
    return False


def add_dependencies(runner: Runner, plan: Plan, mappings: dict[str, str]) -> None:
    """Add missing blocking relationships after expanding convoy edges."""
    for child_key, dep_key in sorted(expanded_dependency_edges(plan)):
        issue_id = mappings[child_key]
        depends_on_id = mappings[dep_key]
        if dependency_exists(runner, issue_id, depends_on_id):
            continue
        runner.run_bd(["dep", "add", issue_id, depends_on_id])


def create_from_tasks(
    path: Path, *, city: str | None, dry_run: bool, force: bool
) -> int:
    """Execute the plan and preserve created identifiers on partial failure.

    Returns:
        Zero after a completed creation or preview.

    Raises:
        PlanError: The plan is invalid, already complete or fails during creation.

    """
    markdown = path.read_text(encoding="utf-8")
    if front_matter_status(markdown) == "created" and not force:
        message = "tasks.md already has status: created; pass --force to rerun"
        raise PlanError(message)
    plan = parse_plan(extract_payload(markdown))
    ordered_runnables = topo_order(plan.runnables, expanded_dependency_edges(plan))
    mappings = parse_created_mappings(markdown)
    runner = Runner(city, plan.target_rig, dry_run)

    if dry_run:
        sys.stdout.write(f"# target rig: {plan.target_rig}\n")
    try:
        for item in ordered_runnables:
            mappings.setdefault(item.key, create_runnable(runner, item, mappings))
        for convoy in reversed(plan.convoys):
            mappings.setdefault(convoy.key, create_convoy(runner, convoy, mappings))
        link_memberships(runner, plan, mappings)
        add_dependencies(runner, plan, mappings)
    except PlanError:
        if not dry_run and mappings:
            path.write_text(
                update_created_section(markdown, plan, mappings, "partial"),
                encoding="utf-8",
            )
        raise

    if not dry_run:
        path.write_text(
            update_created_section(markdown, plan, mappings, "created"),
            encoding="utf-8",
        )
    return 0


def _parse_options(arguments: list[str]) -> tuple[dict[str, str], list[str]]:
    # getopt accepts an option as a value. A missing city must never
    # consume --dry-run and turn a preview into a write.
    for index, argument in enumerate(arguments[:-1]):
        if argument == "--":
            break
        if argument.startswith("--") and "--city".startswith(argument):
            value = arguments[index + 1]
            if value.startswith("-") and value != "-" and not value[1:].isdigit():
                message = "argument --city: expected one argument"
                raise getopt.GetoptError(message, "city")
    options, paths = getopt.gnu_getopt(
        arguments, "h", ["help", "city=", "dry-run", "force"]
    )
    return dict(options), paths


def main(argv: list[str] | None = None) -> int:
    """Parse the CLI options and run or preview the requested task plan.

    Returns:
        Zero on success, one for a plan error or two for invalid usage.

    """
    program = Path(sys.argv[0]).name
    usage = (
        f"usage: {program} [-h] [--city CITY] [--dry-run] [--force]\n"
        f"{' ' * (len(program) + len('usage:  '))}tasks_md\n"
    )
    arguments = sys.argv[1:] if argv is None else argv
    try:
        flags, paths = _parse_options(arguments)
    except getopt.GetoptError as exc:
        detail = str(exc)
        if exc.opt == "city":
            detail = "argument --city: expected one argument"
        elif detail.endswith(" not recognized"):
            option = exc.opt if len(exc.opt) == 1 else f"-{exc.opt}"
            detail = f"unrecognized arguments: -{option}"
        sys.stderr.write(f"{usage}{program}: error: {detail}\n")
        return 2
    if "-h" in flags or "--help" in flags:
        sys.stdout.write(
            f"{usage}\n"
            "Create Gas City beads and convoys from a gc mayor tasks.md file\n\n"
            "positional arguments:\n"
            "  tasks_md     Path to tasks.md\n\n"
            "options:\n"
            "  -h, --help   show this help message and exit\n"
            "  --city CITY  Optional city path/name passed through to gc\n"
            "  --dry-run    Validate and print gc commands without creating beads\n"
            "  --force      Allow rerun when tasks.md status is created\n"
        )
        return 0
    if len(paths) != 1:
        error = (
            f"unrecognized arguments: {' '.join(paths[1:])}"
            if paths
            else "the following arguments are required: tasks_md"
        )
        sys.stderr.write(f"{usage}{program}: error: {error}\n")
        return 2
    try:
        return create_from_tasks(
            Path(paths[0]),
            city=flags.get("--city"),
            dry_run="--dry-run" in flags,
            force="--force" in flags,
        )
    except PlanError as exc:
        sys.stderr.write(f"create_beads_from_tasks: {exc}\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
