"""The gate CLI boundary answers a failure with its cause and exit code.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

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
    assert "ERRO" in completed.stderr
    assert "exit 3:" in completed.stderr
    assert "Traceback" not in completed.stderr


def test_verbose_adds_traceback() -> None:
    completed = _run(verbose=True)
    assert completed.returncode == 3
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
    assert (
        "RuntimeError: subprocess emitted a forbidden warning: falha"
        in completed.stderr
    )
    assert "artifact install context" in completed.stderr
    assert "warning: installer diagnostic" in completed.stderr
    assert "Traceback" not in completed.stderr
