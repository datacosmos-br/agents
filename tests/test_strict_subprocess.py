"""The gate CLI boundary answers a failure with its cause and exit code.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

_TOOLS = Path(__file__).resolve().parents[1] / "tools"
_GATE = (
    "import sys\n"
    f"sys.path.insert(0, {str(_TOOLS)!r})\n"
    "from pathlib import Path\n"
    "from strict_subprocess import capture_strict, run_main\n"
    "run_main(lambda: capture_strict(\n"
    "    (sys.executable, '-c', sys.argv[1]), Path('.'), 'falha'))\n"
)


def _run(
    *, verbose: bool, child_script: str = "raise SystemExit(3)"
) -> subprocess.CompletedProcess[str]:
    environment = {**os.environ, "AGENTS_VERBOSE": "1" if verbose else "0"}
    return subprocess.run(
        (sys.executable, "-c", _GATE, child_script),
        capture_output=True,
        text=True,
        check=False,
        env=environment,
    )


def test_failure_prints_cause_and_keeps_exit_code() -> None:
    completed = _run(verbose=False)
    assert completed.returncode == 3
    assert completed.stderr.count("FATAL") == 1
    assert "exit 3:" in completed.stderr
    assert "Traceback" not in completed.stderr


def test_verbose_adds_traceback() -> None:
    completed = _run(verbose=True)
    assert completed.returncode == 3
    assert completed.stderr.count("FATAL") == 1
    assert "Traceback" in completed.stderr


def test_warning_retains_captured_output_and_fails_without_traceback() -> None:
    completed = _run(
        verbose=False,
        child_script=(
            "import sys\n"
            "print('artifact install context')\n"
            "print('warning: installer diagnostic', file=sys.stderr)\n"
        ),
    )
    assert completed.returncode == 1
    assert completed.stdout == ""
    assert completed.stderr.count("FATAL") == 1
    assert (
        "RuntimeError: subprocess emitted a forbidden warning: falha"
        in completed.stderr
    )
    assert "artifact install context" in completed.stderr
    assert "warning: installer diagnostic" in completed.stderr
    assert "Traceback" not in completed.stderr


@pytest.mark.parametrize("code", [None, 0, 2])
@pytest.mark.parametrize("verbose", [False, True])
def test_controlled_return_keeps_code_and_reports_failure_once(
    code: int | None, *, verbose: bool
) -> None:
    script = (
        "import sys\n"
        f"sys.path.insert(0, {str(_TOOLS)!r})\n"
        "from strict_subprocess import run_main\n"
        f"run_main(lambda: {code!r})\n"
    )
    completed = subprocess.run(
        (sys.executable, "-c", script),
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ, "AGENTS_VERBOSE": "1" if verbose else "0"},
    )
    assert completed.returncode == (code or 0)
    assert completed.stdout == ""
    if code:
        assert completed.stderr == f"FATAL -c: exit {code}\n"
    else:
        assert completed.stderr == ""


@pytest.mark.parametrize(
    ("argument", "expected_code"), [("--help", 0), ("--invalid", 2)]
)
@pytest.mark.parametrize("verbose", [False, True])
def test_argument_parser_preserves_help_and_error_exits(
    argument: str, expected_code: int, *, verbose: bool
) -> None:
    script = (
        "import sys\n"
        f"sys.path.insert(0, {str(_TOOLS)!r})\n"
        "from argparse import ArgumentParser\n"
        "from strict_subprocess import run_main\n"
        "run_main(lambda: ArgumentParser(prog='gate').parse_args())\n"
    )
    completed = subprocess.run(
        (sys.executable, "-c", script, argument),
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ, "AGENTS_VERBOSE": "1" if verbose else "0"},
    )
    assert completed.returncode == expected_code
    if expected_code:
        assert completed.stdout == ""
        assert "unrecognized arguments: --invalid" in completed.stderr
        assert completed.stderr.count("FATAL") == 1
        assert "FATAL -c: exit 2" in completed.stderr
        assert ("Traceback" in completed.stderr) == verbose
    else:
        assert "usage: gate" in completed.stdout
        assert completed.stderr == ""


@pytest.mark.parametrize(
    ("argument", "expected_code", "summary"),
    [
        ("None", 0, ""),
        ("0", 0, ""),
        ("2", 2, "exit 2"),
        ("''", 1, "exit 1: "),
        ("0.0", 1, "exit 1: 0.0"),
        ("'motivo'", 1, "exit 1: motivo"),
    ],
)
@pytest.mark.parametrize("verbose", [False, True])
def test_system_exit_preserves_native_status_without_duplicate_message(
    argument: str, expected_code: int, summary: str, *, verbose: bool
) -> None:
    script = (
        "import sys\n"
        f"sys.path.insert(0, {str(_TOOLS)!r})\n"
        "from strict_subprocess import run_main\n"
        f"def main():\n    raise SystemExit({argument})\n"
        "run_main(main)\n"
    )
    completed = subprocess.run(
        (sys.executable, "-c", script),
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ, "AGENTS_VERBOSE": "1" if verbose else "0"},
    )
    assert completed.returncode == expected_code
    assert completed.stdout == ""
    if expected_code:
        fatal = f"FATAL -c: {summary}\n"
        assert completed.stderr.count("FATAL") == 1
        if verbose:
            assert "Traceback" in completed.stderr
            assert completed.stderr.endswith(fatal)
        else:
            assert completed.stderr == fatal
    else:
        assert completed.stderr == ""
