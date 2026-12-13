"""The gate CLI boundary answers a failure with its cause and exit code.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from flext_infra import m, p, u

_TOOLS = Path(__file__).resolve().parents[1] / "tools"
_CHILD_FAILURE = 3
_GATE = (
    "import sys\n"
    f"sys.path.insert(0, {str(_TOOLS)!r})\n"
    "from pathlib import Path\n"
    "from strict_subprocess import capture_strict, run_main\n"
    "run_main(lambda: capture_strict(\n"
    "    (sys.executable, '-c', sys.argv[1]), Path('.'), 'falha'))\n"
)


def _run_script(
    script: str, arguments: tuple[str, ...], *, verbose: bool
) -> p.Cli.CommandOutput:
    environment = {**os.environ, "AGENTS_VERBOSE": "1" if verbose else "0"}
    return u.Cli.run(
        (sys.executable, "-c", script, *arguments),
        m.Cli.RunRequest(env=environment, inherit_environment=False, check=False),
    ).unwrap()


def _run(
    *, verbose: bool, child_script: str = f"raise SystemExit({_CHILD_FAILURE})"
) -> p.Cli.CommandOutput:
    return _run_script(_GATE, (child_script,), verbose=verbose)


def test_failure_prints_cause_and_keeps_exit_code() -> None:
    """Report the child failure once and preserve its exit status."""
    completed = _run(verbose=False)
    assert completed.exit_code == _CHILD_FAILURE
    assert completed.stderr.count("FATAL") == 1
    assert "exit 3:" in completed.stderr
    assert "Traceback" not in completed.stderr


def test_verbose_adds_traceback() -> None:
    """Include traceback details only in verbose diagnostics."""
    completed = _run(verbose=True)
    assert completed.exit_code == _CHILD_FAILURE
    assert completed.stderr.count("FATAL") == 1
    assert "Traceback" in completed.stderr


def test_warning_retains_captured_output_and_fails_without_traceback() -> None:
    """Fail on installer warnings while retaining both output streams."""
    completed = _run(
        verbose=False,
        child_script=(
            "import sys\n"
            "print('artifact install context')\n"
            "print('warning: installer diagnostic', file=sys.stderr)\n"
        ),
    )
    assert completed.exit_code == 1
    assert not completed.stdout
    assert completed.stderr.count("FATAL") == 1
    assert (
        "RuntimeError: subprocess emitted a forbidden warning: falha"
        in completed.stderr
    )
    assert "artifact install context" in completed.stderr
    assert "warning: installer diagnostic" in completed.stderr
    assert "Traceback" not in completed.stderr


def test_controlled_return_keeps_code_and_reports_failure_once(
    cli_return_code: int | None, *, cli_verbose: bool
) -> None:
    """Emit one failure diagnostic for a nonzero return and none on success."""
    script = (
        "import sys\n"
        f"sys.path.insert(0, {str(_TOOLS)!r})\n"
        "from strict_subprocess import run_main\n"
        f"run_main(lambda: {cli_return_code!r})\n"
    )
    completed = _run_script(script, (), verbose=cli_verbose)
    assert completed.exit_code == (cli_return_code or 0)
    assert not completed.stdout
    if cli_return_code:
        assert completed.stderr == f"FATAL -c: exit {cli_return_code}\n"
    else:
        assert not completed.stderr


def test_argument_parser_preserves_help_and_error_exits(
    cli_argument_case: tuple[str, int], *, cli_verbose: bool
) -> None:
    """Preserve native help output and parser diagnostics."""
    argument, expected_code = cli_argument_case
    script = (
        "import sys\n"
        f"sys.path.insert(0, {str(_TOOLS)!r})\n"
        "from argparse import ArgumentParser\n"
        "from strict_subprocess import run_main\n"
        "run_main(lambda: ArgumentParser(prog='gate').parse_args())\n"
    )
    completed = _run_script(script, (argument,), verbose=cli_verbose)
    assert completed.exit_code == expected_code
    if expected_code:
        assert not completed.stdout
        assert "unrecognized arguments: --invalid" in completed.stderr
        assert completed.stderr.count("FATAL") == 1
        assert "FATAL -c: exit 2" in completed.stderr
        assert ("Traceback" in completed.stderr) == cli_verbose
    else:
        assert "usage: gate" in completed.stdout
        assert not completed.stderr


def test_system_exit_preserves_native_status_without_duplicate_message(
    cli_system_exit_case: tuple[str, int, str], *, cli_verbose: bool
) -> None:
    """Propagate each SystemExit status and print its cause only once."""
    argument, expected_code, summary = cli_system_exit_case
    script = (
        "import sys\n"
        f"sys.path.insert(0, {str(_TOOLS)!r})\n"
        "from strict_subprocess import run_main\n"
        f"def main():\n    raise SystemExit({argument})\n"
        "run_main(main)\n"
    )
    completed = _run_script(script, (), verbose=cli_verbose)
    assert completed.exit_code == expected_code
    assert not completed.stdout
    if expected_code:
        fatal = f"FATAL -c: {summary}\n"
        assert completed.stderr.count("FATAL") == 1
        if cli_verbose:
            assert "Traceback" in completed.stderr
            assert completed.stderr.endswith(fatal)
        else:
            assert completed.stderr == fatal
    else:
        assert not completed.stderr
