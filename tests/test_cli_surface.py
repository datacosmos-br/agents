# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Validate the declarative FLEXT CLI surface, boundary rules, and 4-bucket layout."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from typing import Literal

import pytest
from flext_infra import m, u

from agents_governance.cli.app import run_cli
from agents_governance.cli_api_boundary import SubprocessAstGrep, scan

_REPO_ROOT = Path(__file__).resolve().parents[1]
_USAGE_ERROR_CODE = 2


class _FakePorts:
    """In-memory GateRunnerPort double recording invoked operations."""

    def __init__(self, *, fail_label: str | None = None) -> None:
        self.calls: list[tuple[str, object]] = []
        self._fail_label = fail_label

    def _maybe_fail(self, name: str) -> None:
        if self._fail_label == name:
            msg = f"simulated failure in {name}"
            raise ValueError(msg)

    def audit_bundle(self) -> None:
        self.calls.append(("audit_bundle", None))
        self._maybe_fail("audit_bundle")

    def audit_inventory(self) -> None:
        self.calls.append(("audit_inventory", None))
        self._maybe_fail("audit_inventory")

    def audit_duplicates(self) -> None:
        self.calls.append(("audit_duplicates", None))
        self._maybe_fail("audit_duplicates")

    def docs_check_links(self) -> int:
        self.calls.append(("docs_check_links", None))
        self._maybe_fail("docs_check_links")
        return 0

    def beads_sync_activation(self, root: Path) -> None:
        self.calls.append(("beads_sync_activation", root))
        self._maybe_fail("beads_sync_activation")

    def evals_normalize(self, mode: Literal["apply", "check"]) -> None:
        self.calls.append(("evals_normalize", mode))
        self._maybe_fail("evals_normalize")

    def codes(self, mode: Literal["apply", "check"]) -> None:
        self.calls.append(("codes", mode))
        self._maybe_fail("codes")

    def gate_python_resources(
        self, operation: Literal["check", "fix", "format"]
    ) -> None:
        self.calls.append(("gate_python_resources", operation))
        self._maybe_fail("gate_python_resources")

    def gate_waza(self, state_root: Path | None) -> None:
        self.calls.append(("gate_waza", state_root))
        self._maybe_fail("gate_waza")

    def gate_artifact(
        self,
        mode: Literal["build", "publish", "runtime", "validate"],
        state_root: Path | None,
        *,
        profile: bool,
    ) -> None:
        self.calls.append(("gate_artifact", (mode, state_root, profile)))
        self._maybe_fail("gate_artifact")


@pytest.mark.parametrize(
    "argv",
    [
        ["--help"],
        ["audit", "--help"],
        ["docs", "--help"],
        ["beads", "--help"],
        ["evals", "--help"],
        ["codes", "--help"],
        ["codes", "check"],
        ["gate", "--help"],
        ["docs", "check-links"],
        ["evals", "normalize", "--mode", "check"],
    ],
)
def test_cli_routes_help_and_readonly_checks(argv: list[str]) -> None:
    """Every declared CLI group exposes help and readonly checks succeed."""
    assert run_cli(argv) == 0


@pytest.mark.parametrize(
    ("argv", "expected_call"),
    [
        (["audit", "bundle"], ("audit_bundle", None)),
        (["audit", "inventory"], ("audit_inventory", None)),
        (["docs", "check-links"], ("docs_check_links", None)),
        (["evals", "normalize", "--mode", "check"], ("evals_normalize", "check")),
        (["audit", "duplicates"], ("audit_duplicates", None)),
        (["beads", "sync-activation"], ("beads_sync_activation", _REPO_ROOT)),
        (
            ["gate", "python-resources", "--operation", "format"],
            ("gate_python_resources", "format"),
        ),
        (["gate", "waza"], ("gate_waza", None)),
        (
            ["gate", "artifact", "--mode", "validate"],
            ("gate_artifact", ("validate", None, False)),
        ),
    ],
)
def test_cli_dispatches_all_routes_through_injected_ports(
    argv: list[str],
    expected_call: tuple[str, object],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Every route invokes its injected port without touching global state."""
    monkeypatch.delenv("WAZA_STATE_ROOT", raising=False)
    monkeypatch.delenv("ARTIFACT_STATE_ROOT", raising=False)
    monkeypatch.delenv("ARTIFACT_PROFILE", raising=False)
    ports = _FakePorts()
    assert run_cli(argv, ports=ports, repository_root=_REPO_ROOT) == 0
    assert ports.calls == [expected_call]


def test_cli_rejects_invalid_literal_options_without_traceback() -> None:
    """Invalid Literal choices fail cleanly at the facade without Python tracebacks."""
    completed = u.Cli.run(
        [
            sys.executable,
            "-m",
            "agents_governance",
            "gate",
            "python-resources",
            "--operation",
            "invalid",
        ],
        m.Cli.RunRequest(cwd=_REPO_ROOT, check=False),
    ).unwrap()
    assert completed.exit_code == _USAGE_ERROR_CODE
    assert "Traceback" not in completed.stderr


def test_cli_propagates_gate_error_without_traceback(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Operational gate errors return failure exit code without leaking tracebacks."""
    ports = _FakePorts(fail_label="gate_waza")
    exit_code = run_cli(["gate", "waza"], ports=ports, repository_root=_REPO_ROOT)
    assert exit_code == 1
    assert ports.calls == [("gate_waza", None)]
    captured = capsys.readouterr()
    assert "Traceback" not in captured.err


@pytest.mark.slow
def test_cli_audit_bundle() -> None:
    """The internal validation CLI runs audit bundle cleanly."""
    assert run_cli(["audit", "bundle"]) == 0


def test_cli_rejects_unknown_command() -> None:
    """Unknown subcommands fail with non-zero usage exit code."""
    assert run_cli(["nonexistent-command"]) == _USAGE_ERROR_CODE


def test_internal_cli_and_services_satisfy_cli_api_boundary() -> None:
    """New CLI and service layers satisfy the packaged ast-grep boundary rules."""
    assert shutil.which("ast-grep"), "ast-grep is declared in the project toolchain"
    findings = scan(
        _REPO_ROOT / "src" / "agents_governance",
        catalog_root=_REPO_ROOT,
        runner=SubprocessAstGrep(),
    )
    cli_and_service_findings = [
        finding for finding in findings if finding.path.parts[0] in {"cli", "services"}
    ]
    assert cli_and_service_findings == []


def test_four_bucket_layout_enforced() -> None:
    """Only src/, tests/, packaged skill scripts, and conftest.py carry Python files."""
    for removed in (
        "tools",
        ".kilo",
        ".serena",
        ".vscode",
        "settings",
        "metadata.json",
        "ECOSYSTEM.md",
        "VALIDATE_ON_CHANGE.md",
        "docs/plans",
    ):
        assert not (_REPO_ROOT / removed).exists(), f"unexpected residue: {removed}"
    assert not list((_REPO_ROOT / "docs").rglob("*.py"))
    assert (_REPO_ROOT / "docs" / "agents" / "README.md").is_file()

    allowed_roots = {"src", "tests", "skills", "evals"}
    stray_python = [
        entry.name
        for entry in _REPO_ROOT.iterdir()
        if not entry.name.startswith(".")
        and entry.name not in allowed_roots
        and (
            (entry.is_file() and entry.suffix == ".py" and entry.name != "conftest.py")
            or (entry.is_dir() and any(entry.rglob("*.py")))
        )
    ]
    assert stray_python == []
