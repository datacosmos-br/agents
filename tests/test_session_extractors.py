# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Exercise provider-specific parsers through authenticated public skill resources."""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

import pytest
from flext_infra import c, m, u

from agents_governance import GovernanceBundle


def _source(provider: str, workspace: str, session: str) -> list[dict[str, str]]:
    metadata = (
        json.dumps({"type": "queue-operation"}) + "\n" + json.dumps({"cwd": workspace})
    )
    if provider == "claude":
        event = {
            "type": "assistant",
            "message": {
                "content": [
                    {"type": "text", "text": "complete evidence " * 2000},
                    {
                        "type": "tool_use",
                        "name": "Write",
                        "input": {"file_path": "docs/plans/design.md"},
                    },
                ]
            },
        }
    else:
        event = {
            "type": "tool_call.parsed",
            "tool_call_parsed": {
                "name": "write_file",
                "args": {
                    "path": "docs/plans/design.md",
                    "content": "complete evidence " * 2000,
                },
            },
        }
    return [
        {
            "session_id": session,
            "role": role,
            "locator": locator,
            "content_base64": base64.b64encode(content).decode("ascii"),
        }
        for role, locator, content in (
            ("metadata", "metadata.jsonl", metadata.encode()),
            ("events", "events.jsonl", json.dumps(event).encode()),
            ("attachment", "research.bin", bytes(range(256))),
        )
    ]


def _command(
    bundle: GovernanceBundle, provider: str, workspace: str
) -> tuple[str, ...]:
    return (
        sys.executable,
        _script(bundle),
        "--provider",
        provider,
        "--workspace",
        workspace,
    )


def _script(bundle: GovernanceBundle) -> str:
    skill = next(item for item in bundle.skills if item.name == "session-extract")
    scripts = tuple((skill.directory / "scripts").glob("*.py"))
    assert len(scripts) == 1
    return str(scripts[0])


