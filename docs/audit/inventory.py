#!/usr/bin/env python3
"""Inventory repository and selected local artifacts for governance alignment.

Copyright (c) 2026 Datacosmos. SPDX-License-Identifier: MIT
"""

import json
import subprocess
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from typing import Any

CATALOG_SCANS = (
    ("rules", "rules", "*.md", "rule"),
    ("skills", "skills", "SKILL.md", "skill"),
    ("commands", "commands", "*.md", "command"),
    ("docs", "docs", "*.md", "doc"),
    ("adrs", "docs/adr", "ADR-*.md", "adr"),
    ("evals", "evals", "*.md", "eval"),
)


def source_digest(base: Path) -> str:
    """Fingerprint selected paths and contents, including uncommitted local copies."""
    sources = {}
    for _category, directory, pattern, _kind in CATALOG_SCANS:
        for path in (base / directory).rglob(pattern):
            if path.is_file():
                sources[("repository", path.relative_to(base).as_posix())] = path
    for scope, root, directory in (
        ("repository", base, ".agents/skills"),
        ("home", Path.home(), ".claude/skills"),
    ):
        for path in (root / directory).glob("*/SKILL.md"):
            if path.is_file():
                sources[(scope, path.relative_to(root).as_posix())] = path
    capsule = base / "AGENTS.md"
    if capsule.is_file():
        sources[("repository", "AGENTS.md")] = capsule

    records = [
        [scope, relative, sha256(path.read_bytes()).hexdigest()]
        for (scope, relative), path in sorted(sources.items())
    ]
    agents_dir = base / "agents"
    if agents_dir.exists():
        records.extend(
            ["agent_directory", path.relative_to(base).as_posix()]
            for path in sorted(agents_dir.iterdir())
            if path.is_dir()
        )
    return sha256(json.dumps(records, ensure_ascii=True).encode("utf-8")).hexdigest()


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
    snapshot = source_digest(base)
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
        "source_digest": snapshot,
        "base_path": ".",
        "categories": {},
        "summary": {},
    }

    for category, directory, pattern, kind in CATALOG_SCANS:
        inventory["categories"][category] = scan_directory(
            base / directory, pattern, kind, base
        )
    adr_paths = {item["path"] for item in inventory["categories"]["adrs"]}
    inventory["categories"]["docs"] = [
        item
        for item in inventory["categories"]["docs"]
        if item["path"] not in adr_paths
    ]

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

    if snapshot != source_digest(base):
        raise ValueError("Inventory inputs changed while scanning; regenerate the inventory")

    output_path = base / ".reports" / "governance-audit" / "inventory.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(inventory, indent=2, default=str) + "\n", encoding="utf-8"
    )
    print(f"Inventory written to {output_path}")
    print(json.dumps(inventory["summary"], indent=2))


if __name__ == "__main__":
    main()
