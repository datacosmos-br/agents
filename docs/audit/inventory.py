#!/usr/bin/env python3
"""Inventory repository and selected local artifacts for governance alignment.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

import asyncio
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from typing import Literal

CATALOG_SCANS = (
    ("rules", "rules", "*.md", "rule"),
    ("skills", "skills", "SKILL.md", "skill"),
    ("commands", "commands", "*.md", "command"),
    ("docs", "docs", "*.md", "doc"),
    ("adrs", "docs/adr", "ADR-*.md", "adr"),
    ("evals", "evals", "*.md", "eval"),
)


def source_digest(base: Path) -> str:
    """Return a digest of selected paths and bytes, including local edits."""
    sources = {}
    for _category, directory, pattern, _kind in CATALOG_SCANS:
        for path in (base / directory).rglob(pattern):
            if path.is_file():
                sources["repository", path.relative_to(base).as_posix()] = path
    for scope, root, directory in (
        ("repository", base, ".agents/skills"),
        ("home", Path.home(), ".claude/skills"),
    ):
        for path in (root / directory).glob("*/SKILL.md"):
            if path.is_file():
                sources[scope, path.relative_to(root).as_posix()] = path
    capsule = base / "AGENTS.md"
    if capsule.is_file():
        sources["repository", "AGENTS.md"] = capsule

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


def _capture(base: Path, tool: Literal["git", "bd"], *args: str) -> str:
    executable = shutil.which(tool)
    if executable is None:
        msg = f"{tool} not found on PATH"
        raise FileNotFoundError(msg)

    async def read_output() -> str:
        process = await asyncio.create_subprocess_exec(
            executable, *args, cwd=base, stdout=asyncio.subprocess.PIPE
        )
        output, _ = await process.communicate()
        if process.returncode:
            msg = f"{tool} {args!r} exited with status {process.returncode}"
            raise ChildProcessError(msg)
        return output.decode("utf-8")

    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None
    if loop is None:
        return asyncio.run(read_output())
    with ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(asyncio.run, read_output()).result()


def source_revision(base: Path) -> str:
    """Return the checked-out commit used by both audit commands."""
    return _capture(base, "git", "rev-parse", "HEAD").strip()


def get_git_info(path: Path, base: Path) -> dict[str, str]:
    """Return repository history without attributing external host files to it."""
    if not path.is_relative_to(base):
        return {"status": "outside-repository"}
    history = _capture(
        base,
        "git",
        "log",
        "-1",
        "--format=%H|%an|%ad|%s",
        "--",
        str(path.relative_to(base)),
    ).strip()
    if not history:
        return {}
    commit, author, date, *subject = history.split("|", 3)
    return {
        "commit": commit,
        "author": author,
        "date": date,
        "subject": subject[0] if subject else "",
    }


def count_lines(path: Path) -> int:
    """Return the line count, propagating read and decoding errors."""
    return len(path.read_text(encoding="utf-8").splitlines())


def _details(path: Path, base: Path) -> dict[str, object]:
    stat = path.stat()
    return {
        "size_bytes": stat.st_size,
        "lines": count_lines(path),
        "modified": stat.st_mtime,
        "git": get_git_info(path, base),
    }


def scan_directory(
    root: Path, pattern: str, category: str, base: Path
) -> list[dict[str, object]]:
    """Return matching repository files in stable path order."""
    return [
        {
            "path": path.relative_to(base).as_posix(),
            "category": category,
            **_details(path, base),
        }
        for path in sorted(root.rglob(pattern))
        if path.is_file()
    ]


def _local_skills(
    base: Path, root: Path, directory: str, category: str
) -> list[dict[str, object]]:
    skills = root / directory
    if not skills.exists():
        return []
    scope = {"scope": "home"} if category == "claude_skill" else {}
    return [
        {
            "path": skill_file.relative_to(root).as_posix(),
            **scope,
            "category": category,
            "name": skill_file.parent.name,
            **_details(skill_file, base),
        }
        for skill_file in sorted(skills.glob("*/SKILL.md"))
        if skill_file.exists()
    ]


def main() -> None:
    """Write the census only when its inputs stay stable throughout the scan.

    Raises:
        TypeError: The tracker returned a different JSON shape.
        ValueError: A catalog source changed during the scan.

    """
    base = Path(__file__).resolve().parents[2]
    snapshot = source_digest(base)
    revision = source_revision(base)
    generated_at = datetime.now(UTC).isoformat()
    categories = {
        category: scan_directory(base / directory, pattern, kind, base)
        for category, directory, pattern, kind in CATALOG_SCANS
    }
    adr_paths = {item["path"] for item in categories["adrs"]}
    categories["docs"] = [
        item for item in categories["docs"] if item["path"] not in adr_paths
    ]
    agents_dir = base / "agents"
    categories["agents"] = (
        [
            {
                "path": item.relative_to(base).as_posix(),
                "name": item.name,
                "type": "agent_directory",
            }
            for item in sorted(agents_dir.iterdir())
            if item.is_dir()
        ]
        if agents_dir.exists()
        else []
    )
    categories["claude_skills"] = _local_skills(
        base, Path.home(), ".claude/skills", "claude_skill"
    )
    categories["agents_skills"] = _local_skills(
        base, base, ".agents/skills", "agents_skill"
    )
    beads = json.loads(
        _capture(base, "bd", "list", "--all", "--limit", "0", "--flat", "--json")
    )
    if not isinstance(beads, list):
        msg = "bd list JSON must be an array"
        raise TypeError(msg)
    categories["beads"] = beads
    summary = {name: len(items) for name, items in categories.items()}
    inventory = {
        "generated_at": generated_at,
        "source_revision": revision,
        "source_digest": snapshot,
        "base_path": ".",
        "categories": categories,
        "summary": summary,
    }
    if snapshot != source_digest(base):
        msg = "Inventory inputs changed while scanning; regenerate the inventory"
        raise ValueError(msg)

    output_path = base / ".reports" / "governance-audit" / "inventory.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(inventory, indent=2, default=str) + "\n", encoding="utf-8"
    )
    sys.stdout.write(
        f"Inventory written to {output_path}\n{json.dumps(summary, indent=2)}\n"
    )


if __name__ == "__main__":
    main()
