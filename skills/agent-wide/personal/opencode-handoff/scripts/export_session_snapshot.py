# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Export one OpenCode session into a private, evidence-preserving handoff."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import re
import shutil
import sqlite3
import sys
import tempfile
from contextlib import closing
from optparse import OptionParser
from pathlib import Path
from typing import BinaryIO, TypedDict

SESSION_ID = re.compile(r"^ses_[A-Za-z0-9]+$")
EXTERNAL_EXECUTABLES = frozenset({"opencode"})
SECRET_KEY = re.compile(
    r"(?:authorization|cookie|credential|password|secret|token|api[_-]?key)",
    re.IGNORECASE,
)
SECRET_TEXT = (
    re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._~+/=-]+"),
    re.compile(r"(?i)((?:set-)?cookie\s*[:=]\s*)[^\r\n]+"),
    re.compile(
        r"""(?i)(["']?(?:api[_-]?key|authorization|credential|token|password|secret)"""
        r"""["']?\s*[:=]\s*["']?)[^"',}\r\n]+"""
    ),
)
_TODO_COLUMNS = frozenset({
    "session_id",
    "position",
    "status",
    "priority",
    "content",
    "time_created",
    "time_updated",
})
LEGACY_TABLE_COLUMNS = {
    "session": frozenset({
        "id",
        "project_id",
        "parent_id",
        "directory",
        "title",
        "version",
        "agent",
        "model",
        "time_created",
        "time_updated",
    }),
    "todo": _TODO_COLUMNS,
    "message": frozenset({"id", "session_id", "time_created", "time_updated", "data"}),
    "part": frozenset({
        "id",
        "message_id",
        "session_id",
        "time_created",
        "time_updated",
        "data",
    }),
}
V2_TABLE_COLUMNS = {
    "session_v2": frozenset({
        "id",
        "project_id",
        "parent_id",
        "directory",
        "title",
        "version",
        "agent",
        "model",
        "time_created",
        "time_updated",
    }),
    "session_message": frozenset({
        "id",
        "session_id",
        "type",
        "seq",
        "time_created",
        "time_updated",
        "data",
    }),
    "session_part": frozenset({
        "message_id",
        "session_id",
        "ordinal",
        "type",
        "time_created",
        "time_updated",
        "data",
    }),
    "todo": _TODO_COLUMNS,
}
_SESSION_QUERY = {
    "legacy": "SELECT id, project_id, parent_id, directory, title, version, "
    "agent, model, time_created, time_updated FROM session WHERE id=?",
    "v2": "SELECT id, project_id, parent_id, directory, title, version, "
    "agent, model, time_created, time_updated FROM session_v2 WHERE id=?",
}
_MESSAGE_QUERY = {
    "legacy": "SELECT id, time_created, time_updated, data FROM message "
    "WHERE session_id=? ORDER BY time_created, id",
    "v2": "SELECT id, type, seq, time_created, time_updated, data "
    "FROM session_message WHERE session_id=? ORDER BY seq, id",
}
_PART_QUERY = {
    "legacy": "SELECT id, message_id, time_created, time_updated, data "
    "FROM part WHERE session_id=? ORDER BY time_created, id",
    "v2": "SELECT p.message_id, p.session_id, p.ordinal, p.type, "
    "p.time_created, p.time_updated, p.data FROM session_part AS p "
    "LEFT JOIN session_message AS m "
    "ON m.id = p.message_id AND m.session_id = p.session_id "
    "WHERE p.session_id=? "
    "ORDER BY m.seq IS NULL, m.seq, p.ordinal, p.message_id",
}
_TODO_QUERY = (
    "SELECT position, status, priority, content, time_created, "
    "time_updated FROM todo WHERE session_id=? ORDER BY position"
)


class _Snapshot(TypedDict):
    schema_version: int
    source_schema: str
    part_source_schema: str
    session: list[dict[str, object]]
    todos: list[dict[str, object]]
    messages: list[dict[str, object]]
    parts: list[dict[str, object]]


