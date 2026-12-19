"""The gate lock waits for a concurrent run, names its holder and times out.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import fcntl
import os
from pathlib import Path
from typing import IO

import pytest

from agents_governance.gates import artifact_gate, strict_subprocess, waza_gate
from agents_governance.gates.strict_subprocess import acquire_lock

# Lock waits are deliberate real-time proofs, so they carry the declared slow
# budget instead of the ordinary timeout.
pytestmark = [pytest.mark.slow]

_POLLS_BEFORE_RELEASE = 2


def _no_sleep(seconds: float) -> None:
    """Skip the poll delay so contended paths run fast."""
    assert seconds >= 0


def _hold(path: Path) -> IO[bytes]:
    """Open a second file description and take the exclusive lock on it.

    Returns:
        The holder, to be closed to release the lock.

    """
    holder = path.open("a+b")
    fcntl.flock(holder, fcntl.LOCK_EX)
    holder.truncate(0)
    holder.write(b"pid 4242 (/other/lane)")
    holder.flush()
    return holder


def test_immediate_acquisition_records_holder(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A free lock is taken without waiting and records pid and cwd."""
    path = tmp_path / "gate.lock"
    with path.open("a+b") as lock:
        acquire_lock(lock, path)
    assert path.read_text() == f"pid {os.getpid()} ({Path.cwd()})"
    assert not capsys.readouterr().err


def test_acquires_after_holder_releases(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A contended lock is announced once, naming the holder, then acquired."""
    path = tmp_path / "gate.lock"
    holder = _hold(path)
    polls: list[float] = []

    def release_on_second_poll(seconds: float) -> None:
        polls.append(seconds)
        if len(polls) == _POLLS_BEFORE_RELEASE:
            holder.close()

    monkeypatch.setattr(strict_subprocess, "sleep", release_on_second_poll)
    with path.open("a+b") as lock:
        acquire_lock(lock, path)
    assert len(polls) == _POLLS_BEFORE_RELEASE
    err = capsys.readouterr().err
    assert err.count("waiting for gate lock") == 1
    assert f"{path} held by pid 4242 (/other/lane)" in err


def test_times_out_when_holder_keeps_lock(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The wait is bounded and the error names the holder."""
    path = tmp_path / "gate.lock"
    holder = _hold(path)
    monkeypatch.setattr(strict_subprocess, "LOCK_WAIT_SECONDS", 0.05)
    monkeypatch.setattr(strict_subprocess, "sleep", _no_sleep)
    try:
        with (
            path.open("a+b") as lock,
            pytest.raises(TimeoutError, match=r"held by pid 4242 \(/other/lane\)"),
        ):
            acquire_lock(lock, path)
    finally:
        holder.close()


def test_waza_gate_main_times_out_on_held_lock(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The Waza gate surfaces the lock timeout instead of running the suites."""
    state = tmp_path / "agents-governance" / "waza"
    state.mkdir(parents=True)
    holder = _hold(state / "waza.lock")
    monkeypatch.setenv("WAZA_STATE_ROOT", str(state))
    monkeypatch.setattr(strict_subprocess, "LOCK_WAIT_SECONDS", 0.05)
    monkeypatch.setattr(strict_subprocess, "sleep", _no_sleep)
    try:
        with pytest.raises(TimeoutError, match="still held"):
            waza_gate.main()
    finally:
        holder.close()


def test_artifact_gate_main_times_out_on_held_lock(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The artifact gate surfaces the lock timeout instead of running the mode."""
    state = tmp_path / "artifact-state"
    state.mkdir()
    holder = _hold(state / "artifacts.lock")
    monkeypatch.setenv("ARTIFACT_MODE", "validate")
    monkeypatch.setenv("ARTIFACT_STATE_ROOT", str(state))
    monkeypatch.delenv("ARTIFACT_PROFILE", raising=False)
    monkeypatch.setattr(strict_subprocess, "LOCK_WAIT_SECONDS", 0.05)
    monkeypatch.setattr(strict_subprocess, "sleep", _no_sleep)
    try:
        with pytest.raises(TimeoutError, match="still held"):
            artifact_gate.main()
    finally:
        holder.close()
