#!/usr/bin/env python3
# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Interpret authenticated private session input; perform no filesystem I/O."""

from __future__ import annotations

import base64
import hashlib
import json
import sys
from collections.abc import Iterator
from optparse import OptionParser, Values

Reference = dict[str, str | int]


def _reference(source: str, line: int, locator: object, label: str) -> list[Reference]:
    if locator is None:
        return []
    if not isinstance(locator, str):
        msg = f"{label} must be text"
        raise TypeError(msg)
    return [
        {
            "source": source,
            "line": line,
            "locator": locator,
            "classification": "unreviewed-reference",
        }
    ]


def _claude_record(event: dict[str, object], source: str, line: int) -> list[Reference]:
    if event.get("type") != "assistant":
        return []
    message = event.get("message")
    if not isinstance(message, dict):
        msg = "Claude assistant event requires message"
        raise TypeError(msg)
    content = message.get("content")
    if not isinstance(content, list):
        msg = "Claude assistant content must be a block list"
        raise TypeError(msg)
    references: list[Reference] = []
    for block in content:
        if not isinstance(block, dict):
            msg = "Claude content block must be an object"
            raise TypeError(msg)
        if block.get("type") == "tool_use":
            arguments = block.get("input")
            if not isinstance(arguments, dict):
                msg = "Claude tool input must be an object"
                raise TypeError(msg)
            references.extend(
                _reference(
                    source, line, arguments.get("file_path"), "Claude tool file_path"
                )
            )
    return references


def _poolside_record(
    event: dict[str, object], source: str, line: int
) -> list[Reference]:
    if event.get("type") != "tool_call.parsed":
        return []
    parsed = event.get("tool_call_parsed")
    if not isinstance(parsed, dict):
        msg = "Poolside tool_call.parsed requires tool_call_parsed"
        raise TypeError(msg)
    arguments = parsed.get("args")
    if not isinstance(arguments, dict):
        msg = "Poolside tool arguments must be an object"
        raise TypeError(msg)
    return _reference(source, line, arguments.get("path"), "Poolside tool path")


_ENVELOPE_RECORDS = {"claude": _claude_record, "poolside": _poolside_record}


def _sources() -> list[object]:
    envelope = json.load(sys.stdin)
    if not isinstance(envelope, dict) or envelope.get("schema_version") != 1:
        msg = "private source envelope requires schema_version 1"
        raise ValueError(msg)
    sources = envelope.get("sources")
    if not isinstance(sources, list):
        msg = "private source envelope requires sources"
        raise TypeError(msg)
    return sources


def _source(source: object) -> tuple[str, str, str, bytes]:
    if not isinstance(source, dict):
        msg = "source entry must be an object"
        raise TypeError(msg)
    session = source.get("session_id")
    locator = source.get("locator")
    encoded = source.get("content_base64")
    role = source.get("role")
    msg = "source requires session_id, locator, content_base64 and role"
    if (
        not isinstance(session, str)
        or not isinstance(locator, str)
        or not isinstance(role, str)
        or not isinstance(encoded, str)
    ):
        raise TypeError(msg)
    if not session or not locator or not role:
        raise TypeError(msg)
    if role not in {"metadata", "events", "attachment"}:
        msg = "source role is not declared"
        raise ValueError(msg)
    return session, locator, role, base64.b64decode(encoded, validate=True)


def _events(
    provider: str, role: str, content: bytes, workspaces: set[str]
) -> Iterator[tuple[int, str, dict[str, object]]]:
    for line, text in enumerate(content.decode("utf-8").splitlines(), 1):
        if not text.strip():
            continue
        event = json.loads(text)
        if not isinstance(event, dict):
            msg = f"{provider} event must be an object"
            raise TypeError(msg)
        if role == "metadata" and event.get("cwd") is not None:
            cwd = event["cwd"]
            if not isinstance(cwd, str) or not cwd:
                msg = f"{provider} cwd metadata must be text"
                raise TypeError(msg)
            workspaces.add(cwd)
        yield line, text, event


