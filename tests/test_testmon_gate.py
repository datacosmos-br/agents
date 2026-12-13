"""Prove that native Testmon selection follows a changed catalog script.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

import pytest
from flext_tests import m, p, u

from agents_governance import GovernanceBundle

_CONSUMER = "tests/test_wip_beads.py"
_NODE = f"{_CONSUMER}::test_preflight_failure_precedes_inventory_and_writes"


def _run_consumer(root: Path, *, full: bool = False) -> p.Cli.CommandOutput:
    return u.Cli.run(
        (
            sys.executable,
            "-m",
            "pytest",
            "-c",
            "consumer.ini",
            "--disable-plugin-autoload",
            "-p",
            "timeout",
            "--timeout=2",
            "-p",
            "pytest-testmon",
            "--testmon",
            "--testmon-noselect" if full else "--testmon-forceselect",
            "--testmon-env",
            "bash-consumer",
            "--strict-config",
            "--strict-markers",
            "-W",
            "error",
            "-vv",
            _NODE,
        ),
        m.Cli.RunRequest(
            cwd=root,
            check=False,
            timeout=5,
            inherit_environment=False,
            env={
                "HOME": str(root.parent),
                "PATH": os.environ["PATH"],
                "COVERAGE_CORE": "ctrace",
                "TESTMON_MODE": "full" if full else "incremental",
                "TMPDIR": str(root.parent),
                "PY_COLORS": "0",
                "PYTHONNOUSERSITE": "1",
            },
        ),
    ).unwrap()


@pytest.mark.slow
def test_catalog_change_reselects_a_warm_bash_consumer(
    governance_bundle: GovernanceBundle, governance_source_fixture: Path
) -> None:
    """Run the real WIP consumer before and after a Bash-only edit."""
    root = governance_source_fixture
    (root / "tests").mkdir()
    for entry in ("tests/conftest.py", _CONSUMER):
        shutil.copyfile(governance_bundle.root / entry, root / entry)
    (root / "consumer.ini").write_text(
        "[pytest]\nmarkers = slow: slow-running tests\n", encoding="utf-8"
    )
    skill = next(item for item in governance_bundle.skills if item.name == "wip-beads")
    directory = root / skill.directory.relative_to(governance_bundle.root)
    resource = directory / "scripts/wip-beads.sh"
    original = resource.read_bytes()
    consumer = (root / _CONSUMER).read_bytes()

    seeded = _run_consumer(root)
    assert seeded.outcome.raw_return_code == pytest.ExitCode.OK, seeded.stderr
    assert f"{_NODE} PASSED" in seeded.stdout
    cache = root / ".testmondata"
    identity = cache.stat()

    reused = _run_consumer(root)
    assert reused.outcome.raw_return_code == pytest.ExitCode.OK, reused.stderr
    assert "1 deselected / 0 selected" in reused.stdout

    resource.write_bytes(b"#!/usr/bin/env bash\nexit 23\n")
    rejected = _run_consumer(root)
    assert rejected.outcome.raw_return_code == pytest.ExitCode.TESTS_FAILED
    assert f"{_NODE} FAILED" in rejected.stdout
    assert "assert 23 == 17" in rejected.stdout

    resource.write_bytes(original + b"\n")
    accepted = _run_consumer(root)
    assert accepted.outcome.raw_return_code == pytest.ExitCode.OK, accepted.stderr
    assert f"{_NODE} PASSED" in accepted.stdout
    complete = _run_consumer(root, full=True)
    assert complete.outcome.raw_return_code == pytest.ExitCode.OK, complete.stderr
    assert f"{_NODE} PASSED" in complete.stdout
    assert (root / _CONSUMER).read_bytes() == consumer
    assert os.path.samestat(identity, cache.stat())
