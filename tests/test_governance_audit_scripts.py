"""Exercise audit scripts against private repository and host fixtures.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import sys
from pathlib import Path

import pytest
from flext_infra import c, m, p, u

from agents_governance import ApprovedArtifact, audit_precedence
from agents_governance.gates.inventory import get_git_info, source_revision

pytestmark = pytest.mark.slow


@pytest.fixture
def audit_checkout(tmp_path: Path) -> tuple[Path, dict[str, str]]:
    """Return a committed catalog and an isolated tracker environment."""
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
        "src/agents_governance/gates",
        "agents",
        "evals",
    ):
        (root / directory).mkdir(parents=True, exist_ok=True)
    source = Path(__file__).resolve().parents[1] / "src" / "agents_governance" / "gates"
    for name in ("inventory.py", "find_duplicates.py"):
        shutil.copyfile(
            source / name, root / "src" / "agents_governance" / "gates" / name
        )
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
            f"---\nname: {name}\n"
            "description: The same metadata must not become a body sentence.\n"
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
        u.Cli.run(
            ("git", *arguments),
            m.Cli.RunRequest(
                cwd=root,
                env=environment,
                inherit_environment=False,
                timeout=2,
                output=c.Cli.ProcessOutputMode.INHERIT,
            ),
        ).unwrap()
    return root, environment


def _run(name: str, root: Path, environment: dict[str, str]) -> p.Cli.CommandOutput:
    result = u.Cli.run(
        (sys.executable, str(root / "src" / "agents_governance" / "gates" / name)),
        m.Cli.RunRequest(
            cwd=root.parent,
            env=environment,
            inherit_environment=False,
            timeout=2,
            check=False,
        ),
    ).unwrap()
    assert not result.outcome.timed_out, result.stderr
    return result


def _inventory(root: Path, environment: dict[str, str]) -> Path:
    result = _run("inventory.py", root, environment)
    assert result.exit_code == 0, result.stderr
    return root / ".reports" / "governance-audit" / "inventory.json"


@pytest.mark.asyncio
async def test_inventory_from_running_loop(
    audit_checkout: tuple[Path, dict[str, str]],
) -> None:
    """Read the same committed revision with and without a running loop."""
    root, _ = audit_checkout
    revision = await asyncio.to_thread(source_revision, root)
    assert source_revision(root) == revision
    assert get_git_info(root / "docs/guide.md", root)["commit"] == revision


@pytest.mark.asyncio
async def test_history_proof_from_running_loop(
    audit_checkout: tuple[Path, dict[str, str]],
) -> None:
    """Require real Git history for a predecessor even in async providers."""
    root, _ = audit_checkout
    source = root / "skills/beta/SKILL.md"
    known = ApprovedArtifact("skill:beta", ("supersedes:skill:alpha",), source)
    missing = ApprovedArtifact("skill:beta", ("supersedes:skill:missing",), source)
    await asyncio.to_thread(audit_precedence, root, (known,))
    audit_precedence(root, (known,))
    with pytest.raises(ValueError, match="does not resolve through Git history"):
        audit_precedence(root, (missing,))


def test_inventory_is_portable_and_retains_scoped_home_records(
    audit_checkout: tuple[Path, dict[str, str]],
) -> None:
    """Keep host paths relative and separate ADRs from general documents."""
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
    assert result.exit_code == 0, result.stderr
    assert "Total items to analyze: 6" in result.stdout


def test_duplicate_analysis_ignores_metadata_and_repeated_paths(
    audit_checkout: tuple[Path, dict[str, str]],
) -> None:
    """Count each document once and compare only its body."""
    root, environment = audit_checkout
    report = _inventory(root, environment)
    inventory = json.loads(report.read_text(encoding="utf-8"))
    inventory["categories"]["docs"].extend(inventory["categories"]["adrs"])
    report.write_text(json.dumps(inventory), encoding="utf-8")
    result = _run("find_duplicates.py", root, environment)
    assert result.exit_code == 0, result.stderr
    assert "Title:" not in result.stdout
    assert "Sentence:" not in result.stdout
    assert "Total items to analyze: 5" in result.stdout


@pytest.mark.parametrize("failure", ["missing-file", "invalid-utf8", "stale-revision"])
def test_duplicate_analysis_propagates_incomplete_inputs(
    audit_checkout: tuple[Path, dict[str, str]], failure: str
) -> None:
    """Stop before reporting counts for missing, corrupt or stale records."""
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
    assert result.exit_code != 0
    assert result.stderr
    assert "Total items to analyze:" not in result.stdout


def test_inventory_does_not_turn_tracker_failure_into_an_empty_census(
    audit_checkout: tuple[Path, dict[str, str]],
) -> None:
    """Preserve the tracker exit code and withhold the incomplete inventory."""
    root, environment = audit_checkout
    bd = Path(environment["PATH"].split(os.pathsep)[0]) / "bd"
    bd.write_text("#!/bin/sh\nexit 23\n", encoding="utf-8")
    result = _run("inventory.py", root, environment)
    assert result.exit_code != 0
    assert "23" in result.stderr
    assert not (root / ".reports" / "governance-audit" / "inventory.json").exists()


@pytest.mark.parametrize("scope", ["repository", "home"])
@pytest.mark.parametrize("change", ["new", "modified"])
def test_duplicate_analysis_requires_current_content_snapshot(
    audit_checkout: tuple[Path, dict[str, str]], scope: str, change: str
) -> None:
    """Require a new inventory even for changes outside Git history."""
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
    assert result.exit_code != 0
    assert "Inventory source content changed" in result.stderr
    assert "Total items to analyze:" not in result.stdout

    report = _inventory(root, environment)
    inventory = json.loads(report.read_text(encoding="utf-8"))
    assert inventory["source_revision"] == revision
    result = _run("find_duplicates.py", root, environment)
    assert result.exit_code == 0, result.stderr
    assert "Total items to analyze:" in result.stdout
