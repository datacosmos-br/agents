"""The gate CLI boundary answers a failure with its cause and exit code."""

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
    "    (sys.executable, '-c', 'raise SystemExit(3)'), Path('.'), 'falha'))\n"
)


def _run(*, verbose: bool) -> subprocess.CompletedProcess[str]:
    environment = {**os.environ, "AGENTS_VERBOSE": "1" if verbose else "0"}
    return subprocess.run(
        (sys.executable, "-c", _GATE),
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
