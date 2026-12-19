"""Checkout-reading gates operate on the working directory, not the package path.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path

import pytest

from agents_governance.cli.app import run_cli


@pytest.mark.parametrize(
    "argv",
    [["docs", "check-links"], ["codes", "check"], ["audit", "bundle"]],
)
def test_gate_fails_loudly_outside_a_checkout(
    argv: list[str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A directory that is not a checkout is rejected, not swapped for the package."""
    monkeypatch.chdir(tmp_path)
    assert run_cli(argv) != 0
    captured = capsys.readouterr()
    assert "checkout" in captured.out + captured.err


def test_docs_gate_reads_the_working_checkout(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The docs gate reports the defects of the checkout it runs in."""
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "agents-governance"\n', encoding="utf-8"
    )
    adr = tmp_path / "docs" / "adr"
    adr.mkdir(parents=True)
    (adr / "README.md").write_text("# ADR index\n", encoding="utf-8")
    (tmp_path / "docs" / "guide.md").write_text(
        "[gone](missing.md)\n", encoding="utf-8"
    )
    monkeypatch.chdir(tmp_path)
    assert run_cli(["docs", "check-links"]) != 0
    assert "guide.md: broken link -> missing.md" in capsys.readouterr().out
