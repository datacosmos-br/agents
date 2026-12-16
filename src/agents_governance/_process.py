# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Run one external command without a shell and preserve its three streams."""

from __future__ import annotations

import asyncio
import os
from concurrent.futures import ThreadPoolExecutor


async def _read(args: tuple[str, ...]) -> tuple[int, str, str]:
    child = await asyncio.create_subprocess_exec(
        *args,
        env={**os.environ, "LC_ALL": "C"},
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await child.communicate()
    return await child.wait(), stdout.decode(), stderr.decode()


def run_process(*args: str) -> tuple[int, str, str]:
    """Run one command and return its native status, stdout and stderr.

    Returns:
        The native status and both decoded streams.

    """
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None
    if loop is None:
        return asyncio.run(_read(args))
    # Callers can be synchronous inside an async provider; the nested loop
    # would raise on this thread, so it runs in one worker thread.
    with ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(asyncio.run, _read(args)).result()


__all__ = ["run_process"]
