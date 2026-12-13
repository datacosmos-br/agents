# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Canonical YAML frontmatter parsing and metadata validation.

Single source of truth for frontmatter-bearing Markdown parsing across
all agents_governance modules. Every module that reads YAML frontmatter
or validates parsed mapping nodes delegates here: no local copy or variant
is permitted.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal, cast, overload

import yaml
from yaml.nodes import MappingNode, Node, SequenceNode

__all__ = (
    "cast_mapping",
    "detect_duplicate_key",
    "parse_frontmatter",
    "require_exact_fields",
    "string_array",
)


def detect_duplicate_key(node: Node) -> str | None:
    """Return the first duplicate mapping key in a YAML node tree, else None."""
    if isinstance(node, MappingNode):
        seen: set[str] = set()
        for key_node, value_node in node.value:
            key = str(getattr(key_node, "value", "<non-scalar>"))
            if key in seen:
                return key
            seen.add(key)
            duplicate = detect_duplicate_key(value_node)
            if duplicate is not None:
                return duplicate
    elif isinstance(node, SequenceNode):
        for child in node.value:
            duplicate = detect_duplicate_key(child)
            if duplicate is not None:
                return duplicate
    return None


@overload
def parse_frontmatter(
    path: Path, *, text: str | None = None
) -> tuple[dict[str, object], str]: ...


@overload
def parse_frontmatter(
    path: Path, *, required: Literal[False], text: str | None = None
) -> tuple[dict[str, object] | None, str]: ...


@overload
def parse_frontmatter(
    path: Path, *, required: bool, text: str | None = None
) -> tuple[dict[str, object] | None, str]: ...


def parse_frontmatter(
    path: Path, *, required: bool = True, text: str | None = None
) -> tuple[dict[str, object] | None, str]:
    """Parse YAML frontmatter from a Markdown file.

    When *required* is True (the default), raise ``ValueError`` if the file
    lacks a frontmatter block.  When False, return ``(None, full_text)``.
    Duplicate keys, non-string keys, and non-mapping frontmatter all raise
    loudly.

    The YAML loader propagates ``yaml.YAMLError`` for malformed input.

    Returns:
        The metadata and body, with absent optional metadata reported as None.

    Raises:
        TypeError: Frontmatter does not decode to a mapping.
        ValueError: The delimiters or metadata violate the document contract.

    """
    if text is None:
        text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        if not required:
            return None, text
        msg = f"{path}: missing YAML frontmatter"
        raise ValueError(msg)
    marker = text.find("\n---\n", 4)
    if marker < 0:
        msg = f"{path}: unterminated YAML frontmatter"
        raise ValueError(msg)
    source = text[4:marker]
    # One parse, through LibYAML. The node carries the duplicate-key evidence
    # and the document is constructed from that same node; composing with the
    # pure-Python loader and then calling ``safe_load`` parsed every document
    # twice with the slowest available parser.
    loader = yaml.CSafeLoader(source)
    try:
        node = loader.get_single_node()
        if not isinstance(node, MappingNode):
            msg = f"{path}: frontmatter must be a mapping"
            raise TypeError(msg)
        duplicate = detect_duplicate_key(node)
        if duplicate is not None:
            msg = f"{path}: frontmatter key is duplicated: {duplicate}"
            raise ValueError(msg)
        loaded = loader.construct_document(node)
    finally:
        loader.dispose()
    if not isinstance(loaded, dict):
        msg = f"{path}: frontmatter must be a mapping"
        raise TypeError(msg)
    raw = cast(dict[object, object], loaded)
    if not all(isinstance(key, str) for key in raw):
        msg = f"{path}: frontmatter keys must be strings"
        raise TypeError(msg)
    return cast(dict[str, object], raw), text[marker + 5 :].removeprefix("\n")


def cast_mapping(value: object, context: str) -> dict[str, object]:
    """Validate that *value* is a dict with string keys, returning it typed.

    Returns:
        The input with string keys verified.

    Raises:
        TypeError: The value is not a mapping with string keys.

    """
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        msg = f"{context} must be an object with string keys"
        raise TypeError(msg)
    return cast(dict[str, object], value)


def string_array(
    value: object,
    context: str,
    *,
    require_unique: bool = True,
    require_sorted: bool = False,
) -> tuple[str, ...]:
    """Return one non-empty array of trimmed strings under explicit invariants.

    Raises:
        TypeError: The input is not an array of strings.
        ValueError: Entries fail the requested order or uniqueness checks.

    """
    if (
        not isinstance(value, list)
        or not value
        or not all(
            isinstance(item, str) and item and item == item.strip() for item in value
        )
    ):
        msg = f"{context} must be a non-empty array of trimmed strings"
        raise TypeError(msg)
    strings = tuple(cast(list[str], value))
    if require_unique and len(strings) != len(set(strings)):
        msg = f"{context} values must be unique"
        raise ValueError(msg)
    if require_sorted and strings != tuple(sorted(strings)):
        msg = f"{context} values must be sorted"
        raise ValueError(msg)
    return strings


def require_exact_fields(
    value: dict[str, object], fields: frozenset[str], context: str
) -> None:
    """Raise if *value* does not contain exactly the set *fields*.

    Raises:
        ValueError: The mapping has unknown or missing keys.

    """
    if frozenset(value) != fields:
        msg = (
            f"{context} fields must equal {', '.join(sorted(fields))}; "
            f"got {', '.join(sorted(value)) or 'none'}"
        )
        raise ValueError(msg)
