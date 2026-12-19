"""Exercise the global artifact code registry.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path

import pytest

from agents_governance.gates.codes_gate import main

_HEADER = """---
description: fixture
metadata:
  aihub.tags: '["route:both"]'
---

"""


def _artifact(root: Path, relative: str, title: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"{_HEADER}# {title}\n", encoding="utf-8")
    return path


def _catalog(root: Path) -> None:
    _artifact(root, "rules/one.md", "One")
    _artifact(root, "skills/alpha/SKILL.md", "Alpha")
    _artifact(root, "skills/beta/SKILL.md", "Beta")
    _artifact(root, "commands/run.md", "Run")
    adr = root / "docs/adr/ADR-0007-decision.md"
    adr.parent.mkdir(parents=True, exist_ok=True)
    adr.write_text("# ADR-0007 - Decision\n", encoding="utf-8")


def _index(root: Path) -> str:
    """Return the index rows with their column padding collapsed."""
    text = (root / "docs/codes-index.md").read_text(encoding="utf-8")
    return "\n".join(" ".join(line.split()) for line in text.splitlines())


def test_apply_is_stable_and_appends_new_codes(tmp_path: Path) -> None:
    """Keep existing codes and append the next free one."""
    _catalog(tmp_path)
    main(["--mode", "apply", "--root", str(tmp_path)])
    first = _index(tmp_path)
    assert "| S0001 | `skills/alpha/SKILL.md` | ativo |" in first
    assert "| S0002 | `skills/beta/SKILL.md` | ativo |" in first
    assert "| A0007 | `docs/adr/ADR-0007-decision.md` | ativo |" in first
    _artifact(tmp_path, "skills/aaa/SKILL.md", "Aaa")
    main(["--mode", "apply", "--root", str(tmp_path)])
    second = _index(tmp_path)
    assert "| S0001 | `skills/alpha/SKILL.md` | ativo |" in second
    assert "| S0002 | `skills/beta/SKILL.md` | ativo |" in second
    assert "| S0003 | `skills/aaa/SKILL.md` | ativo |" in second


def test_check_rejects_a_heading_code_mismatch(tmp_path: Path) -> None:
    """Reject a heading that disagrees with the index."""
    _catalog(tmp_path)
    main(["--mode", "apply", "--root", str(tmp_path)])
    skill = tmp_path / "skills/alpha/SKILL.md"
    tampered = skill.read_text(encoding="utf-8").replace("[S0001]", "[S0099]")
    skill.write_text(tampered, encoding="utf-8")
    with pytest.raises(ValueError, match="heading declares"):
        main(["--mode", "check", "--root", str(tmp_path)])


def test_check_rejects_a_missing_indexed_artifact(tmp_path: Path) -> None:
    """Reject an index entry whose artifact disappeared."""
    _catalog(tmp_path)
    main(["--mode", "apply", "--root", str(tmp_path)])
    (tmp_path / "commands/run.md").unlink()
    with pytest.raises(ValueError, match="active artifact is missing"):
        main(["--mode", "check", "--root", str(tmp_path)])


def test_removed_artifact_retires_its_code_without_reuse(tmp_path: Path) -> None:
    """Retire a removed artifact's code and never hand it to a new one."""
    _catalog(tmp_path)
    main(["--mode", "apply", "--root", str(tmp_path)])
    (tmp_path / "commands/run.md").unlink()
    main(["--mode", "apply", "--root", str(tmp_path)])
    assert "| C0001 | `commands/run.md` | aposentado |" in _index(tmp_path)
    _artifact(tmp_path, "commands/new.md", "New")
    main(["--mode", "apply", "--root", str(tmp_path)])
    final = _index(tmp_path)
    assert "| C0002 | `commands/new.md` | ativo |" in final
    assert "| C0001 | `commands/new.md`" not in final


def test_renamed_artifact_keeps_its_code(tmp_path: Path) -> None:
    """Move a code with its artifact instead of retiring it."""
    _catalog(tmp_path)
    main(["--mode", "apply", "--root", str(tmp_path)])
    (tmp_path / "rules/one.md").rename(tmp_path / "rules/renamed.md")
    main(["--mode", "apply", "--root", str(tmp_path)])
    index = _index(tmp_path)
    assert "| R0001 | `rules/renamed.md` | ativo |" in index
    assert "`rules/one.md`" not in index


def test_recreated_path_gets_a_new_code(tmp_path: Path) -> None:
    """Never revive a retired code by its old path."""
    _catalog(tmp_path)
    main(["--mode", "apply", "--root", str(tmp_path)])
    (tmp_path / "commands/run.md").unlink()
    main(["--mode", "apply", "--root", str(tmp_path)])
    _artifact(tmp_path, "commands/run.md", "Unrelated")
    main(["--mode", "apply", "--root", str(tmp_path)])
    index = _index(tmp_path)
    assert "| C0001 | `commands/run.md` | aposentado |" in index
    assert "| C0002 | `commands/run.md` | ativo |" in index


def test_retired_adr_code_is_not_revived_by_another_path(tmp_path: Path) -> None:
    """Revive a retired ADR code only at the path that retired it."""
    _catalog(tmp_path)
    main(["--mode", "apply", "--root", str(tmp_path)])
    old = tmp_path / "docs/adr/ADR-0007-decision.md"
    old.unlink()
    main(["--mode", "apply", "--root", str(tmp_path)])
    other = tmp_path / "docs/adr/ADR-0007-other.md"
    other.write_text("# ADR-0007 - Other\n", encoding="utf-8")
    with pytest.raises(ValueError, match="A0007 is retired at"):
        main(["--mode", "apply", "--root", str(tmp_path)])
    other.unlink()
    old.write_text("# ADR-0007 - Decision\n", encoding="utf-8")
    main(["--mode", "apply", "--root", str(tmp_path)])
    assert "| A0007 | `docs/adr/ADR-0007-decision.md` | ativo |" in _index(tmp_path)


def test_check_rejects_an_unindexed_adr(tmp_path: Path) -> None:
    """Require every ADR to be present in the index."""
    _catalog(tmp_path)
    main(["--mode", "apply", "--root", str(tmp_path)])
    index = tmp_path / "docs/codes-index.md"
    rows = [
        line
        for line in index.read_text(encoding="utf-8").splitlines()
        if "ADR-0007" not in line
    ]
    index.write_text("\n".join(rows) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="artifact is not indexed"):
        main(["--mode", "check", "--root", str(tmp_path)])


def test_cross_category_move_is_not_transferred(tmp_path: Path) -> None:
    """Never carry a code across catalog categories."""
    _catalog(tmp_path)
    main(["--mode", "apply", "--root", str(tmp_path)])
    (tmp_path / "rules/one.md").rename(tmp_path / "commands/one.md")
    with pytest.raises(ValueError, match="unindexed artifact declares a code"):
        main(["--mode", "apply", "--root", str(tmp_path)])
    moved = tmp_path / "commands/one.md"
    text = moved.read_text(encoding="utf-8").replace("[R0001] ", "")
    moved.write_text(text, encoding="utf-8")
    main(["--mode", "apply", "--root", str(tmp_path)])
    index = _index(tmp_path)
    assert "| R0001 | `rules/one.md` | aposentado |" in index
    assert "| C0002 | `commands/one.md` | ativo |" in index