class _NativeExport(TypedDict):
    command: list[str]
    status: str
    exit_code: int
    stdout_file: str
    stdout_sha256: str
    stderr_file: str | None
    stderr_sha256: str | None
    validated_document: bool


def _opencode(
    *args: str,
    stdout: int = asyncio.subprocess.PIPE,
    stderr: int = asyncio.subprocess.PIPE,
) -> tuple[int, bytes, bytes]:
    executable = shutil.which("opencode")
    if executable is None:
        msg = "opencode not found on PATH"
        raise FileNotFoundError(msg)

    async def invoke() -> tuple[int, bytes, bytes]:
        process = await asyncio.create_subprocess_exec(
            executable, *args, stdout=stdout, stderr=stderr
        )
        output, error = await process.communicate()
        return await process.wait(), output or b"", error or b""

    return asyncio.run(invoke())


def _data_root() -> Path:
    code, output, diagnostic = _opencode("debug", "paths")
    if code:
        msg = f"opencode debug paths exited with status {code}"
        if diagnostic:
            detail = diagnostic.decode(errors="replace").strip()
            msg += f": {_clip(detail)}"
        raise ChildProcessError(msg)
    for line in output.decode().splitlines():
        label, separator, value = line.partition(" ")
        if separator and label == "data":
            return Path(value.strip()).resolve(strict=True)
    msg = "OpenCode did not report its data path"
    raise ValueError(msg)


def _database(data_root: Path) -> sqlite3.Connection:
    path = (data_root / "opencode.db").resolve(strict=True)
    database = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    database.row_factory = sqlite3.Row
    database.execute("PRAGMA query_only = ON")
    return database


_SESSION_PROBES = {
    "session_v2": "SELECT count(*) FROM session_v2 WHERE id=?",
    "session": "SELECT count(*) FROM session WHERE id=?",
    "session_part": "SELECT count(*) FROM session_part WHERE session_id=?",
    "part": "SELECT count(*) FROM part WHERE session_id=?",
}


def _table_count(database: sqlite3.Connection, probe: str, value: str) -> int:
    statement = _SESSION_PROBES[probe]
    row = database.execute(statement, (value,)).fetchone()
    if row is None:
        msg = f"OpenCode schema probe returned no row for {probe}"
        raise LookupError(msg)
    return int(row[0])


def _present_tables(database: sqlite3.Connection) -> set[str]:
    return {
        str(row[0])
        for row in database.execute("SELECT name FROM sqlite_master WHERE type='table'")
    }


def _schema_mode(database: sqlite3.Connection, session_id: str) -> str:
    present = _present_tables(database)
    v2 = set(V2_TABLE_COLUMNS) <= present
    legacy = set(LEGACY_TABLE_COLUMNS) <= present
    if not v2 and not legacy:
        missing_v2 = sorted(set(V2_TABLE_COLUMNS) - present)
        missing_legacy = sorted(set(LEGACY_TABLE_COLUMNS) - present)
        msg = (
            "OpenCode database has no supported schema "
            f"(missing V2: {', '.join(missing_v2)}; "
            f"missing legacy: {', '.join(missing_legacy)})"
        )
        raise ValueError(msg)
    if v2 and _table_count(database, "session_v2", session_id):
        return "v2"
    if legacy and _table_count(database, "session", session_id):
        return "legacy"
    msg = f"expected exactly one OpenCode session for {session_id}"
    raise LookupError(msg)


def _part_mode(database: sqlite3.Connection, session_id: str, mode: str) -> str:
    # Older sessions have V2 messages but their parts only in the legacy table.
    if mode != "v2" or "part" not in _present_tables(database):
        return mode
    if _table_count(database, "session_part", session_id):
        return mode
    return "legacy" if _table_count(database, "part", session_id) else mode


