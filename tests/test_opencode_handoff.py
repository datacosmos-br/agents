# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Exercise the public OpenCode exporter with an isolated executable and SQLite."""

from __future__ import annotations

import hashlib
import json
import sqlite3
import stat
import sys
from contextlib import closing
from pathlib import Path

import pytest
from flext_infra import m, p, u

from agents_governance import GovernanceBundle

# Real SQLite and executable round-trips carry the declared slow budget.
pytestmark = [pytest.mark.slow]

_SESSION = "ses_Synthetic"
_PRIVATE_FILE = 0o600
_PRIVATE_DIRECTORY = 0o700
_V2_MESSAGES = 2
_V2_PARTS = 3
_DUAL_MESSAGES = 2
_V2_SCHEMA_VERSION = 2
_DATABASE_FAILURE = 3


def _create_database(path: Path) -> None:
    with closing(sqlite3.connect(path)) as database:
        database.executescript("""
            CREATE TABLE session(id, project_id, parent_id, directory, title,
                                 version, agent, model, time_created, time_updated);
            CREATE TABLE todo(session_id, position, status, priority, content,
                              time_created, time_updated);
            CREATE TABLE message(id, session_id, time_created, time_updated, data);
            CREATE TABLE part(id, message_id, session_id, time_created,
                              time_updated, data);
            INSERT INTO session VALUES('ses_Synthetic', 'demo', NULL, 'work',
                                       'title', '1', 'agent', 'model', 1, 2);
            INSERT INTO todo VALUES('ses_Synthetic', 1, 'todo', 'high', 'task', 1, 2);
            INSERT INTO message VALUES('m', 'ses_Synthetic', 1, 2,
                                       '{"text":"ação","token":"synthetic-value"}');
            INSERT INTO part VALUES('p', 'm', 'ses_Synthetic', 1, 2,
                                    '{"text":"Bearer synthetic-value"}');
            INSERT INTO message VALUES('other', 'ses_Other', 1, 2,
                                       '{"text":"unrelated"}');
        """)


def _create_v2_database(path: Path) -> None:
    with closing(sqlite3.connect(path)) as database:
        database.executescript("""
            CREATE TABLE session_v2(id, project_id, parent_id, directory, title,
                                    version, agent, model, time_created, time_updated);
            CREATE TABLE todo(session_id, position, status, priority, content,
                              time_created, time_updated);
            CREATE TABLE session_message(id, session_id, type, seq,
                                         time_created, time_updated, data);
            CREATE TABLE session_part(message_id, session_id, ordinal, type,
                                      time_created, time_updated, data);
            INSERT INTO session_v2 VALUES(
                'ses_Synthetic', 'demo', NULL, 'work', 'title', '1', 'agent',
                'model', 1, 2);
            INSERT INTO todo VALUES('ses_Synthetic', 1, 'todo', 'high', 'task', 1, 2);
            INSERT INTO todo VALUES('ses_Other', 1, 'todo', 'low', 'other', 1, 2);
            INSERT INTO session_message VALUES(
                'm-a', 'ses_Synthetic', 'assistant', 2, 2, 3,
                '{"text":"second","token":"synthetic-value"}');
            INSERT INTO session_message VALUES(
                'm-z', 'ses_Synthetic', 'assistant', 1, 1, 2, '{"text":"first"}');
            INSERT INTO session_message VALUES(
                'other', 'ses_Other', 'assistant', 1, 1, 2,
                '{"text":"unrelated"}');
            INSERT INTO session_part VALUES(
                'm-a', 'ses_Synthetic', 1, 'text', 2, 3, '{"text":"tail"}');
            INSERT INTO session_part VALUES(
                'm-z', 'ses_Synthetic', 9, 'text', 1, 2, '{"text":"head"}');
            INSERT INTO session_part VALUES(
                'ghost', 'ses_Synthetic', 5, 'text', 9, 9, '{"text":"orphan"}');
            INSERT INTO session_part VALUES(
                'other', 'ses_Other', 1, 'text', 1, 2, '{"text":"unrelated"}');
        """)


def _create_dual_database(path: Path) -> None:
    _create_database(path)
    with closing(sqlite3.connect(path)) as database:
        database.executescript("""
            CREATE TABLE session_v2(id, project_id, parent_id, directory, title,
                                    version, agent, model, time_created, time_updated);
            CREATE TABLE session_message(id, session_id, type, seq,
                                         time_created, time_updated, data);
            CREATE TABLE session_part(message_id, session_id, ordinal, type,
                                      time_created, time_updated, data);
            INSERT INTO session_v2 VALUES(
                'ses_Synthetic', 'demo', NULL, 'work', 'title', '1', 'agent',
                'model', 1, 2);
            INSERT INTO session_message VALUES(
                'm-v2', 'ses_Synthetic', 'assistant', 1, 1, 2, '{"text":"v2"}');
            UPDATE message SET time_created = 9 WHERE id = 'm';
        """)


