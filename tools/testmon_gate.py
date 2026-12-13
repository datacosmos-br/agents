"""Run the root test verbs with strict cache and outcome accounting.

``incremental`` (``make test``) runs pytest-testmon selection against the database
testmon places at its own default location (``.testmondata`` at the pytest rootdir);
nothing forces it elsewhere. ``full`` (``make test-full``) runs every test without
loading pytest-testmon or resolving/leasing its database. Every mode retains the
root Make deadline. ``repair`` checkpoints the persistent incremental database.
"""

from __future__ import annotations

import fcntl
import hashlib
import importlib
import json
import os
import sqlite3
import sys
import tempfile
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from strict_subprocess import run_strict

from agents_governance import GovernanceBundle, catalog_resources

_DATABASE_TABLES = frozenset({"environment", "file", "fp", "metadata", "test"})
_SIDECAR_SUFFIXES = ("-journal", "-shm", "-wal")


def _testmon_data_version() -> int:
    module = importlib.import_module("testmon.db")
    value: object = getattr(module, "DATA_VERSION", None)
    if type(value) is not int:
        raise TypeError("testmon.db.DATA_VERSION must be an integer")
    return value


def _testmon_datafile(repository: Path) -> Path:
    """Derive the database testmon writes when nothing overrides its location."""

    if "TESTMON_DATAFILE" in os.environ:
        raise ValueError(
            "TESTMON_DATAFILE must be unset: testmon uses its default database"
        )
    module = importlib.import_module("testmon.testmon_core")
    value: object = getattr(module, "DB_FILENAME", None)
    if type(value) is not str or not value or Path(value).name != value:
        raise TypeError("testmon.testmon_core.DB_FILENAME must be a bare file name")
    return repository / value


@dataclass(frozen=True)
class DatabaseState:
    """One validated physical snapshot of the testmon database."""

    device: int
    inode: int
    tests: frozenset[str]
    executions: int
    failures: int
    missing_durations: int
    dependency_edges: int
    environment_id: int | None


@dataclass(frozen=True)
class PytestAudit:
    """One validated accounting report emitted by the pytest child."""

    collected: frozenset[str]
    executed: frozenset[str]
    deselected: frozenset[str]
    warnings: int
    skips: int
    xfails: int
    environment: tuple[str, int] | None


def _catalog_environment(repository: Path) -> str:
    """Identify the public catalog, without enrolling private SDK configuration."""
    resources = catalog_resources(GovernanceBundle.load(repository))
    identities = tuple(
        (resource.relative_path, resource.mode, resource.sha256)
        for resource in resources
    )
    return hashlib.sha256(
        json.dumps(identities, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def _stored_schema(path: Path) -> int:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"testmon database must be a physical file: {path}")
    with closing(
        sqlite3.connect(f"{path.as_uri()}?mode=ro&immutable=1", uri=True)
    ) as connection:
        return cast(int, connection.execute("PRAGMA user_version").fetchone()[0])


def _database_state(path: Path, environment: tuple[str, int] | None) -> DatabaseState:
    metadata = path.lstat()
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"testmon database must be a physical file: {path}")
    with closing(
        sqlite3.connect(f"{path.as_uri()}?mode=ro&immutable=1", uri=True)
    ) as connection:
        quick = tuple(row[0] for row in connection.execute("PRAGMA quick_check"))
        if quick != ("ok",):
            raise ValueError(f"testmon quick_check failed: {quick}")
        foreign_keys = tuple(connection.execute("PRAGMA foreign_key_check"))
        if foreign_keys:
            raise ValueError(f"testmon foreign_key_check failed: {foreign_keys[0]}")
        version = connection.execute("PRAGMA user_version").fetchone()
        expected_version = _testmon_data_version()
        if version != (expected_version,):
            raise ValueError(
                f"testmon schema {version[0] if version else None} "
                f"!= {expected_version}"
            )
        tables = frozenset(
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        )
        if not _DATABASE_TABLES <= tables:
            raise ValueError(
                f"testmon database tables missing: {sorted(_DATABASE_TABLES - tables)}"
                f" (present: {sorted(tables)})"
            )
        environment_id = environment[1] if environment is not None else None
        parameters = () if environment_id is None else (environment_id,)
        condition = "" if environment_id is None else " WHERE f.environment_id = ?"
        if environment is not None:
            observed = connection.execute(
                "SELECT environment_name FROM environment WHERE id = ?", parameters
            ).fetchone()
            if observed != (environment[0],):
                raise ValueError(
                    "testmon database environment differs from pytest receipt"
                )
        rows = tuple(
            connection.execute(
                "SELECT f.path || t.name, t.failed, t.duration, t.environment_id, t.deps "
                "FROM test t LEFT JOIN file f ON f.id = t.file_id "
                "AND f.environment_id = t.environment_id"
                + ("" if environment_id is None else " WHERE t.environment_id = ?"),
                parameters,
            )
        )
        tests = frozenset(str(row[0]) for row in rows)
        if len({(row[3], row[0]) for row in rows}) != len(rows):
            raise ValueError("testmon database contains duplicate test executions")
        fingerprints = set(
            connection.execute(
                "SELECT f.environment_id, fp.id FROM fp JOIN file f ON f.id = fp.file_id"
                + condition,
                parameters,
            )
        )
        db = importlib.import_module("testmon.db")
        edges = 0
        for name, _, _, owner, deps in rows:
            if name is None:
                raise ValueError("testmon database contains a test without its file")
            if deps is None:
                continue
            ids = db.blob_ints(deps, db.DEPS_ARRAY_TYPE)
            if any((owner, value) not in fingerprints for value in ids):
                raise ValueError(f"testmon database has an unknown dependency: {name}")
            edges += len(ids)
    return DatabaseState(
        metadata.st_dev,
        metadata.st_ino,
        tests,
        len(rows),
        sum(int(row[1]) for row in rows),
        sum(row[2] is None for row in rows),
        edges,
        environment_id,
    )


