# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Read checkout metadata for synchronous and event-loop callers."""

from __future__ import annotations

import asyncio
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


async def _read(root: Path, args: tuple[str, ...]) -> tuple[int, str, str]:
    child = await asyncio.create_subprocess_exec(
        "git",
        "-C",
        str(root),
        *args,
        env={**os.environ, "LC_ALL": "C"},
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await child.communicate()
    return await child.wait(), stdout.decode(), stderr.decode()


def read_git(root: Path, *args: str) -> tuple[int, str, str]:
    """Read Git output and preserve the diagnostic and exit code.

    Returns:
        The native status, stdout and stderr for one read-only invocation.

    """
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None
    if loop is None:
        return asyncio.run(_read(root, args))
    # Bundle loading is synchronous even when called from an async provider.
    # A nested event loop on the current thread would raise before running Git.
    with ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(asyncio.run, _read(root, args)).result()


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
