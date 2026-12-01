#!/usr/bin/env python3
"""Inventory all artifacts in ~/agents for governance alignment."""
import json
import os
import subprocess
from pathlib import Path
from typing import Any


def get_git_info(path: Path) -> dict[str, Any]:
    """Get git info for a file."""
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--format=%H|%an|%ad|%s", "--", str(path)],
            capture_output=True,
            text=True,
            cwd="/home/marlonsc/agents",
        )
        if result.returncode == 0 and result.stdout.strip():
            parts = result.stdout.strip().split("|", 3)
            return {
                "commit": parts[0],
                "author": parts[1],
                "date": parts[2],
                "subject": parts[3] if len(parts) > 3 else "",
            }
    except Exception:
        pass
    return {}


def get_file_size(path: Path) -> int:
    """Get file size in bytes."""
    try:
        return path.stat().st_size
    except Exception:
        return 0


def count_lines(path: Path) -> int:
    """Count lines in a file."""
    try:
        return len(path.read_text(encoding="utf-8", errors="ignore").splitlines())
    except Exception:
        return 0


def scan_directory(root: Path, pattern: str, category: str) -> list[dict[str, Any]]:
    """Scan directory for files matching pattern."""
    items = []
    for path in root.rglob(pattern):
        if path.is_file():
            rel_path = path.relative_to("/home/marlonsc/agents")
            stat = path.stat()
            git_info = get_git_info(path)
            items.append({
                "path": str(rel_path),
                "absolute_path": str(path),
                "category": category,
                "size_bytes": stat.st_size,
                "lines": count_lines(path),
                "modified": stat.st_mtime,
                "git": git_info,
            })
    return items


def main():
    base = Path("/home/marlonsc/agents")
    inventory = {
        "generated_at": subprocess.run(["date", "-Iseconds"], capture_output=True, text=True).stdout.strip(),
        "base_path": str(base),
        "categories": {},
        "summary": {},
    }

    # Rules
    rules = scan_directory(base / "rules", "*.md", "rule")
    inventory["categories"]["rules"] = rules

    # Skills (SKILL.md files)
    skills = scan_directory(base / "skills", "SKILL.md", "skill")
    inventory["categories"]["skills"] = skills

    # Commands
    commands = scan_directory(base / "commands", "*.md", "command")
    inventory["categories"]["commands"] = commands

    # Docs
    docs = scan_directory(base / "docs", "*.md", "doc")
    inventory["categories"]["docs"] = docs

    # ADRs
    adrs = scan_directory(base / "docs" / "adr", "*.md", "adr")
    inventory["categories"]["adrs"] = adrs

    # Agents (subdirectories in agents/)
    agents_dir = base / "agents"
    agents = []
    if agents_dir.exists():
        for item in agents_dir.iterdir():
            if item.is_dir():
                agents.append({
                    "path": str(item.relative_to(base)),
                    "name": item.name,
                    "type": "agent_directory",
                })
    inventory["categories"]["agents"] = agents

    # Evals
    evals = scan_directory(base / "evals", "*.md", "eval")
    inventory["categories"]["evals"] = evals

    # .claude/skills (local copies)
    claude_skills = []
    claude_skills_dir = Path.home() / ".claude" / "skills"
    if claude_skills_dir.exists():
        for skill_dir in claude_skills_dir.iterdir():
            if skill_dir.is_dir():
                skill_file = skill_dir / "SKILL.md"
                if skill_file.exists():
                    rel_path = skill_file.relative_to(Path.home() / ".claude" / "skills")
                    stat = skill_file.stat()
                    git_info = get_git_info(skill_file)
                    claude_skills.append({
                        "path": f".claude/skills/{rel_path}",
                        "absolute_path": str(skill_file),
                        "category": "claude_skill",
                        "name": skill_dir.name,
                        "size_bytes": stat.st_size,
                        "lines": count_lines(skill_file),
                        "modified": stat.st_mtime,
                        "git": git_info,
                    })
    inventory["categories"]["claude_skills"] = claude_skills

    # .agents/skills (local copies)
    agents_skills = []
    agents_skills_dir = base / ".agents" / "skills"
    if agents_skills_dir.exists():
        for skill_dir in agents_skills_dir.iterdir():
            if skill_dir.is_dir():
                skill_file = skill_dir / "SKILL.md"
                if skill_file.exists():
                    rel_path = skill_file.relative_to(agents_skills_dir)
                    stat = skill_file.stat()
                    git_info = get_git_info(skill_file)
                    agents_skills.append({
                        "path": f".agents/skills/{rel_path}",
                        "absolute_path": str(skill_file),
                        "category": "agents_skill",
                        "name": skill_dir.name,
                        "size_bytes": stat.st_size,
                        "lines": count_lines(skill_file),
                        "modified": stat.st_mtime,
                        "git": git_info,
                    })
    inventory["categories"]["agents_skills"] = agents_skills

    # Beads
    beads = []
    try:
        result = subprocess.run(
            ["bd", "list", "--json"],
            capture_output=True,
            text=True,
            cwd="/home/marlonsc/agents",
        )
        if result.returncode == 0:
            beads = json.loads(result.stdout)
    except Exception:
        pass
    inventory["categories"]["beads"] = beads

    # Summary
    inventory["summary"] = {
        "rules": len(rules),
        "skills": len(skills),
        "commands": len(commands),
        "docs": len(docs),
        "adrs": len(adrs),
        "agents": len(agents),
        "evals": len(evals),
        "claude_skills": len(claude_skills),
        "agents_skills": len(agents_skills),
        "beads": len(beads),
    }

    output_path = base / "docs" / "audit" / "inventory.json"
    output_path.write_text(json.dumps(inventory, indent=2, default=str))
    print(f"Inventory written to {output_path}")
    print(json.dumps(inventory["summary"], indent=2))


if __name__ == "__main__":
    main()