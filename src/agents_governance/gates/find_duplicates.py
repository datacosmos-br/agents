#!/usr/bin/env python3
"""Find duplicates across rules, skills, commands, and capsule.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

import json
import re
import sys
from collections import defaultdict
from collections.abc import Mapping
from pathlib import Path
from typing import NamedTuple

if __package__:
    from agents_governance.gates.inventory import source_digest, source_revision
else:
    from inventory import source_digest, source_revision

_CATEGORIES = {
    "rules",
    "skills",
    "commands",
    "docs",
    "adrs",
    "claude_skills",
    "agents_skills",
}
_MIN_PROSE_LENGTH = 30
_MIN_OVERLAP_LENGTH = 20
_NORMATIVE = re.compile(
    r"\b(must|should|shall|never|always|prohibited|required|forbidden)\b",
    re.IGNORECASE,
)


def extract_first_normative_sentence(content: str) -> str:
    """Return the first body sentence, excluding YAML frontmatter.

    Raises:
        ValueError: The opening delimiter has no matching closing delimiter.

    """
    lines = content.splitlines()
    if lines and lines[0].strip() == "---":
        end = next(
            (
                index
                for index, line in enumerate(lines[1:], 1)
                if line.strip() in {"---", "..."}
            ),
            None,
        )
        if end is None:
            msg = "Markdown frontmatter has no closing delimiter"
            raise ValueError(msg)
        lines = lines[end + 1 :]
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith(("#", "---")):
            continue
        if _NORMATIVE.search(line) or (
            len(line) > _MIN_PROSE_LENGTH and not line.startswith(("-", "*"))
        ):
            return line[:200]
    return ""


def extract_title(content: str) -> str:
    """Return the title from Markdown frontmatter or the first heading."""
    match = re.search(r"^name:\s*(.+)$", content, re.MULTILINE)
    if match:
        return match.group(1).strip()
    match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
    return match.group(1).strip() if match else ""


def normalize(text: str) -> str:
    """Return a lowercase comparison key with single spaces."""
    return re.sub(r"\s+", " ", text.lower().strip())


class _Item(NamedTuple):
    category: str
    path: str
    lines: int


def _report_groups(label: str, groups: Mapping[str, list[_Item]]) -> None:
    for key, items in groups.items():
        if len(items) <= 1:
            continue
        heading = f"{key[:100]}..." if label == "Sentence" else key
        sys.stdout.write(f"\n{label}: {heading}\n")
        for item in items:
            sys.stdout.write(f"  [{item.category}] {item.path} ({item.lines} lines)\n")


def _report_capsule(base: Path) -> None:
    sys.stdout.write("\n=== CAPSULE CONTENT (from AGENTS.md) ===\n")
    agents_md = base / "AGENTS.md"
    if agents_md.exists():
        content = agents_md.read_text(encoding="utf-8")
        start = content.find("AIHUB-GOVERNANCE-CAPSULE")
        end = content.find("<!-- AI-HUB GOVERNANCE END -->")
        if 0 <= start < end:
            sys.stdout.write(f"{content[start:end][:2000]}\n...\n")


def _analyze(
    base: Path, categories: Mapping[str, list[dict[str, str]]], snapshot: str
) -> None:
    seen: set[Path] = set()
    by_title: defaultdict[str, list[_Item]] = defaultdict(list)
    by_sentence: defaultdict[str, list[_Item]] = defaultdict(list)
    for category, items in categories.items():
        if category not in _CATEGORIES:
            continue
        for item in items:
            root = Path.home() if item.get("scope") == "home" else base
            relative = Path(item["path"])
            if relative.is_absolute() or ".." in relative.parts:
                msg = f"Inventory path must be relative: {relative}"
                raise ValueError(msg)
            path = root / relative
            identity = path.resolve()
            if identity in seen:
                continue
            content = path.read_text(encoding="utf-8")
            seen.add(identity)
            entry = _Item(category, item["path"], len(content.splitlines()))
            title = normalize(extract_title(content))
            if title:
                by_title[title].append(entry)
            sentence = normalize(extract_first_normative_sentence(content))
            if len(sentence) > _MIN_OVERLAP_LENGTH:
                by_sentence[sentence].append(entry)

    if snapshot != source_digest(base):
        msg = "Inventory inputs changed during analysis; regenerate the inventory"
        raise ValueError(msg)
    sys.stdout.write(f"Total items to analyze: {len(seen)}\n")
    sys.stdout.write("\n=== DUPLICATE TITLES ===\n")
    _report_groups("Title", by_title)
    sys.stdout.write(
        "\n=== DUPLICATE FIRST SENTENCES (potential content overlap) ===\n"
    )
    _report_groups("Sentence", by_sentence)
    _report_capsule(base)


def main() -> None:
    """Analyze duplicates for the inventoried revision and current source bytes.

    Raises:
        ValueError: The checkout or its content changed since inventory creation.

    """
    base = Path(__file__).resolve().parents[3]
    inventory_path = base / ".reports" / "governance-audit" / "inventory.json"
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    if inventory["source_revision"] != source_revision(base):
        msg = "Inventory source revision changed; regenerate the inventory"
        raise ValueError(msg)
    snapshot = source_digest(base)
    if inventory.get("source_digest") != snapshot:
        msg = "Inventory source content changed; regenerate the inventory"
        raise ValueError(msg)
    _analyze(base, inventory["categories"], snapshot)


if __name__ == "__main__":
    main()
