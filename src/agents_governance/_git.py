# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Read checkout metadata for synchronous and event-loop callers."""

from __future__ import annotations

from pathlib import Path

from agents_governance._process import run_process


def read_git(root: Path, *args: str) -> tuple[int, str, str]:
    """Read Git output and preserve the diagnostic and exit code.

    Returns:
        The native status, stdout and stderr for one read-only invocation.

    """
    return run_process("git", "-C", str(root), *args)


def checked_git(root: Path, *args: str) -> str:
    """Read required repository metadata.

    Returns:
        Git's output, preserving whitespace and record boundaries.

    Raises:
        ChildProcessError: Git failed to read the requested metadata.

    """
    status, stdout, stderr = read_git(root, *args)
    if status:
        msg = f"git {args[0]} failed for {root} with exit {status}: {stderr.strip()}"
        raise ChildProcessError(msg)
    return stdout


__all__ = ["checked_git", "read_git"]