def _validate_schema(
    database: sqlite3.Connection, tables: dict[str, frozenset[str]]
) -> None:
    for table, required in tables.items():
        # PRAGMA takes no bound parameters; the identifier comes only from the
        # module-level schema literals (V2_TABLE_COLUMNS/LEGACY_TABLE_COLUMNS),
        # and this guard keeps any future edit from interpolating anything that
        # is not a plain table name.
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table):
            msg = f"Unsafe schema probe identifier: {table!r}"
            raise ValueError(msg)
        actual = {
            str(row[1]) for row in database.execute(f"PRAGMA table_info({table})")
        }
        missing = required - actual
        if missing:
            msg = f"OpenCode {table} schema is missing: {', '.join(sorted(missing))}"
            raise ValueError(msg)


def _decode_data(rows: list[sqlite3.Row]) -> list[dict[str, object]]:
    decoded: list[dict[str, object]] = []
    for row in rows:
        item = dict(row)
        raw = item.get("data")
        if not isinstance(raw, str):
            msg = "OpenCode data column is not JSON text"
            raise TypeError(msg)
        data = json.loads(raw)
        if not isinstance(data, dict):
            msg = "OpenCode data column is not a JSON object"
            raise TypeError(msg)
        decoded.append({**item, "data": data})
    return decoded


def _message_order(message: dict[str, object]) -> int:
    # Stable sort key: equal timestamps keep the V2 seq order of the rows that
    # were already collected, with legacy-only rows after them.
    created = message["time_created"]
    return created if isinstance(created, int) else 0


def _snapshot(session_id: str, data_root: Path) -> _Snapshot:
    with closing(_database(data_root)) as database:
        mode = _schema_mode(database, session_id)
        part_mode = _part_mode(database, session_id, mode)
        _validate_schema(
            database,
            V2_TABLE_COLUMNS if mode == "v2" else LEGACY_TABLE_COLUMNS,
        )
        if part_mode != mode:
            _validate_schema(database, {"part": LEGACY_TABLE_COLUMNS["part"]})
        session = [
            dict(row) for row in database.execute(_SESSION_QUERY[mode], (session_id,))
        ]
        if len(session) != 1:
            msg = f"expected exactly one OpenCode session for {session_id}"
            raise LookupError(msg)
        messages = _decode_data(
            list(database.execute(_MESSAGE_QUERY[mode], (session_id,)))
        )
        if mode == "v2" and set(LEGACY_TABLE_COLUMNS) <= _present_tables(database):
            # The two message tables diverge: keep the V2 rows and append the
            # legacy-only ones, then restore chronological order.
            seen = {str(message["id"]) for message in messages}
            extra = [
                message
                for message in _decode_data(
                    list(database.execute(_MESSAGE_QUERY["legacy"], (session_id,)))
                )
                if str(message["id"]) not in seen
            ]
            if extra:
                messages.extend(extra)
                messages.sort(key=_message_order)
        return {
            "schema_version": 2 if mode == "v2" else 1,
            "source_schema": mode,
            "part_source_schema": part_mode,
            "session": session,
            "todos": [
                dict(row) for row in database.execute(_TODO_QUERY, (session_id,))
            ],
            "messages": messages,
            "parts": _decode_data(
                list(database.execute(_PART_QUERY[part_mode], (session_id,)))
            ),
        }


def _redact(value: object, key: str = "") -> object:
    if SECRET_KEY.search(key):
        return "[REDACTED]"
    if isinstance(value, dict):
        return {
            str(item_key): _redact(item, str(item_key))
            for item_key, item in value.items()
        }
    if isinstance(value, list):
        return [_redact(item) for item in value]
    if isinstance(value, str):
        redacted = value
        for pattern in SECRET_TEXT:
            redacted = pattern.sub(r"\1[REDACTED]", redacted)
        return redacted
    return value