def _envelope(parser: OptionParser, args: Values, action: str) -> object:
    if args.workspace is None:
        parser.error(f"{args.provider} requires --workspace")
    if action == "inventory" and args.session_id is not None:
        parser.error("inventory does not accept --session-id")
    record = _ENVELOPE_RECORDS[args.provider]
    workspaces: dict[str, set[str]] = {}
    events: list[Reference] = []
    references: list[Reference] = []
    attachments: list[dict[str, str]] = []
    for source in _sources():
        session, locator, role, content = _source(source)
        workspace = workspaces.setdefault(session, set())
        if role == "attachment":
            attachments.append({"session_id": session, "source": locator})
            continue
        for line, text, event in _events(args.provider, role, content, workspace):
            events.append({
                "session_id": session,
                "source": locator,
                "line": line,
                "event_json": text,
            })
            for reference in record(event, locator, line):
                reference["session_id"] = session
                references.append(reference)
    if any(len(values) != 1 for values in workspaces.values()):
        msg = f"{args.provider} workspace metadata is absent or ambiguous"
        raise ValueError(msg)
    selected = sorted(
        session for session, values in workspaces.items() if args.workspace in values
    )
    if action == "inventory":
        return {
            "schema_version": 1,
            "provider": args.provider,
            "sessions": [
                {"session_id": session, "workspace": args.workspace}
                for session in selected
            ],
        }
    if args.session_id not in selected:
        msg = "session does not belong to the selected workspace"
        raise LookupError(msg)
    return {
        "schema_version": 1,
        "provider": args.provider,
        "classification": "private",
        "session": {"session_id": args.session_id, "workspace": args.workspace},
        "events": [event for event in events if event["session_id"] == args.session_id],
        "references": [
            item for item in references if item["session_id"] == args.session_id
        ],
        "attachments": [
            item for item in attachments if item["session_id"] == args.session_id
        ],
    }


def _zcode_record(
    raw_line: str, line_number: int, session_id: str
) -> tuple[dict[str, object], list[object], dict[str, object]]:
    record = json.loads(raw_line)
    if not isinstance(record, dict):
        msg = f"ZCode record at line {line_number} must be an object"
        raise TypeError(msg)
    if record.get("sessionId") != session_id:
        msg = f"session identity mismatch at line {line_number}"
        raise ValueError(msg)
    if record.get("type") != "model_io":
        msg = f"unexpected ZCode record type at line {line_number}"
        raise ValueError(msg)
    request = record.get("request")
    response = record.get("response")
    if not isinstance(request, dict) or not isinstance(response, dict):
        msg = f"request and response required at line {line_number}"
        raise TypeError(msg)
    snapshot = request.get("messages")
    if not isinstance(snapshot, list):
        msg = f"request messages required at line {line_number}"
        raise TypeError(msg)
    return record, snapshot, response


def _zcode(session_id: str) -> object:
    seen: set[str] = set()
    messages: list[dict[str, object]] = []
    turns: list[dict[str, object]] = []
    final_request: list[object] = []
    for line_number, raw_line in enumerate(sys.stdin, 1):
        if not raw_line.strip():
            continue
        record, snapshot, response = _zcode_record(raw_line, line_number, session_id)
        for index, message in enumerate(snapshot):
            if not isinstance(message, dict):
                msg = f"message must be an object at line {line_number}"
                raise TypeError(msg)
            canonical = json.dumps(message, sort_keys=True, ensure_ascii=False)
            key = f"{index}:{hashlib.sha256(canonical.encode()).hexdigest()}"
            if key not in seen:
                seen.add(key)
                messages.append({
                    "source_line": line_number,
                    "message_index": index,
                    "event_json": canonical,
                })
        final_request = snapshot
        error = record.get("error")
        if error is not None and not isinstance(error, dict):
            msg = f"error must be an object at line {line_number}"
            raise TypeError(msg)
        turns.append({
            "source_line": line_number,
            "started_at": record.get("startedAt"),
            "completed_at": record.get("completedAt"),
            "request_id": record.get("requestId"),
            "turn_id": record.get("turnId"),
            "response": {
                "text": response.get("text"),
                "reasoning_text": response.get("reasoningText"),
                "tool_calls": response.get("toolCalls"),
                "finish_reason": response.get("finishReason"),
            },
            "error": error,
        })
    if not turns:
        msg = "ZCode rollout has no records"
        raise ValueError(msg)
    return {
        "schema_version": 1,
        "provider": "zcode",
        "classification": "private",
        "session_id": session_id,
        "record_count": len(turns),
        "observed_messages": messages,
        "turns": turns,
        "final_request_messages": final_request,
    }


def main() -> None:
    """Validate CLI options and emit exactly one private JSON result."""
    parser = OptionParser(
        usage="%prog {inventory,extract} --provider PROVIDER [options]",
        description=__doc__,
    )
    providers = (*_ENVELOPE_RECORDS, "zcode")
    parser.add_option(
        "--provider", type="choice", choices=providers, help=", ".join(providers)
    )
    parser.add_option("--workspace")
    parser.add_option("--session-id")
    args, actions = parser.parse_args()
    if len(actions) != 1 or actions[0] not in {"inventory", "extract"}:
        parser.error("expected one action: inventory or extract")
    if args.provider is None:
        parser.error("--provider is required")
    if args.provider == "zcode":
        if actions[0] != "extract" or args.session_id is None:
            parser.error("zcode accepts only extract with --session-id")
        result = _zcode(args.session_id)
    else:
        result = _envelope(parser, args, actions[0])
    sys.stdout.write(json.dumps(result, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