def _validate_sidecars(path: Path) -> None:
    """Checkpoint a live WAL, then sweep only genuine orphan sidecars.

    testmon runs SQLite in WAL mode, so a ``-wal`` file can hold committed
    pages an immutable read never sees; unlinking it first would discard
    them. A present WAL is checkpointed into the database with the same
    native operation ``_repair`` uses, and only the sidecars that remain
    are orphans.

    Raises:
        ValueError: If a sidecar is not a physical file.
        RuntimeError: If the native checkpoint cannot complete.

    """
    wal = Path(f"{path}-wal")
    if path.exists() and (wal.exists() or wal.is_symlink()):
        if wal.is_symlink() or not wal.is_file():
            raise ValueError(f"testmon SQLite sidecar must be physical: {wal}")
        with closing(sqlite3.connect(path, timeout=0)) as connection:
            checkpoint = connection.execute(
                "PRAGMA wal_checkpoint(TRUNCATE)"
            ).fetchone()
        # busy is the first column; log/checkpointed are -1 when the database
        # is no longer in WAL mode, which leaves the stale sidecar to the sweep.
        if checkpoint[0] != 0:
            raise RuntimeError(f"testmon WAL checkpoint failed: {checkpoint}")
    for suffix in _SIDECAR_SUFFIXES:
        sidecar = Path(f"{path}{suffix}")
        if sidecar.exists() or sidecar.is_symlink():
            print(f"TESTMON orphan sidecar swept: {sidecar}", flush=True)
            sidecar.unlink()


def _audit_report(path: Path) -> PytestAudit:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"pytest did not emit a physical audit report: {path}")
    raw: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or not all(isinstance(key, str) for key in raw):
        raise TypeError("pytest audit report must be a string-keyed mapping")
    report = cast(dict[str, object], raw)
    expected = frozenset(
        {
            "collected",
            "deselected",
            "environment",
            "exec_id",
            "executed",
            "skips",
            "warnings",
            "xfails",
        }
    )
    if frozenset(report) != expected:
        raise ValueError("pytest audit report fields are not canonical")
    name = report["environment"]
    execution_id = report["exec_id"]
    environment: tuple[str, int] | None
    if name is None and execution_id is None:
        environment = None
    elif type(name) is str and name and type(execution_id) is int and execution_id > 0:
        environment = (name, execution_id)
    else:
        raise TypeError("pytest audit must name a valid testmon environment or none")

    def nodeids(field: str) -> frozenset[str]:
        value = report[field]
        if not isinstance(value, list) or not all(
            isinstance(item, str) and item for item in value
        ):
            raise TypeError(f"pytest audit {field} must contain nodeid strings")
        values = cast(list[str], value)
        if len(values) != len(set(values)):
            raise ValueError(f"pytest audit {field} contains duplicate nodeids")
        return frozenset(values)

    def count(field: str) -> int:
        value = report[field]
        if type(value) is not int or value < 0:
            raise TypeError(f"pytest audit {field} must be a non-negative integer")
        return value

    return PytestAudit(
        collected=nodeids("collected"),
        executed=nodeids("executed"),
        deselected=nodeids("deselected"),
        warnings=count("warnings"),
        skips=count("skips"),
        xfails=count("xfails"),
        environment=environment,
    )


def _pytest(mode: str, repository: Path, environment_name: str | None) -> PytestAudit:
    testmon_arguments: tuple[str, ...] = ("-p", "no:pytest-testmon")
    if mode == "incremental":
        if environment_name is None:
            raise ValueError("incremental tests require the public catalog identity")
        testmon_arguments = ("--testmon", "--testmon-env", environment_name)
    with tempfile.TemporaryDirectory(prefix="testmon-audit-") as staging:
        audit_path = Path(staging) / "audit.json"
        arguments = [
            sys.executable,
            "-m",
            "pytest",
            *testmon_arguments,
            "-vvv",
            "--maxfail=1",
            "-W",
            "error",
            "--strict-config",
            "--strict-markers",
            "-p",
            "tools.testmon_pytest_plugin",
        ]
        environment = dict(os.environ)
        environment["TESTMON_AUDIT_PATH"] = str(audit_path)
        run_strict(tuple(arguments), repository, f"TESTS pytest {mode}", environment)
        audit = _audit_report(audit_path)
    observed = audit.environment[0] if audit.environment is not None else None
    if observed != environment_name:
        raise RuntimeError(
            "pytest testmon environment differs from the catalog identity"
        )
    if audit.warnings or audit.skips or audit.xfails:
        raise RuntimeError(
            "pytest emitted a forbidden outcome: "
            f"warnings={audit.warnings} skips={audit.skips} xfails={audit.xfails}"
        )
    if audit.executed != audit.collected:
        raise RuntimeError(
            f"{mode} accounting mismatch: collected={len(audit.collected)} "
            f"executed={len(audit.executed)}"
        )
    return audit


