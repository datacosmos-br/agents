# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Run the complete Waza proof under one strict external lock."""

from __future__ import annotations

import fcntl
import os
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter
from typing import TYPE_CHECKING

if TYPE_CHECKING or __package__:
    from tools.strict_subprocess import (
        CommandError,
        capture_strict,
        describe,
        publish,
        run_main,
        run_strict,
    )
else:
    from strict_subprocess import (
        CommandError,
        capture_strict,
        describe,
        publish,
        run_main,
        run_strict,
    )

_WAZA = ("mise", "exec", "--", "waza")


def _run(
    command: tuple[str, ...],
    cwd: Path,
    label: str,
    environment: dict[str, str] | None = None,
) -> str:
    return run_strict(command, cwd, f"WAZA {label}", environment)


def _state_root(repository: Path) -> Path:
    configured = os.environ.get("WAZA_STATE_ROOT")
    if configured is None:
        msg = "WAZA_STATE_ROOT is required"
        raise ValueError(msg)
    raw = Path(configured)
    if not raw.is_absolute() or raw.is_relative_to(repository):
        msg = "WAZA_STATE_ROOT must be an absolute external path"
        raise ValueError(msg)
    if raw.name != "waza" or raw.parent.name != "agents-governance":
        msg = f"refusing unexpected Waza state root: {raw}"
        raise ValueError(msg)
    for ancestor in (raw, *raw.parents):
        if ancestor.exists() and ancestor.is_symlink():
            msg = f"Waza state ancestry must be physical: {ancestor}"
            raise ValueError(msg)
    raw.mkdir(mode=0o700, parents=True, exist_ok=True)
    return raw.resolve()


_WAZA_MINIMUM_VERSION = (0, 38, 7)


def _spec_command(skill: Path, evaluation: Path) -> tuple[str, ...]:
    return (
        *_WAZA,
        "spec",
        "verify",
        "--skill",
        str(skill),
        "--eval",
        str(evaluation),
        "--threshold",
        "1",
        "--fail",
        "--format",
        "human",
        "--no-update-check",
    )


def _verify_suites(
    repository: Path, projection: Path, evaluations: tuple[Path, ...]
) -> int:
    """Verify every projected suite concurrently; publish evidence in order.

    Each ``waza spec verify`` reads only the immutable projection, so the
    suites are independent: a bounded pool runs them in parallel to keep the
    gate inside its budget, while evidence is published in the sorted suite
    order and the first failure escapes as its native exception with the
    suite's own stdout/stderr forwarded first.

    Returns:
        The number of verified suites.

    Raises:
        ValueError: A suite has no unique skill owner.
        CommandError: A verification command failed.

    """
    owners_by_name: dict[str, list[Path]] = defaultdict(list)
    for path in (projection / "skills").rglob("SKILL.md"):
        owners_by_name[path.parent.name].append(path.parent)
    jobs: list[tuple[str, tuple[str, ...]]] = []
    for evaluation in evaluations:
        name = evaluation.parent.name
        owners = owners_by_name[name]
        if len(owners) != 1:
            msg = f"projected skill owner is not unique: {name}"
            raise ValueError(msg)
        jobs.append((name, _spec_command(owners[0], evaluation)))
    workers = max(1, min(len(jobs), os.cpu_count() or 1))
    verified = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [
            pool.submit(capture_strict, command, repository, f"WAZA spec {name}")
            for name, command in jobs
        ]
        for (name, command), future in zip(jobs, futures, strict=True):
            header = describe(command, repository, f"WAZA spec {name}")
            try:
                stdout, stderr = future.result()
            except CommandError as failure:
                for pending in futures:
                    pending.cancel()
                publish(header, failure.stdout, failure.stderr)
                raise
            except BaseException:
                for pending in futures:
                    pending.cancel()
                publish(header, "", "")
                raise
            publish(header, stdout, stderr)
            verified += 1
    return verified


def _verify(repository: Path, projection: Path) -> None:
    version = _run((*_WAZA, "--version"), repository, "version")
    # The toolchain owner (.mise.toml) selects the release; the gate proves a
    # compatible floor so newer toolchain selections never break this gate.
    digits = tuple(
        int(part)
        for part in version
        .strip()
        .removeprefix("waza version ")
        .split(".")[: len(_WAZA_MINIMUM_VERSION)]
        if part.isdigit()
    )
    if len(digits) != len(_WAZA_MINIMUM_VERSION) or digits < _WAZA_MINIMUM_VERSION:
        msg = f"waza below declared floor {_WAZA_MINIMUM_VERSION}: {version.strip()!r}"
        raise ValueError(msg)
    environment = dict(os.environ)
    environment["WAZA_PROJECTION_ROOT"] = str(projection)
    _run(
        (sys.executable, "tools/render_waza_projection.py"),
        repository,
        "projection fixed point",
        environment,
    )
    _run(
        (
            *_WAZA,
            "tokens",
            "check",
            str(projection / "skills"),
            "--strict",
            "--no-update-check",
        ),
        repository,
        "projected skill token budgets",
    )
    for surface in (repository / "rules", repository / "commands"):
        _run(
            (*_WAZA, "tokens", "check", str(surface), "--strict", "--no-update-check"),
            repository,
            f"{surface.name} token budgets",
        )
    evaluations = tuple(sorted((projection / "evals").glob("*/eval.yaml")))
    if not evaluations:
        msg = "Waza projection contains no evaluation suites"
        raise ValueError(msg)
    verified = _verify_suites(repository, projection, evaluations)
    if verified != len(evaluations):
        msg = f"Waza verified {verified} suites, expected {len(evaluations)}"
        raise RuntimeError(msg)
    sys.stdout.write(f"WAZA spec verification: {verified} suites\n")
    sys.stdout.flush()


def main() -> None:
    """Lock the Waza state and verify all suites in an isolated projection.

    Raises:
        ValueError: The lock is not a physical file.

    """
    started = perf_counter()
    repository = Path(__file__).resolve().parents[1]
    state = _state_root(repository)
    lock_path = state / "waza.lock"
    if lock_path.is_symlink() or (lock_path.exists() and not lock_path.is_file()):
        msg = f"Waza lock must be a physical file: {lock_path}"
        raise ValueError(msg)
    with lock_path.open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with tempfile.TemporaryDirectory(prefix="gate-", dir=state) as temporary:
            _verify(repository, Path(temporary) / "waza-projection")
    sys.stdout.write(
        f"WAZA wall time including child processes: {perf_counter() - started:.3f}s\n"
    )


if __name__ == "__main__":
    run_main(main)