def test_inventory_rejects_session_id_before_reading_private_input(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Reject conflicting CLI options before decoding a private envelope."""
    result = u.Cli.run(
        (
            *_command(governance_bundle, "claude", str(tmp_path)),
            "inventory",
            "--session-id",
            "selected",
        ),
        m.Cli.RunRequest(
            cwd=tmp_path,
            env={"POSIXLY_CORRECT": "1"},
            input_data=b"malformed-private-record",
            check=False,
            output=c.Cli.ProcessOutputMode.BYTES,
        ),
    ).unwrap()
    usage_error = 2
    assert result.exit_code == usage_error
    assert not result.stdout_bytes
    assert b"inventory does not accept --session-id" in result.stderr_bytes
    assert b"malformed-private-record" not in result.stderr_bytes


@pytest.mark.parametrize("provider", ["claude", "poolside"])
def test_complete_private_evidence_and_references_without_effects(
    governance_bundle: GovernanceBundle, tmp_path: Path, provider: str
) -> None:
    """Return only the selected private session and stable evidence."""
    workspace = str(tmp_path / "selected")
    sources = _source(provider, workspace, "selected-session")
    sources.extend(_source(provider, str(tmp_path / "other"), "unrelated-session"))
    request = m.Cli.RunRequest(
        cwd=tmp_path,
        input_data=json.dumps({"schema_version": 1, "sources": sources}).encode(),
        output=c.Cli.ProcessOutputMode.BYTES,
    )
    command = _command(governance_bundle, provider, workspace)
    inventory = u.Cli.run((*command, "inventory"), request).unwrap()
    assert json.loads(inventory.stdout_bytes)["sessions"] == [
        {"session_id": "selected-session", "workspace": workspace}
    ]
    invocation = (*command, "extract", "--session-id", "selected-session")
    extracted = u.Cli.run(invocation, request).unwrap()
    action_first = (*command[:2], "extract", *command[2:], *invocation[-2:])
    standalone = (sys.executable, "-S", *action_first[1:])
    repeated = u.Cli.run(standalone, request).unwrap()
    assert extracted.stdout_bytes == repeated.stdout_bytes
    assert not extracted.stderr_bytes
    payload = json.loads(extracted.stdout_bytes)
    assert payload["classification"] == "private"
    expected = base64.b64decode(sources[1]["content_base64"]).decode()
    assert expected in [event["event_json"] for event in payload["events"]]
    assert payload["references"][0]["locator"] == "docs/plans/design.md"
    assert payload["attachments"][0]["source"] == "research.bin"
    assert b"unrelated-session" not in extracted.stdout_bytes
    assert not tuple(tmp_path.iterdir())


@pytest.mark.parametrize("provider", ["claude", "poolside"])
def test_malformed_record_fails_without_private_stdout_or_effects(
    governance_bundle: GovernanceBundle, tmp_path: Path, provider: str
) -> None:
    """Report malformed input without leaking its contents or writing files."""
    workspace = str(tmp_path / "selected")
    sources = _source(provider, workspace, "selected-session")
    sources[1]["content_base64"] = base64.b64encode(
        b"malformed-private-record"
    ).decode()
    command = _command(governance_bundle, provider, workspace)
    result = u.Cli.run(
        (*command, "extract", "--session-id", "selected-session"),
        m.Cli.RunRequest(
            cwd=tmp_path,
            input_data=json.dumps({"schema_version": 1, "sources": sources}).encode(),
            check=False,
            output=c.Cli.ProcessOutputMode.BYTES,
        ),
    ).unwrap()
    assert result.exit_code != 0
    assert not result.stdout_bytes
    assert b"JSONDecodeError" in result.stderr_bytes
    assert b"malformed-private-record" not in result.stderr_bytes
    assert not tuple(tmp_path.iterdir())


@pytest.mark.parametrize("provider", ["claude", "poolside"])
def test_empty_inventory_is_distinct_from_unknown_extraction(
    governance_bundle: GovernanceBundle, tmp_path: Path, provider: str
) -> None:
    """Allow an empty inventory but reject extraction of a missing session."""
    command = _command(governance_bundle, provider, str(tmp_path / "selected"))
    request = json.dumps({"schema_version": 1, "sources": []}).encode()
    inventory = u.Cli.run(
        (*command, "inventory"),
        m.Cli.RunRequest(input_data=request, output=c.Cli.ProcessOutputMode.BYTES),
    ).unwrap()
    assert json.loads(inventory.stdout_bytes)["sessions"] == []
    unknown = u.Cli.run(
        (*command, "extract", "--session-id", "missing"),
        m.Cli.RunRequest(
            input_data=request, check=False, output=c.Cli.ProcessOutputMode.BYTES
        ),
    ).unwrap()
    assert unknown.exit_code != 0
    assert not unknown.stdout_bytes


@pytest.mark.parametrize("provider", ["claude", "poolside"])
def test_ambiguous_metadata_is_not_guessed(
    governance_bundle: GovernanceBundle, tmp_path: Path, provider: str
) -> None:
    """Reject conflicting workspace metadata before exposing records."""
    workspace = str(tmp_path / "selected")
    sources = _source(provider, workspace, "selected-session")
    original = base64.b64decode(sources[0]["content_base64"])
    sources[0]["content_base64"] = base64.b64encode(
        original + b'\n{"cwd":"/other"}'
    ).decode()
    result = u.Cli.run(
        (*_command(governance_bundle, provider, workspace), "inventory"),
        m.Cli.RunRequest(
            input_data=json.dumps({"schema_version": 1, "sources": sources}).encode(),
            check=False,
            output=c.Cli.ProcessOutputMode.BYTES,
        ),
    ).unwrap()
    assert result.exit_code != 0
    assert not result.stdout_bytes
    assert b"absent or ambiguous" in result.stderr_bytes


def _zcode_record(session: str, text: str) -> str:
    return json.dumps({
        "sessionId": session,
        "type": "model_io",
        "request": {"messages": [{"role": "user", "content": text}]},
        "response": {"text": "answer", "finishReason": "stop"},
    })


def test_zcode_rollout_yields_private_turns_and_rejects_another_session(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Preserve repeated records and reject a mismatched session ID."""
    command = (sys.executable, _script(governance_bundle), "--provider", "zcode")
    messages = ("one", "one")
    rollout = "\n".join(_zcode_record("selected", text) for text in messages)
    extracted = u.Cli.run(
        (*command, "extract", "--session-id", "selected"),
        m.Cli.RunRequest(
            cwd=tmp_path,
            input_data=rollout.encode(),
            output=c.Cli.ProcessOutputMode.BYTES,
        ),
    ).unwrap()
    payload = json.loads(extracted.stdout_bytes)
    assert payload["classification"] == "private"
    assert payload["record_count"] == len(messages)
    assert len(payload["observed_messages"]) == 1
    assert payload["turns"][-1]["response"]["text"] == "answer"
    assert payload["turns"][-1]["response"]["finish_reason"] == "stop"
    assert payload["final_request_messages"] == [{"role": "user", "content": "one"}]
    mismatched = u.Cli.run(
        (*command, "extract", "--session-id", "other"),
        m.Cli.RunRequest(
            cwd=tmp_path,
            input_data=rollout.encode(),
            check=False,
            output=c.Cli.ProcessOutputMode.BYTES,
        ),
    ).unwrap()
    assert mismatched.exit_code != 0
    assert not mismatched.stdout_bytes
    assert b"session identity mismatch" in mismatched.stderr_bytes
    assert not tuple(tmp_path.iterdir())