def _run(
    bundle: GovernanceBundle, home: Path, scenario: str, *args: str
) -> p.Cli.CommandOutput:
    skill = next(item for item in bundle.skills if item.name == "opencode-handoff")
    script = next(
        item.path
        for item in skill.resources
        if item.path.name == "export_session_snapshot.py"
    )
    executable = home / "opencode"
    executable.write_text(
        r"""#!/bin/sh
case "$*" in
    "debug paths")
        if [ "$SCENARIO" = failed ]; then
            printf 'unknown data directory: Bearer synthetic-value\n' >&2
            exit 61
        fi
        printf 'data %s\n' "$HOME"
        ;;
    "session export ses_Synthetic")
        case "$SCENARIO" in
            valid) printf '{"export":true}\n' ;;
            invalid) printf '\377' ;;
            failed) printf 'native error\n' >&2; exit 17 ;;
            *) exit 62 ;;
        esac
        ;;
    *) exit 63 ;;
esac
""",
        encoding="utf-8",
    )
    executable.chmod(_PRIVATE_DIRECTORY)
    return u.Cli.run(
        (sys.executable, "-S", str(script), _SESSION, *args),
        m.Cli.RunRequest(
            cwd=home,
            env={"PATH": str(home), "HOME": str(home), "SCENARIO": scenario},
            inherit_environment=False,
            check=False,
        ),
    ).unwrap()


@pytest.mark.parametrize(("status", "code"), [("valid", 0), ("invalid", 2)])
def test_export_keeps_native_bytes_and_sanitises_only_the_handoff(
    governance_bundle: GovernanceBundle, tmp_path: Path, status: str, code: int
) -> None:
    """Keep native evidence private and select the requested session only."""
    database = tmp_path / "opencode.db"
    _create_database(database)
    before = database.read_bytes()
    output = tmp_path / "exports" / _SESSION
    output.parent.mkdir()
    result = _run(governance_bundle, tmp_path, status)
    assert result.exit_code == code, result.stderr
    assert not result.stderr
    assert json.loads(result.stdout)["native_status"] == status
    assert "synthetic-value" not in result.stdout
    assert database.read_bytes() == before
    assert stat.S_IMODE(output.stat().st_mode) == _PRIVATE_DIRECTORY
    for path in output.iterdir():
        assert stat.S_IMODE(path.stat().st_mode) == _PRIVATE_FILE
    manifest = json.loads((output / "manifest.json").read_bytes())
    native = manifest["native_export"]
    assert native["status"] == status
    assert native["command"] == ["opencode", "session", "export", _SESSION]
    assert native["validated_document"] == (status == "valid")
    raw = (output / native["stdout_file"]).read_bytes()
    assert raw == (b'{"export":true}\n' if status == "valid" else b"\xff")
    assert native["stdout_sha256"] == hashlib.sha256(raw).hexdigest()
    private = (output / manifest["database_snapshot"]["file"]).read_bytes()
    assert (
        manifest["database_snapshot"]["sha256"] == hashlib.sha256(private).hexdigest()
    )
    assert b"synthetic-value" in private
    assert b"unrelated" not in private
    clean = (output / manifest["sanitised_handoff"]["file"]).read_bytes()
    assert manifest["sanitised_handoff"]["sha256"] == hashlib.sha256(clean).hexdigest()
    assert b"synthetic-value" not in clean
    assert b"[REDACTED]" in clean


