#!/usr/bin/env python3
"""Find duplicates across rules, skills, commands, and capsule.

Copyright (c) 2026 Datacosmos. SPDX-License-Identifier: MIT
"""

import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path

from inventory import source_digest


def extract_first_normative_sentence(content: str) -> str:
    """Extract the first body sentence, excluding YAML frontmatter."""
    lines = content.splitlines()
    if lines and lines[0].strip() == "---":
        end = next(
            (index for index, line in enumerate(lines[1:], 1) if line.strip() in {"---", "..."}),
            None,
        )
        if end is None:
            raise ValueError("Markdown frontmatter has no closing delimiter")
        lines = lines[end + 1:]
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("---"):
            continue
        if re.search(r"\b(must|should|shall|never|always|prohibited|required|forbidden)\b", line, re.I):
            return line[:200]
        if len(line) > 30 and not line.startswith("-") and not line.startswith("*"):
            return line[:200]
    return ""


def extract_title(content: str) -> str:
    """Extract title from markdown frontmatter or first heading."""
    match = re.search(r"^name:\s*(.+)$", content, re.MULTILINE)
    if match:
        return match.group(1).strip()
    match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
    if match:
        return match.group(1).strip()
    return ""


def normalize(text: str) -> str:
    """Normalize text for comparison."""
    return re.sub(r"\s+", " ", text.lower().strip())


def main() -> None:
    base = Path(__file__).resolve().parents[2]
    inventory_path = base / ".reports" / "governance-audit" / "inventory.json"
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    revision = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=base,
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    ).stdout.strip()
    if inventory["source_revision"] != revision:
        raise ValueError("Inventory source revision changed; regenerate the inventory")
    snapshot = source_digest(base)
    if inventory.get("source_digest") != snapshot:
        raise ValueError("Inventory source content changed; regenerate the inventory")

    all_items = []
    seen = set()
    for category, items in inventory["categories"].items():
        if category in ["rules", "skills", "commands", "docs", "adrs", "claude_skills", "agents_skills"]:
            for item in items:
                root = Path.home() if item.get("scope") == "home" else base
                relative = Path(item["path"])
                if relative.is_absolute() or ".." in relative.parts:
                    raise ValueError(f"Inventory path must be relative: {relative}")
                path = root / relative
                identity = path.resolve()
                if identity in seen:
                    continue
                content = path.read_text(encoding="utf-8")
                seen.add(identity)
                all_items.append({
                    "category": category,
                    "path": item["path"],
                    "title": extract_title(content),
                    "first_sentence": extract_first_normative_sentence(content),
                    "size": path.stat().st_size,
                    "lines": len(content.splitlines()),
                })

    if snapshot != source_digest(base):
        raise ValueError("Inventory inputs changed during analysis; regenerate the inventory")

    print(f"Total items to analyze: {len(all_items)}")

    by_title = defaultdict(list)
    for item in all_items:
        key = normalize(item["title"])
        if key:
            by_title[key].append(item)

    by_sentence = defaultdict(list)
    for item in all_items:
        key = normalize(item["first_sentence"])
        if key and len(key) > 20:
            by_sentence[key].append(item)

    print("\n=== DUPLICATE TITLES ===")
    for title, items in by_title.items():
        if len(items) > 1:
            print(f"\nTitle: {title}")
            for item in items:
                print(f"  [{item['category']}] {item['path']} ({item['lines']} lines)")

    print("\n=== DUPLICATE FIRST SENTENCES (potential content overlap) ===")
    for sentence, items in by_sentence.items():
        if len(items) > 1:
            print(f"\nSentence: {sentence[:100]}...")
            for item in items:
                print(f"  [{item['category']}] {item['path']} ({item['lines']} lines)")

    print("\n=== CAPSULE CONTENT (from AGENTS.md) ===")
    agents_md = base / "AGENTS.md"
    if agents_md.exists():
        content = agents_md.read_text(encoding="utf-8")
        if "AIHUB-GOVERNANCE-CAPSULE" in content:
            start = content.find("AIHUB-GOVERNANCE-CAPSULE")
            end = content.find("<!-- AI-HUB GOVERNANCE END -->")
            if end > start:
                print(content[start:end][:2000])
                print("...")


if __name__ == "__main__":
    main()
