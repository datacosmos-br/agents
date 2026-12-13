# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Exercise the ADR index gate, including deleted records, through its CLI."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

from flext_infra import m, p, u

_REPOSITORY = Path(__file__).resolve().parents[1]
_HEADER = "| ADR | Date | Status | Decision |\n| --- | --- | --- | --- |\n"


def _root(tmp_path: Path, index: str, files: tuple[str, ...]) -> Path:
    tools = tmp_path / "tools"
    tools.mkdir()
    for name in ("check_docs_links.py", "strict_subprocess.py"):
        shutil.copyfile(_REPOSITORY / "tools" / name, tools / name)
    adr = tmp_path / "docs" / "adr"
    adr.mkdir(parents=True)
    (adr / "README.md").write_text(index, encoding="utf-8")
    for name in files:
        (adr / name).write_text("# ADR\n", encoding="utf-8")
    return tmp_path


def _run(root: Path) -> p.Cli.CommandOutput:
    return u.Cli.run(
        [sys.executable, str(root / "tools" / "check_docs_links.py")],
        m.Cli.RunRequest(check=False),
    ).unwrap()


def _index(active: str, deleted: str) -> str:
    return (
        "# Index\n\n"
        + _HEADER
        + active
        + "\n## Deleted records\n\n"
        + _HEADER
        + deleted
    )


def test_deleted_records_without_files_keep_the_gate_green(tmp_path: Path) -> None:
    """Accept a retired ADR when its file is absent."""
    root = _root(
        tmp_path,
        _index(
            "| `ADR-0002` | d | Accepted | x |\n",
            "| `ADR-0001` | d | Superseded | y |\n",
        ),
        ("ADR-0002-kept.md",),
    )
    result = _run(root)
    assert result.exit_code == 0, result.stdout + result.stderr
    assert "ADR bijection holds (1 files)" in result.stdout


def test_deleted_record_that_still_has_a_file_is_red(tmp_path: Path) -> None:
    """Report the specific file contradicting a deletion record."""
    root = _root(
        tmp_path,
        _index(
            "| `ADR-0002` | d | Accepted | x |\n",
            "| `ADR-0001` | d | Superseded | y |\n",
        ),
        ("ADR-0002-kept.md", "ADR-0001-gone.md"),
    )
    result = _run(root)
    assert result.exit_code != 0
    assert "ADR recorded as deleted still has a file: ADR-0001-gone.md" in result.stdout


def test_id_both_active_and_deleted_is_red(tmp_path: Path) -> None:
    """Reject overlap between active and deleted ADR identifiers."""
    root = _root(
        tmp_path,
        _index(
            "| `ADR-0002` | d | Accepted | x |\n",
            "| `ADR-0002` | d | Superseded | y |\n",
        ),
        ("ADR-0002-kept.md",),
    )
    result = _run(root)
    assert result.exit_code != 0
    assert "ADR both indexed and recorded as deleted: ADR-0002" in result.stdout


def test_published_repository_links_are_checked_locally(tmp_path: Path) -> None:
    """A site link outside docs must still fail when its tracked target vanishes."""
    root = _root(
        tmp_path, _index("| `ADR-0001` | d | Accepted | x |\n", ""), ("ADR-0001-x.md",)
    )
    rule = root / "rules/law.md"
    rule.parent.mkdir()
    rule.write_text("# Law\n", encoding="utf-8")
    target = "https://github.com/datacosmos-br/agents/blob/dev/rules/law.md#law"
    (root / "docs/index.md").write_text(f"[law]({target})\n", encoding="utf-8")
    assert _run(root).exit_code == 0
    rule.unlink()
    result = _run(root)
    assert result.exit_code != 0
    assert f"broken link -> {target}" in result.stdout