def test_export_reads_the_v2_session_message_and_part_tables(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Read the V2 schema by seq and ordinal and keep the requested session only."""
    database = tmp_path / "opencode.db"
    _create_v2_database(database)
    output = tmp_path / "exports" / _SESSION
    output.parent.mkdir()
    result = _run(governance_bundle, tmp_path, "valid")
    assert result.exit_code == 0, result.stderr
    assert not result.stderr
    manifest = json.loads((output / "manifest.json").read_bytes())
    assert manifest["database_snapshot"]["messages"] == _V2_MESSAGES
    assert manifest["database_snapshot"]["parts"] == _V2_PARTS
    private = (output / manifest["database_snapshot"]["file"]).read_bytes()
    snapshot = json.loads(private)
    assert snapshot["schema_version"] == _V2_SCHEMA_VERSION
    assert snapshot["source_schema"] == "v2"
    assert [message["id"] for message in snapshot["messages"]] == ["m-z", "m-a"]
    assert [part["ordinal"] for part in snapshot["parts"]] == [9, 1, 5]
    assert manifest["database_snapshot"]["todos"] == 1
    assert b"unrelated" not in private
    clean = (output / manifest["sanitised_handoff"]["file"]).read_bytes()
    assert b"synthetic-value" not in clean
    assert b"[REDACTED]" in clean


def test_dual_schema_session_without_v2_parts_falls_back_to_legacy(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Keep parts visible when V2 owns the session but only legacy parts exist."""
    database = tmp_path / "opencode.db"
    _create_dual_database(database)
    output = tmp_path / "exports" / _SESSION
    output.parent.mkdir()
    result = _run(governance_bundle, tmp_path, "valid")
    assert result.exit_code == 0, result.stderr
    manifest = json.loads((output / "manifest.json").read_bytes())
    assert manifest["database_snapshot"]["messages"] == _DUAL_MESSAGES
    assert manifest["database_snapshot"]["parts"] == 1
    snapshot = json.loads((output / manifest["database_snapshot"]["file"]).read_bytes())
    assert snapshot["source_schema"] == "v2"
    assert snapshot["part_source_schema"] == "legacy"
    assert [message["id"] for message in snapshot["messages"]] == ["m-v2", "m"]


def test_unsupported_schema_keeps_native_evidence_and_fails_explicitly(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Publish the native export with the database failure recorded."""
    database = tmp_path / "opencode.db"
    with closing(sqlite3.connect(database)) as connection:
        connection.execute("CREATE TABLE unrelated(id)")
    output = tmp_path / "exports" / _SESSION
    output.parent.mkdir()
    result = _run(governance_bundle, tmp_path, "valid")
    assert result.exit_code == _DATABASE_FAILURE, result.stderr
    manifest = json.loads((output / "manifest.json").read_bytes())
    assert manifest["database_snapshot"] is None
    assert manifest["sanitised_handoff"] is None
    assert "no supported schema" in manifest["database_error"]
    native = manifest["native_export"]
    assert (output / native["stdout_file"]).read_bytes() == b'{"export":true}\n'
    assert not (output / "database-snapshot.private.json").exists()


def test_missing_database_keeps_native_evidence_and_fails_explicitly(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Catch filesystem failures without deleting the native export."""
    output = tmp_path / "exports" / _SESSION
    output.parent.mkdir()
    result = _run(governance_bundle, tmp_path, "valid")
    assert result.exit_code == _DATABASE_FAILURE, result.stderr
    manifest = json.loads((output / "manifest.json").read_bytes())
    assert manifest["database_error"]
    assert manifest["native_export"]["status"] == "valid"
    native = manifest["native_export"]
    assert (output / native["stdout_file"]).read_bytes() == b'{"export":true}\n'


def test_nonzero_native_export_preserves_diagnostics_without_database_access(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Return the native failure code and publish only the private diagnostics."""
    output = tmp_path / "result"
    result = _run(governance_bundle, tmp_path, "failed", "--output-dir", str(output))
    expected_exit = 17
    assert result.exit_code == expected_exit, result.stderr
    manifest = json.loads((output / "manifest.json").read_bytes())
    native = manifest["native_export"]
    assert native["exit_code"] == expected_exit
    assert native["status"] == "failed"
    assert manifest["database_snapshot"] is None
    assert manifest["sanitised_handoff"] is None
    stderr = (output / native["stderr_file"]).read_bytes()
    assert stderr == b"native error\n"
    assert native["stderr_sha256"] == hashlib.sha256(stderr).hexdigest()
    assert "native error" not in result.stdout + result.stderr


def test_symlink_parent_is_rejected_before_export(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Reject destination aliases without publishing through the symlink."""
    alias = tmp_path / "alias"
    alias.symlink_to(tmp_path, target_is_directory=True)
    result = _run(
        governance_bundle, tmp_path, "failed", "--output-dir", str(alias / "new")
    )
    assert result.exit_code != 0
    assert "must be physical" in result.stderr
    assert not (tmp_path / "new").exists()


def test_debug_path_failure_preserves_the_diagnostic(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Keep the reason when OpenCode cannot identify its data directory."""
    result = _run(governance_bundle, tmp_path, "failed")
    assert result.exit_code != 0
    assert "status 61: unknown data directory: Bearer [REDACTED]" in result.stderr
    assert "synthetic-value" not in result.stderr
    assert not result.stdout