def _clip(value: object, limit: int = 1_500) -> object:
    redacted = _redact(value)
    serialized = (
        json.dumps(redacted, ensure_ascii=False)
        if isinstance(redacted, (dict, list))
        else redacted
    )
    if not isinstance(serialized, str) or len(serialized) <= limit:
        return redacted
    return {
        "excerpt": serialized[:limit],
        "truncated_characters": len(serialized) - limit,
    }


def _digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _private_stream(path: Path) -> BinaryIO:
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    return os.fdopen(descriptor, "wb")


def _private_write(path: Path, content: bytes) -> None:
    with _private_stream(path) as stream:
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())


def _handoff(snapshot: _Snapshot, native_status: str) -> str:
    session = snapshot["session"][0]
    messages = snapshot["messages"][-50:]
    message_ids = {message["id"] for message in messages}
    parts = [part for part in snapshot["parts"] if part["message_id"] in message_ids]
    payload = {
        "todos": _clip(snapshot["todos"], 8_000),
        "recent_messages": [_clip(message) for message in messages],
        "recent_parts": [_clip(part) for part in parts],
    }
    return (
        f"# OpenCode handoff: {session['id']}\n\n"
        f"- Native export: {native_status}\n"
        f"- Title: {_clip(session['title'])}\n"
        f"- Directory: {session['directory']}\n"
        f"- Agent: {session.get('agent')}\n"
        f"- Model: {session.get('model')}\n"
        f"- Updated: {session['time_updated']}\n"
        f"- Messages: {len(snapshot['messages'])}\n"
        f"- Parts: {len(snapshot['parts'])}\n\n"
        "The native export status above is independent from the database snapshot.\n\n"
        "## Sanitised cursor evidence\n\n"
        "```json\n"
        f"{json.dumps(payload, indent=2, ensure_ascii=False)}\n"
        "```\n"
    )


def _output_root(session_id: str, explicit: Path | None) -> Path:
    if explicit is not None:
        # Normalize ".." lexically so destination checks still see symlinks.
        return Path(os.path.normpath(explicit.absolute()))
    return _data_root() / "exports" / session_id


def _validate_destination(destination: Path) -> None:
    if destination.exists() or destination.is_symlink():
        msg = f"handoff destination already exists: {destination}"
        raise FileExistsError(msg)
    parent = destination.parent
    if not parent.is_dir() or parent.is_symlink() or parent.resolve() != parent:
        msg = f"handoff destination parent must be physical: {parent}"
        raise ValueError(msg)
    for component in (parent, *parent.parents):
        if component.is_symlink():
            msg = f"handoff destination traverses symlink: {component}"
            raise ValueError(msg)


def _native_export(session_id: str, stage: Path) -> _NativeExport:
    stdout_path = stage / "native-export.private.json"
    stderr_path = stage / "native-export.stderr.private.log"
    with (
        _private_stream(stdout_path) as stdout_stream,
        _private_stream(stderr_path) as stderr_stream,
    ):
        code, _, _ = _opencode(
            "session",
            "export",
            session_id,
            stdout=stdout_stream.fileno(),
            stderr=stderr_stream.fileno(),
        )
    stdout = stdout_path.read_bytes()
    stderr = stderr_path.read_bytes()
    try:
        validated = isinstance(json.loads(stdout), dict)
    except (json.JSONDecodeError, UnicodeDecodeError):
        validated = False
    status = "valid" if validated else "invalid"
    if not validated:
        stdout_path = stdout_path.rename(stage / "native-export.invalid.private.log")
    if not stderr:
        stderr_path.unlink()
    return {
        "command": ["opencode", "session", "export", session_id],
        "status": "failed" if code else status,
        "exit_code": code,
        "stdout_file": stdout_path.name,
        "stdout_sha256": _digest(stdout),
        "stderr_file": stderr_path.name if stderr else None,
        "stderr_sha256": _digest(stderr) if stderr else None,
        "validated_document": validated,
    }


