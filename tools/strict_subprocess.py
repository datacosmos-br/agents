"""Execute one causal subprocess and reject warning or empty evidence.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import re
import shlex
import subprocess
import sys
import traceback
from collections.abc import Callable
from pathlib import Path
from time import perf_counter
from typing import NoReturn

_WARNING = re.compile(r"\bwarn(?:ing)?\b", re.IGNORECASE)


def describe(command: tuple[str, ...], cwd: Path, label: str) -> str:
    """Return the evidence header naming label, working directory and argv."""
    return f"{label}\ncwd: {cwd}\ncommand: {shlex.join(command)}"


def capture_strict(
    command: tuple[str, ...],
    cwd: Path,
    label: str,
    environment: dict[str, str] | None = None,
) -> tuple[str, str]:
    """Run one subprocess and return ``(stdout, stderr)``; raise on bad evidence.

    Performs no console I/O, so callers that run several commands concurrently
    can publish each command's evidence in a deterministic order. Nonzero exit
    propagates as the native ``CalledProcessError``; empty or warning-bearing
    output raises ``RuntimeError``, retaining captured output for warning failures.
    """
    completed = subprocess.run(
        command,
        cwd=cwd,
        env=environment,
        check=False,
        capture_output=True,
        text=True,
    )
    completed.check_returncode()
    output = f"{completed.stdout}\n{completed.stderr}"
    if not output.strip():
        msg = f"subprocess produced no evidence: {label}"
        raise RuntimeError(msg)
    if _WARNING.search(output):
        msg = f"subprocess emitted a forbidden warning: {label}\n{output}"
        raise RuntimeError(msg)
    return completed.stdout, completed.stderr


def publish(header: str, stdout: str, stderr: str) -> None:
    """Forward one command's exact evidence to the console."""
    print(header, flush=True)
    sys.stdout.write(stdout)
    sys.stdout.flush()
    sys.stderr.write(stderr)
    sys.stderr.flush()


def run_strict(
    command: tuple[str, ...],
    cwd: Path,
    label: str,
    environment: dict[str, str] | None = None,
    *,
    timing: bool = False,
) -> str:
    """Forward exact output and raise on nonzero, empty, or warning evidence."""
    started = perf_counter()
    header = describe(command, cwd, label)
    print(header, flush=True)
    if timing:
        print(f"COMMAND start {label}: monotonic={started:.6f}", flush=True)
    try:
        try:
            stdout, stderr = capture_strict(command, cwd, label, environment)
        except subprocess.CalledProcessError as failure:
            sys.stdout.write(failure.stdout or "")
            sys.stdout.flush()
            sys.stderr.write(failure.stderr or "")
            sys.stderr.flush()
            raise
        sys.stdout.write(stdout)
        sys.stdout.flush()
        sys.stderr.write(stderr)
        sys.stderr.flush()
        return f"{stdout}\n{stderr}"
    finally:
        if timing:
            primary = sys.exception()
            try:
                print(
                    f"COMMAND elapsed {label}: {perf_counter() - started:.6f}s",
                    flush=True,
                )
            except BaseException as diagnostic_failure:
                if primary is None:
                    raise
                primary.add_note(
                    f"command timing output failed: {diagnostic_failure!r}"
                )


def run_main(main: Callable[[], int | None]) -> NoReturn:
    """Run one gate entry point as the CLI boundary that answers correctly.

    A failure is reported as one ``FATAL`` line naming its cause. Controlled
    nonzero exits keep their code. Exceptions keep the failing command's code
    (1 otherwise). The traceback reaches the screen only with ``AGENTS_VERBOSE=1``.
    """
    program = Path(sys.argv[0]).stem
    try:
        code = main()
    except subprocess.CalledProcessError as failure:
        argv = (
            failure.cmd
            if isinstance(failure.cmd, str)
            else shlex.join(str(part) for part in failure.cmd)
        )
        _report(program, f"exit {failure.returncode}: {argv}", failure)
        raise SystemExit(failure.returncode or 1) from None
    except SystemExit as failure:
        exit_code = failure.code
        if exit_code is None:
            raise
        if isinstance(exit_code, int):
            if exit_code:
                _report(program, f"exit {exit_code}", failure)
            raise
        _report(program, f"exit 1: {exit_code}", failure)
        raise SystemExit(1) from None
    except Exception as failure:  # ruff: ignore[blind-except] - the CLI boundary owns every failure
        _report(program, f"{type(failure).__name__}: {failure}", failure)
        raise SystemExit(1) from None
    if code:
        _report(program, f"exit {code}")
    raise SystemExit(code or 0)


def _report(program: str, cause: str, failure: BaseException | None = None) -> None:
    """Print the failure line, and the traceback only in verbose mode."""
    if failure is not None and os.environ.get("AGENTS_VERBOSE") == "1":
        traceback.print_exception(failure)
    print(f"FATAL {program}: {cause}", file=sys.stderr, flush=True)


__all__ = ("capture_strict", "describe", "publish", "run_main", "run_strict")
