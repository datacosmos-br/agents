# Copyright 2026 Datacosmos — Marlon Costa <marlon.costa@datacosmos.com.br>
# SPDX-License-Identifier: MIT
"""Exercise native selection against a changing public Bash resource."""

from __future__ import annotations

import hashlib
import os
import shutil
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from time import monotonic

from agents_governance import GovernanceBundle


def test_catalog_change_reselects_a_warm_bash_consumer(
    governance_bundle: GovernanceBundle, governance_source_fixture: Path
) -> None:
    deadline = monotonic() + 20
    root = governance_source_fixture
    repository = Path(__file__).resolve().parents[1]
    tools = root / "tools"
    tools.mkdir()
    for name in ("testmon_gate.py", "testmon_pytest_plugin.py", "strict_subprocess.py"):
        shutil.copyfile(repository / "tools" / name, tools / name)

    skill = next(item for item in governance_bundle.skills if item.name == "wip-beads")
    resource = root / skill.directory.relative_to(governance_bundle.root) / "probe.sh"
    resource.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
    resource.chmod(next(item.mode for item in skill.resources if not item.executable))
    tests = root / "tests"
    tests.mkdir()
    consumer = tests / "test_catalog_consumer.py"
    consumer.write_text(
        (
            "import subprocess\n"
            "from pathlib import Path\n\n"
            "def test_published_resource():\n"
            "    root = Path(__file__).resolve().parents[1]\n"
            f"    resource = root / {resource.relative_to(root).as_posix()!r}\n"
            "    result = subprocess.run(\n"
            "        ('bash', str(resource)), check=False, timeout=2,\n"
            "        capture_output=True, text=True,\n"
            "    )\n"
            "    assert result.returncode == 0, result.stderr\n"
        ),
        encoding="utf-8",
    )
    consumer_bytes = consumer.read_bytes()
    environment = {name: os.environ[name] for name in ("PATH", "COVERAGE_CORE")}
    for name in (
        "HOME",
        "XDG_CONFIG_HOME",
        "XDG_DATA_HOME",
        "XDG_STATE_HOME",
        "XDG_CACHE_HOME",
        "XDG_RUNTIME_DIR",
    ):
        directory = root.parent / name.lower()
        directory.mkdir(mode=0o700)
        environment[name] = str(directory)
    environment.update(PY_COLORS="0", PYTHONNOUSERSITE="1")

    def run(mode: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            (sys.executable, str(tools / "testmon_gate.py")),
            cwd=root,
            env={**environment, "TESTMON_MODE": mode},
            check=False,
            capture_output=True,
            text=True,
            timeout=deadline - monotonic(),
        )

    seeded = run("incremental")
    assert seeded.returncode == 0, seeded.stdout + seeded.stderr
    assert "cache=seeded" in seeded.stdout
    assert "executed=1 deselected=0 total=1" in seeded.stdout
    datafile = root / ".testmondata"
    identity = (datafile.stat().st_dev, datafile.stat().st_ino)

    reused = run("incremental")
    assert reused.returncode == 0, reused.stdout + reused.stderr
    assert "cache=reused" in reused.stdout
    assert "executed=0 deselected=1 total=1" in reused.stdout

    resource.write_text("#!/usr/bin/env bash\nexit 17\n", encoding="utf-8")
    rejected = run("incremental")
    assert rejected.returncode != 0
    assert "test_catalog_consumer.py::test_published_resource FAILED" in rejected.stdout
    assert "assert 17 == 0" in rejected.stdout
    assert "integrity=ok" not in rejected.stdout
    assert consumer.read_bytes() == consumer_bytes

    repaired = run("repair")
    assert repaired.returncode == 0, repaired.stdout + repaired.stderr
    assert "TESTMON repair cache=present" in repaired.stdout
    resource.write_text("#!/usr/bin/env bash\nprintf ''\n", encoding="utf-8")
    accepted = run("incremental")
    assert accepted.returncode == 0, accepted.stdout + accepted.stderr
    assert "cache=reused" in accepted.stdout
    assert "executed=1 deselected=0 total=1" in accepted.stdout
    assert (datafile.stat().st_dev, datafile.stat().st_ino) == identity
    with closing(
        sqlite3.connect(f"{datafile.as_uri()}?mode=ro&immutable=1", uri=True)
    ) as database:
        history = database.execute(
            "SELECT environment.id, environment_name, file.path || test.name, failed "
            "FROM test JOIN environment ON environment.id = test.environment_id "
            "JOIN file ON file.id = test.file_id AND file.environment_id = environment.id "
            "ORDER BY environment.id"
        ).fetchall()
    assert len({row[1] for row in history}) == 3
    assert {row[2] for row in history} == {
        "tests/test_catalog_consumer.py::test_published_resource"
    }
    assert tuple(row[3] for row in history) == (0, 1, 0)
    assert f"environment={history[-1][1]} exec_id={history[-1][0]}" in accepted.stdout

    stored = hashlib.sha256(datafile.read_bytes()).hexdigest()
    complete = run("full")
    assert complete.returncode == 0, complete.stdout + complete.stderr
    assert (
        "mode=full testmon=off collected=1 executed=1 deselected=0" in complete.stdout
    )
    assert hashlib.sha256(datafile.read_bytes()).hexdigest() == stored
    assert (datafile.stat().st_dev, datafile.stat().st_ino) == identity
