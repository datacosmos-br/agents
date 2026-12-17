"""Execute one causal subprocess and reject warning or empty evidence.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import asyncio
import fcntl
import os
import re
import shlex
import sys
import traceback
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import monotonic, perf_counter, sleep
from typing import IO, NoReturn

_WARNING = re.compile(r"\bwarn(?:ing)?\b", re.IGNORECASE)

# One third of the 1800s ai-hub `wip_check_timeout_seconds` deadline, which also
# covers the gate run itself, so the clear error below fires well before the host
# kills the check, leaving the remainder for the gate once the lock is won.
LOCK_WAIT_SECONDS = 600.0
_LOCK_POLL_SECONDS = 1.0


class CommandError(RuntimeError):
    """Retain both output streams and the failing command's native status."""

    def __init__(
        self, cmd: tuple[str, ...], returncode: int, streams: tuple[str, str]
    ) -> None:
        """Record the command and its captured output for ordered publication."""
        super().__init__(f"exit {returncode}: {shlex.join(cmd)}")
        self.cmd = cmd
        self.returncode = returncode
        self.stdout, self.stderr = streams


async def _capture(
    command: tuple[str, ...], cwd: Path, environment: dict[str, str] | None
) -> tuple[str, str]:
    child = await asyncio.create_subprocess_exec(
        *command,
        cwd=cwd,
        env=environment,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout, stderr = await child.communicate()
    except BaseException:
        if child.returncode is None:
            child.kill()
        await child.wait()
        raise
    status = await child.wait()
    streams = (_text(stdout), _text(stderr))
    if status:
        raise CommandError(command, status, streams)
    return streams


def _text(stream: bytes) -> str:
    return stream.decode().replace("\r\n", "\n").replace("\r", "\n")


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
    propagates as a ``CommandError``; empty or warning-bearing
    output raises ``RuntimeError``, retaining captured output for warning failures.

    Returns:
        The exact stdout and stderr streams of the command.

    Raises:
        RuntimeError: The output is empty or contains a warning.

    """
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None
    if loop is None:
        stdout, stderr = asyncio.run(_capture(command, cwd, environment))
    else:
        with ThreadPoolExecutor(max_workers=1) as pool:
            task = _capture(command, cwd, environment)
            stdout, stderr = pool.submit(asyncio.run, task).result()
    output = f"{stdout}\n{stderr}"
    if not output.strip():
        msg = f"subprocess produced no evidence: {label}"
        raise RuntimeError(msg)
    if _WARNING.search(output):
        msg = f"subprocess emitted a forbidden warning: {label}\n{output}"
        raise RuntimeError(msg)
    return stdout, stderr


def _write_line(text: str) -> None:
    sys.stdout.write(f"{text}\n")
    sys.stdout.flush()


def _forward(stdout: str, stderr: str) -> None:
    sys.stdout.write(stdout)
    sys.stdout.flush()
    sys.stderr.write(stderr)
    sys.stderr.flush()


def publish(header: str, stdout: str, stderr: str) -> None:
    """Forward one command's exact evidence to the console."""
    _write_line(header)
    _forward(stdout, stderr)


def run_strict(
    command: tuple[str, ...],
    cwd: Path,
    label: str,
    environment: dict[str, str] | None = None,
    *,
    timing: bool = False,
) -> str:
    """Forward exact output and reject nonzero, empty or warning evidence.

    Returns:
        Both captured streams separated by one newline.

    Raises:
        CommandError: The command exited unsuccessfully.

    """
    started = perf_counter()
    header = describe(command, cwd, label)
    _write_line(header)
    if timing:
        _write_line(f"COMMAND start {label}: monotonic={started:.6f}")
    try:
        try:
            stdout, stderr = capture_strict(command, cwd, label, environment)
        except CommandError as failure:
            _forward(failure.stdout, failure.stderr)
            raise
        _forward(stdout, stderr)
        return f"{stdout}\n{stderr}"
    finally:
        if timing:
            primary = sys.exception()
            try:
                _write_line(
                    f"COMMAND elapsed {label}: {perf_counter() - started:.6f}s",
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

    Raises:
        SystemExit: Exit with the command or gate status.

    """
    program = Path(sys.argv[0]).stem
    try:
        code = main()
    except CommandError as failure:
        _report(program, str(failure), failure)
        raise SystemExit(failure.returncode) from None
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
    except Exception as failure:
        _report(program, f"{type(failure).__name__}: {failure}", failure)
        raise SystemExit(1) from failure
    if code:
        _report(program, f"exit {code}")
    raise SystemExit(code or 0)


def _report(program: str, cause: str, failure: BaseException | None = None) -> None:
    """Print the failure line, and the traceback only in verbose mode."""
    if failure is not None and os.environ.get("AGENTS_VERBOSE") == "1":
        traceback.print_exception(failure)
    sys.stderr.write(f"FATAL {program}: {cause}\n")
    sys.stderr.flush()


__all__ = (
    "CommandError",
    "capture_strict",
    "describe",
    "publish",
    "run_main",
    "run_strict",
)


def _holder(lock: IO[bytes]) -> str:
    """Return the holder identity recorded in the lock file, or ``unknown``."""
    lock.seek(0)
    return lock.read().decode(errors="replace").strip() or "unknown"


def acquire_lock(lock: IO[bytes], lock_path: Path) -> None:
    """Wait for the exclusive gate lock held by a concurrent run.

    The winner records its pid and working directory in the lock file so a
    waiting run can name who holds it.

    Raises:
        TimeoutError: The other run held the lock past ``LOCK_WAIT_SECONDS``.

    """
    deadline = monotonic() + LOCK_WAIT_SECONDS
    announced = False
    while True:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            if monotonic() >= deadline:
                msg = (
                    f"{lock_path} still held by {_holder(lock)} after "
                    f"{LOCK_WAIT_SECONDS:.0f}s; retry when it finishes"
                )
                raise TimeoutError(msg) from None
            if not announced:
                sys.stderr.write(
                    f"waiting for gate lock {lock_path} held by {_holder(lock)}\n"
                )
                sys.stderr.flush()
                announced = True
            sleep(_LOCK_POLL_SECONDS)
        else:
            lock.truncate(0)
            lock.write(f"pid {os.getpid()} ({Path.cwd()})".encode())
            lock.flush()
            return