def _run_full(repository: Path) -> int:
    audit = _pytest("full", repository, None)
    if not audit.executed or audit.deselected:
        raise RuntimeError(
            "full accounting mismatch: "
            f"executed={len(audit.executed)} deselected={len(audit.deselected)}"
        )
    print(
        f"TESTS mode=full testmon=off collected={len(audit.collected)} "
        f"executed={len(audit.executed)} deselected=0 warnings=0 skips=0"
    )
    return 0


def _run(repository: Path, datafile: Path) -> int:
    environment_name = _catalog_environment(repository)
    # testmon itself discards a database written under another schema version.
    current = datafile.exists() and _stored_schema(datafile) == _testmon_data_version()
    _validate_sidecars(datafile)
    before = _database_state(datafile, None) if current else None
    audit = _pytest("incremental", repository, environment_name)
    _validate_sidecars(datafile)
    after = _database_state(datafile, audit.environment)
    if before is not None and (before.device, before.inode) != (
        after.device,
        after.inode,
    ):
        raise ValueError("testmon replaced its persistent database")
    if not after.tests or after.failures or after.missing_durations:
        raise ValueError(
            "testmon database outcome is invalid: "
            f"tests={len(after.tests)} failures={after.failures} "
            f"missing_durations={after.missing_durations}"
        )
    if after.dependency_edges <= 0:
        raise ValueError("testmon database contains no dependency evidence")
    deselected = audit.deselected
    if audit.executed & deselected or audit.executed | deselected != after.tests:
        raise RuntimeError(
            "incremental testmon accounting mismatch: "
            f"executed={len(audit.executed)} deselected={len(deselected)} "
            f"total={len(after.tests)}"
        )
    cache = "reused" if before is not None else "seeded"
    print(
        f"TESTMON mode=incremental cache={cache} collected={len(after.tests)} "
        f"executed={len(audit.executed)} deselected={len(deselected)} "
        f"total={after.executions} environment={environment_name} "
        f"exec_id={after.environment_id} warnings=0 skips=0 integrity=ok"
    )
    return 0


def _repair(datafile: Path) -> int:
    if not datafile.exists():
        _validate_sidecars(datafile)
        print("TESTMON repair cache=absent sidecars=0", flush=True)
        return 0
    if datafile.is_symlink() or not datafile.is_file():
        raise ValueError(f"testmon database must be a physical file: {datafile}")
    for suffix in _SIDECAR_SUFFIXES:
        sidecar = Path(f"{datafile}{suffix}")
        if sidecar.is_symlink() or (sidecar.exists() and not sidecar.is_file()):
            raise ValueError(f"testmon SQLite sidecar must be physical: {sidecar}")
    with closing(sqlite3.connect(datafile, timeout=0)) as connection:
        checkpoint = connection.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
        if checkpoint != (0, 0, 0):
            raise RuntimeError(f"testmon WAL checkpoint failed: {checkpoint}")
        quick = tuple(row[0] for row in connection.execute("PRAGMA quick_check"))
        if quick != ("ok",):
            raise ValueError(f"testmon quick_check failed during repair: {quick}")
        foreign_keys = tuple(connection.execute("PRAGMA foreign_key_check"))
        if foreign_keys:
            raise ValueError(
                f"testmon foreign_key_check failed during repair: {foreign_keys[0]}"
            )
    _validate_sidecars(datafile)
    state = _database_state(datafile, None)
    print(
        f"TESTMON repair cache=present tests={len(state.tests)} "
        "sidecars=0 integrity=ok",
        flush=True,
    )
    return 0


def main() -> int:
    repository = Path(__file__).resolve().parents[1]
    mode = os.environ.get("TESTMON_MODE")
    if mode not in {"full", "incremental", "repair"}:
        raise ValueError("TESTMON_MODE must equal full, incremental, or repair")
    if mode == "full":
        return _run_full(repository)
    datafile = _testmon_datafile(repository)
    lock_path = Path(f"{datafile}.lock")
    if lock_path.is_symlink() or (lock_path.exists() and not lock_path.is_file()):
        raise ValueError(f"testmon lock must be a physical file: {lock_path}")
    with lock_path.open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if mode == "repair":
            return _repair(datafile)
        return _run(repository, datafile)


if __name__ == "__main__":
    from strict_subprocess import run_main

    run_main(main)
