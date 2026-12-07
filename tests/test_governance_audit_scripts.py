"""Exercise audit scripts against private repository and host fixtures.

Copyright (c) 2026 Datacosmos. SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.fixture
def audit_checkout(tmp_path: Path) -> tuple[Path, dict[str, str]]:
    root = tmp_path / "catalog"
    home = tmp_path / "home"
    binaries = tmp_path / "bin"
    binaries.mkdir()
    home.mkdir()
    environment = {
        name: value for name, value in os.environ.items() if not name.startswith("GIT_")
    }
    environment.update(
        HOME=str(home),
        XDG_CONFIG_HOME=str(home / "config"),
        GIT_CONFIG_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL=str(home / "gitconfig"),
        PATH=f"{binaries}{os.pathsep}{environment['PATH']}",
    )
    for directory in (
        "rules",
        "skills/alpha",
        "skills/beta",
        "commands",
        "docs/adr",
        "docs/audit",
        "agents",
        "evals",
    ):
        (root / directory).mkdir(parents=True, exist_ok=True)
    source = Path(__file__).resolve().parents[1] / "docs" / "audit"
    for name in ("inventory.py", "find_duplicates.py"):
        shutil.copyfile(source / name, root / "docs" / "audit" / name)
    (root / ".gitignore").write_text(".reports/\n", encoding="utf-8")
    (root / "docs/adr/ADR-0001-first.md").write_text(
        "# First decision\n\nKeep one distinct decision record.\n", encoding="utf-8"
    )
    (root / "docs/adr/README.md").write_text("# Decisions\n", encoding="utf-8")
    (root / "docs/guide.md").write_text("# Guide\n", encoding="utf-8")
    for name, sentence in (
        ("alpha", "Always validate the published artifact at its entry point."),
        ("beta", "Never replace the repository's immutable catalog identity."),
    ):
        (root / "skills" / name / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: The same metadata must not become a body sentence.\n"
            f"---\n\n# {name.title()}\n\n{sentence}\n",
            encoding="utf-8",
        )
    bd = binaries / "bd"
    bd.write_text(
        '#!/bin/sh\n[ "$*" = "list --all --limit 0 --flat --json" ] || exit 64\n'
        "printf '%s\\n' '[]'\n",
        encoding="utf-8",
    )
    bd.chmod(0o755)
    for arguments in (
        ("init", "--quiet"),
        ("add", "--", ".gitignore", "docs", "skills"),
        (
            "-c",
            "user.name=Audit fixture",
            "-c",
            "user.email=audit@example.invalid",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "--quiet",
            "-m",
            "fixture",
        ),
    ):
        subprocess.run(
            ("git", *arguments), cwd=root, env=environment, check=True, timeout=2
        )
    return root, environment


def _run(
    name: str, root: Path, environment: dict[str, str]
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        (sys.executable, str(root / "docs" / "audit" / name)),
        cwd=root.parent,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
        timeout=2,
    )


def _inventory(root: Path, environment: dict[str, str]) -> Path:
    result = _run("inventory.py", root, environment)
    assert result.returncode == 0, result.stderr
    return root / ".reports" / "governance-audit" / "inventory.json"


def test_inventory_is_portable_and_retains_scoped_home_records(
    audit_checkout: tuple[Path, dict[str, str]],
) -> None:
    root, environment = audit_checkout
    home = Path(environment["HOME"])
    skill = home / ".claude" / "skills" / "local" / "SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("# Local skill\n", encoding="utf-8")
    report = _inventory(root, environment)
    inventory = json.loads(report.read_text(encoding="utf-8"))
    docs = {item["path"] for item in inventory["categories"]["docs"]}
    adrs = {item["path"] for item in inventory["categories"]["adrs"]}
    assert adrs == {"docs/adr/ADR-0001-first.md"}
    assert "docs/adr/README.md" in docs
    assert not docs & adrs
    local = inventory["categories"]["claude_skills"][0]
    assert local["path"] == ".claude/skills/local/SKILL.md"
    assert local["scope"] == "home"
    assert local["git"] == {"status": "outside-repository"}
    assert str(home) not in report.read_text(encoding="utf-8")
    assert not (root / "docs" / "audit" / "inventory.json").exists()
    result = _run("find_duplicates.py", root, environment)
    assert result.returncode == 0, result.stderr
    assert "Total items to analyze: 6" in result.stdout


def test_duplicate_analysis_ignores_metadata_and_repeated_paths(
    audit_checkout: tuple[Path, dict[str, str]],
) -> None:
    root, environment = audit_checkout
    report = _inventory(root, environment)
    inventory = json.loads(report.read_text(encoding="utf-8"))
    inventory["categories"]["docs"].extend(inventory["categories"]["adrs"])
    report.write_text(json.dumps(inventory), encoding="utf-8")
    result = _run("find_duplicates.py", root, environment)
    assert result.returncode == 0, result.stderr
    assert "Title:" not in result.stdout
    assert "Sentence:" not in result.stdout
    assert "Total items to analyze: 5" in result.stdout


@pytest.mark.parametrize("failure", ("missing-file", "invalid-utf8", "stale-revision"))
def test_duplicate_analysis_propagates_incomplete_inputs(
    audit_checkout: tuple[Path, dict[str, str]], failure: str
) -> None:
    root, environment = audit_checkout
    report = _inventory(root, environment)
    if failure == "missing-file":
        (root / "docs/guide.md").unlink()
    elif failure == "invalid-utf8":
        (root / "docs/guide.md").write_bytes(b"\xff")
    else:
        inventory = json.loads(report.read_text(encoding="utf-8"))
        inventory["source_revision"] = "0" * 40
        report.write_text(json.dumps(inventory), encoding="utf-8")
    result = _run("find_duplicates.py", root, environment)
    assert result.returncode != 0
    assert result.stderr
    assert "Total items to analyze:" not in result.stdout


def test_inventory_does_not_turn_tracker_failure_into_an_empty_census(
    audit_checkout: tuple[Path, dict[str, str]],
) -> None:
    root, environment = audit_checkout
    bd = Path(environment["PATH"].split(os.pathsep)[0]) / "bd"
    bd.write_text("#!/bin/sh\nexit 23\n", encoding="utf-8")
    result = _run("inventory.py", root, environment)
    assert result.returncode != 0
    assert "23" in result.stderr
    assert not (root / ".reports" / "governance-audit" / "inventory.json").exists()


@pytest.mark.parametrize("scope", ("repository", "home"))
@pytest.mark.parametrize("change", ("new", "modified"))
def test_duplicate_analysis_requires_current_content_snapshot(
    audit_checkout: tuple[Path, dict[str, str]], scope: str, change: str
) -> None:
    root, environment = audit_checkout
    if scope == "home":
        path = Path(environment["HOME"]) / ".claude" / "skills" / "local" / "SKILL.md"
        path.parent.mkdir(parents=True)
    else:
        path = root / "docs" / ("guide.md" if change == "modified" else "new.md")
    if change == "modified":
        path.write_text("# Before\n", encoding="utf-8")

    report = _inventory(root, environment)
    revision = json.loads(report.read_text(encoding="utf-8"))["source_revision"]
    path.write_text(
        "# After\n\nAlways analyze the current catalog content.\n", encoding="utf-8"
    )
    result = _run("find_duplicates.py", root, environment)
    assert result.returncode != 0
    assert "Inventory source content changed" in result.stderr
    assert "Total items to analyze:" not in result.stdout

    report = _inventory(root, environment)
    inventory = json.loads(report.read_text(encoding="utf-8"))
    assert inventory["source_revision"] == revision
    result = _run("find_duplicates.py", root, environment)
    assert result.returncode == 0, result.stderr
    assert "Total items to analyze:" in result.stdout