def _export(session_id: str, destination: Path) -> int:
    _validate_destination(destination)
    stage = Path(tempfile.mkdtemp(prefix=f".{session_id}.", dir=destination.parent))
    try:
        stage.chmod(0o700)
        native_manifest = _native_export(session_id, stage)
        native_status = native_manifest["status"]
        if native_manifest["exit_code"]:
            _private_write(
                stage / "manifest.json",
                json.dumps(
                    {
                        "schema_version": 1,
                        "session_id": session_id,
                        "native_export": native_manifest,
                        "database_snapshot": None,
                        "sanitised_handoff": None,
                    },
                    indent=2,
                    ensure_ascii=False,
                ).encode()
                + b"\n",
            )
            stage.replace(destination)
            sys.stdout.write(
                json.dumps({
                    "destination": str(destination),
                    "native_status": native_status,
                })
                + "\n"
            )
            return native_manifest["exit_code"]

        try:
            snapshot = _snapshot(session_id, _data_root())
        except (
            LookupError,
            TypeError,
            ValueError,
            OSError,
            sqlite3.Error,
        ) as error:
            # Native evidence is already on disk: publish it with the database
            # failure recorded instead of deleting the stage.
            _private_write(
                stage / "manifest.json",
                json.dumps(
                    {
                        "schema_version": 1,
                        "session_id": session_id,
                        "native_export": native_manifest,
                        "database_snapshot": None,
                        "sanitised_handoff": None,
                        "database_error": str(error),
                    },
                    indent=2,
                    ensure_ascii=False,
                ).encode()
                + b"\n",
            )
            stage.replace(destination)
            sys.stdout.write(
                json.dumps({
                    "destination": str(destination),
                    "native_status": native_status,
                    "database_error": str(error),
                })
                + "\n"
            )
            return 3 if native_status == "valid" else 2
        snapshot_bytes = (
            json.dumps(snapshot, indent=2, ensure_ascii=False).encode() + b"\n"
        )
        handoff_bytes = _handoff(snapshot, native_status).encode()
        _private_write(stage / "database-snapshot.private.json", snapshot_bytes)
        _private_write(stage / "handoff.sanitised.md", handoff_bytes)
        manifest = {
            "schema_version": 1,
            "session_id": session_id,
            "native_export": native_manifest,
            "database_snapshot": {
                "source": "opencode.db?mode=ro",
                "file": "database-snapshot.private.json",
                "sha256": _digest(snapshot_bytes),
                "messages": len(snapshot["messages"]),
                "parts": len(snapshot["parts"]),
                "todos": len(snapshot["todos"]),
            },
            "sanitised_handoff": {
                "file": "handoff.sanitised.md",
                "sha256": _digest(handoff_bytes),
            },
        }
        _private_write(
            stage / "manifest.json",
            json.dumps(manifest, indent=2, ensure_ascii=False).encode() + b"\n",
        )
        stage.replace(destination)
    finally:
        if stage.exists():
            shutil.rmtree(stage, ignore_errors=False)

    sys.stdout.write(
        json.dumps({
            "destination": str(destination),
            "native_status": native_status,
            "messages": len(snapshot["messages"]),
            "parts": len(snapshot["parts"]),
        })
        + "\n"
    )
    return 0 if native_status == "valid" else 2


def main() -> None:
    """Export the requested session and propagate native validation failures."""
    parser = OptionParser(usage="%prog session_id [--output-dir OUTPUT_DIR]")
    parser.add_option("--output-dir")
    arguments, sessions = parser.parse_args()
    if len(sessions) != 1 or not SESSION_ID.fullmatch(sessions[0]):
        parser.error("session_id must match ses_<alphanumeric>")
    output = arguments.output_dir
    if (
        output is not None
        and output.startswith("-")
        and f"--output-dir={output}" not in sys.argv
    ):
        parser.error("--output-dir requires a path")
    explicit = Path(output) if output is not None else None
    session_id = sessions[0]
    sys.exit(_export(session_id, _output_root(session_id, explicit)))


if __name__ == "__main__":
    main()
