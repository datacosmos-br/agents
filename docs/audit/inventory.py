#!/usr/bin/env python3
"""Inventory repository and selected local artifacts for governance alignment.

Copyright (c) 2026 Datacosmos. SPDX-License-Identifier: MIT
"""

import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def get_git_info(path: Path, base: Path) -> dict[str, Any]:
    """Get repository history without attributing external host files to it."""
    if not path.is_relative_to(base):
        return {"status": "outside-repository"}
    result = subprocess.run(
        ["git", "log", "-1", "--format=%H|%an|%ad|%s", "--", str(path.relative_to(base))],
        stdout=subprocess.PIPE,
        text=True,
        cwd=base,
        check=True,
    )
    if not result.stdout.strip():
        return {}
    parts = result.stdout.strip().split("|", 3)
    return {
        "commit": parts[0],
        "author": parts[1],
        "date": parts[2],
        "subject": parts[3] if len(parts) > 3 else "",
    }


def count_lines(path: Path) -> int:
    """Count lines, preserving read and decoding failures."""
    return len(path.read_text(encoding="utf-8").splitlines())


def scan_directory(
    root: Path, pattern: str, category: str, base: Path
) -> list[dict[str, Any]]:
    """Scan directory for files matching pattern."""
    items = []
    for path in sorted(root.rglob(pattern)):
        if path.is_file():
            items.append({
                "path": path.relative_to(base).as_posix(),
                "category": category,
                "size_bytes": path.stat().st_size,
                "lines": count_lines(path),
                "modified": path.stat().st_mtime,
                "git": get_git_info(path, base),
            })
    return items


def main() -> None:
    base = Path(__file__).resolve().parents[2]
    revision = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=base,
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    ).stdout.strip()
    inventory: dict[str, Any] = {
        "generated_at": datetime.now(UTC).isoformat(),
        "source_revision": revision,
        "base_path": ".",
        "categories": {},
        "summary": {},
    }

    rules = scan_directory(base / "rules", "*.md", "rule", base)
    inventory["categories"]["rules"] = rules

    skills = scan_directory(base / "skills", "SKILL.md", "skill", base)
    inventory["categories"]["skills"] = skills

    commands = scan_directory(base / "commands", "*.md", "command", base)
    inventory["categories"]["commands"] = commands

    adrs = scan_directory(base / "docs" / "adr", "ADR-*.md", "adr", base)
    adr_paths = {item["path"] for item in adrs}
    docs = [
        item
        for item in scan_directory(base / "docs", "*.md", "doc", base)
        if item["path"] not in adr_paths
    ]
    inventory["categories"]["docs"] = docs
    inventory["categories"]["adrs"] = adrs

    agents_dir = base / "agents"
    agents = []
    if agents_dir.exists():
        for item in sorted(agents_dir.iterdir()):
            if item.is_dir():
                agents.append({
                    "path": item.relative_to(base).as_posix(),
                    "name": item.name,
                    "type": "agent_directory",
                })
    inventory["categories"]["agents"] = agents

    evals = scan_directory(base / "evals", "*.md", "eval", base)
    inventory["categories"]["evals"] = evals

    claude_skills = []
    claude_skills_dir = Path.home() / ".claude" / "skills"
    if claude_skills_dir.exists():
        for skill_dir in sorted(claude_skills_dir.iterdir()):
            if skill_dir.is_dir():
                skill_file = skill_dir / "SKILL.md"
                if skill_file.exists():
                    stat = skill_file.stat()
                    claude_skills.append({
                        "path": skill_file.relative_to(Path.home()).as_posix(),
                        "scope": "home",
                        "category": "claude_skill",
                        "name": skill_dir.name,
                        "size_bytes": stat.st_size,
                        "lines": count_lines(skill_file),
                        "modified": stat.st_mtime,
                        "git": get_git_info(skill_file, base),
                    })
    inventory["categories"]["claude_skills"] = claude_skills

    agents_skills = []
    agents_skills_dir = base / ".agents" / "skills"
    if agents_skills_dir.exists():
        for skill_dir in sorted(agents_skills_dir.iterdir()):
            if skill_dir.is_dir():
                skill_file = skill_dir / "SKILL.md"
                if skill_file.exists():
                    stat = skill_file.stat()
                    agents_skills.append({
                        "path": skill_file.relative_to(base).as_posix(),
                        "category": "agents_skill",
                        "name": skill_dir.name,
                        "size_bytes": stat.st_size,
                        "lines": count_lines(skill_file),
                        "modified": stat.st_mtime,
                        "git": get_git_info(skill_file, base),
                    })
    inventory["categories"]["agents_skills"] = agents_skills

    result = subprocess.run(
        ["bd", "list", "--all", "--limit", "0", "--flat", "--json"],
        stdout=subprocess.PIPE,
        text=True,
        cwd=base,
        check=True,
    )
    beads = json.loads(result.stdout)
    if not isinstance(beads, list):
        raise ValueError("bd list JSON must be an array")
    inventory["categories"]["beads"] = beads

    inventory["summary"] = {
        name: len(items) for name, items in inventory["categories"].items()
    }

    output_path = base / ".reports" / "governance-audit" / "inventory.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(inventory, indent=2, default=str) + "\n", encoding="utf-8"
    )
    print(f"Inventory written to {output_path}")
    print(json.dumps(inventory["summary"], indent=2))


if __name__ == "__main__":
    main()
