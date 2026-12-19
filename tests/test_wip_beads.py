# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
# Author: Marlon Costa <marlon.costa@datacosmos.com.br>
"""Exercise the packaged WIP processor without a production Beads store.

The fixture implements the commands used from Beads 1.3.0-fd.6. These tests prove
the shell consumer's behavior; they do not qualify a deployed Beads runtime.
"""

from __future__ import annotations

import csv
import io
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest
from flext_infra import c, m, p, u

from agents_governance import GovernanceBundle

# Real WIP CLI processes carry the declared slow budget, so host I/O latency
# never turns a real-process proof into an ordinary timeout.
pytestmark = [pytest.mark.slow]

_BD_STUB = r"""import json
import os
import sys

state_path = os.environ["WIP_BEADS_TEST_STATE"]
args = sys.argv[1:]
with open(os.environ["WIP_BEADS_TEST_CALLS"], "a", encoding="utf-8") as stream:
    stream.write(json.dumps(args) + "\n")
with open(state_path, encoding="utf-8") as stream:
    state = json.load(stream)

def save():
    with open(state_path, "w", encoding="utf-8") as stream:
        json.dump(state, stream)

def fail(code, message):
    print(message, file=sys.stderr)
    raise SystemExit(code)

readonly = args[0] == "--readonly"
if readonly:
    args = args[1:]
    if state.get("readonly_exit"):
        fail(state["readonly_exit"], "fixture readonly capability refusal")
command = args[0]
if command in {"context", "ping"}:
    if args[1:] != ["--json"]:
        fail(90, "unexpected preflight arguments")
    if command == state.get("preflight_command"):
        fail(state["preflight_exit"], "fixture preflight failure")
    print(json.dumps({"fixture": True, "command": command}))
elif command == "show":
    if args[-1] != "--json":
        fail(90, "show must request JSON")
    state["shows"] = state.get("shows", 0) + 1
    if state.get("change_on_show") == state["shows"]:
        state["issues"][0]["title"] = "Concurrent change"
        state["issues"][0]["revision"] = "concurrent"
    save()
    if state.get("read_exit"):
        fail(state["read_exit"], "fixture read failure")
    if state.get("readback_exit") and state.get("writes", 0):
        fail(state["readback_exit"], "fixture readback failure")
    if state.get("bad_json"):
        print("{not-json")
    else:
        selected = [
            issue for issue in state["issues"]
            if issue["id"] in args[1:-1] and issue["id"] != state.get("omit_id")
        ]
        selected = [
            {**issue, "labels": sorted(issue["labels"])} if "labels" in issue else issue
            for issue in selected
        ]
        print(json.dumps(selected))
elif command == "ready":
    if not readonly or args != ["ready", "--explain", "--json"]:
        fail(90, "unexpected readiness arguments")
    if state.get("ready_exit"):
        fail(state["ready_exit"], "fixture readiness failure")
    if state.get("bad_ready_json"):
        print("{not-json")
    else:
        print(json.dumps(state.get("explanation", {
            "ready": [], "blocked": [],
            "summary": {"total_ready": 0, "total_blocked": 0, "cycle_count": 0},
        })))
elif command == "dep":
    if (
        not readonly or len(args) != 4
        or args[1] not in {"list", "tree"} or args[3] != "--json"
    ):
        fail(90, "unexpected dependency arguments")
    if state.get(args[1] + "_exit"):
        fail(state[args[1] + "_exit"], "fixture dependency " + args[1] + " failure")
    if args[1] + "_payload" in state:
        print(json.dumps(state[args[1] + "_payload"]))
    elif args[1] == "tree":
        issue = next(item for item in state["issues"] if item["id"] == args[2])
        root = {**issue, "depth": 0, "parent_id": "", "truncated": False}
        print(json.dumps(state.get("trees", {}).get(args[2], [root])))
    else:
        print(json.dumps(state.get("dependencies", {}).get(args[2], [])))
elif command in {"update", "note"}:
    state["writes"] = state.get("writes", 0) + 1
    if state["writes"] == state.get("fail_write"):
        save()
        fail(state["write_exit"], "fixture write failure")
    issue = next(item for item in state["issues"] if item["id"] == args[1])
    if state.get("ignore_write"):
        save()
        print(command + " accepted without persistence")
        raise SystemExit(0)
    if command == "note":
        if len(args) == 4 and args[2] == "--file":
            with open(args[3], encoding="utf-8") as stream:
                note = stream.read()
        elif len(args) == 3:
            note = args[2]
        else:
            fail(90, "unexpected note arguments")
        state.setdefault("note_bodies", []).append(note)
        prior = issue.get("notes", "")
        issue["notes"] = prior + ("\n" if prior else "") + note
    else:
        index = 2
        while index < len(args):
            flag, value = args[index:index + 2]
            if flag == "--title":
                title = value.strip()
                if not title:
                    fail(1, "Error: title cannot be empty")
                issue["title"] = title
            elif flag == "--parent":
                issue["parent"] = value or None
            elif flag in {"--if-status", "--if-assignee"}:
                pass
            elif flag in {"--set-labels", "--add-label"}:
                import csv
                import io

                decoded = next(csv.reader(io.StringIO(value))) if value else []
                labels = [] if flag == "--set-labels" else issue.get("labels", [])
                issue["labels"] = list(dict.fromkeys(
                    item.strip() for item in [*labels, *decoded] if item.strip()
                ))
            else:
                fail(90, "unexpected update argument: " + flag)
            index += 2
    issue["revision"] = str(state["writes"] + 1)
    save()
    print(command + " accepted")
else:
    fail(90, "unexpected command: " + command)
"""


def _issue(
    identifier: str = "ag-1",
    *,
    title: str = "Existing title",
    status: str = "open",
    issue_type: str = "task",
    parent: str | None = "ag-epic",
) -> dict[str, object]:
    return {
        "id": identifier,
        "revision": "1",
        "title": title,
        "status": status,
        "issue_type": issue_type,
        "priority": 2,
        "parent": parent,
        "labels": [],
        "owner": "fixture-author",
        "assignee": "fixture-executor",
    }


@dataclass(frozen=True)
class WipCase:
    """Run the packaged processor against a per-test tracker and receipts."""

    script: Path
    converter: Path
    directory: Path
    environment: dict[str, str]

    def seed(self, issues: list[dict[str, object]], **controls: object) -> None:
        """Initialize live records and the requested failure conditions."""
        (self.directory / "state.json").write_text(
            json.dumps({"issues": issues, **controls}), encoding="utf-8"
        )

    def freeze_clock(self) -> None:
        """Make separate runs share a timestamp to exercise receipt uniqueness."""
        date = self.directory / "bin" / "date"
        date.write_text(
            "#!/usr/bin/env bash\n"
            "set -euo pipefail\n"
            '[[ "$#" -eq 1 && "$1" == "-Iseconds" ]]\n'
            "printf '%s\\n' '2026-11-29T00:00:00+00:00'\n",
            encoding="utf-8",
        )
        date.chmod(0o755)

    def inventory(self, issues: list[dict[str, object]]) -> Path:
        """Return the CSV generated from the supplied snapshot."""
        source = self.directory / "inventory.json"
        target = self.directory / "inventory.csv"
        source.write_text(json.dumps(issues), encoding="utf-8")
        u.Cli.run(
            (sys.executable, str(self.converter), str(source), str(target)),
            m.Cli.RunRequest(
                cwd=self.directory,
                env=self.environment,
                inherit_environment=False,
                timeout=10,
            ),
        ).unwrap()
        return target

    def run(self, *arguments: str) -> p.Cli.CommandOutput:
        """Return the CLI result after appending per-mode JSON reports."""
        result = u.Cli.run(
            (
                str(self.script),
                "--json-report",
                str(self.directory / "report.jsonl"),
                *arguments,
            ),
            m.Cli.RunRequest(
                cwd=self.directory,
                env=self.environment,
                inherit_environment=False,
                timeout=30,
                check=False,
            ),
        ).unwrap()
        assert not result.outcome.timed_out, result.stderr
        return result

    def calls(self) -> list[list[str]]:
        """Return tracker invocations in execution order."""
        return [
            json.loads(line)
            for line in (self.directory / "calls.jsonl").read_text().splitlines()
        ]

    def issues(self) -> list[dict[str, object]]:
        """Return the persisted state after the latest tracker operation."""
        return json.loads((self.directory / "state.json").read_text())["issues"]

    def notes(self) -> list[str]:
        """Return note bodies in the order the tracker received them."""
        return json.loads((self.directory / "state.json").read_text())["note_bodies"]

    def reports(self) -> list[dict[str, object]]:
        """Return every mode receipt in publication order."""
        return [
            json.loads(line)
            for line in (self.directory / "report.jsonl").read_text().splitlines()
        ]


@pytest.fixture
def wip_case(governance_bundle: GovernanceBundle, tmp_path: Path) -> WipCase:
    """Return an isolated tracker, environment and call log."""
    skill = next(item for item in governance_bundle.skills if item.name == "wip-beads")
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    bd = fake_bin / "bd"
    # Each tracker request launches a fresh standard-library-only fixture.
    # The packaged processor and its converter still run in the project runtime.
    bd.write_text(f"#!{sys.executable} -S\n{_BD_STUB}", encoding="utf-8")
    bd.chmod(0o755)
    (tmp_path / "calls.jsonl").write_text("", encoding="utf-8")
    environment = {
        key: value
        for key, value in os.environ.items()
        if key not in {"BASH_ENV", "ENV", "parent"}
        and not key.startswith(("BASH_FUNC_", "BD_", "BEADS_", "DOLT_", "GC_"))
    }
    environment["PATH"] = f"{fake_bin}:{environment['PATH']}"
    environment["XDG_STATE_HOME"] = str(tmp_path / "logs")
    environment["WIP_BEADS_TEST_STATE"] = str(tmp_path / "state.json")
    environment["WIP_BEADS_TEST_CALLS"] = str(tmp_path / "calls.jsonl")
    return WipCase(
        skill.directory / "scripts" / "wip-beads.sh",
        skill.directory / "scripts" / "bd_json_to_csv.py",
        tmp_path,
        environment,
    )


@pytest.mark.parametrize("selected", [False, True])
def test_csv_quoting_and_parent_survive_selection(
    wip_case: WipCase, *, selected: bool
) -> None:
    """Round-trip quoted fields and retain the parent with either selection."""
    issue = _issue(title='Title, "quoted"\nnext line', parent="ag-parent")
    wip_case.seed([issue])
    inventory = wip_case.inventory([issue])
    selection = ("--beads", "ag-1") if selected else ()
    result = wip_case.run("--mode", "collect", "--csv", str(inventory), *selection)

    assert result.exit_code == 0, result.stdout + result.stderr
    assert "[SKIP collect]" in result.stdout
    assert wip_case.calls() == [["show", "ag-1", "--json"]]
    assert wip_case.reports()[0]["mutated"] == 0


@pytest.mark.parametrize("mode", ["classify", "align", "unblock", "title", "deferred"])
@pytest.mark.parametrize("explicit_csv", [False, True])
def test_explicit_selection_ignores_unconsumed_inventory(
    wip_case: WipCase, mode: str, *, explicit_csv: bool
) -> None:
    """Read only the sources required by the selected mode."""
    issue = _issue(title="WIP task", status="deferred", issue_type="bug")
    wip_case.seed([issue])
    inventory = wip_case.directory / (
        "unused.csv" if explicit_csv else "wip-beads-open.csv"
    )
    inventory.write_text('id,title\nag-1,"unfinished\n', encoding="utf-8")
    arguments = ["--mode", mode, "--beads", "ag-1"]
    if explicit_csv:
        arguments.extend(("--csv", str(inventory)))
    if mode == "align":
        mapping = wip_case.directory / "map.csv"
        mapping.write_text(
            "bead_id,desired_parent\nag-1,ag-canonical\n", encoding="utf-8"
        )
        arguments.extend(("--map", str(mapping)))
    result = wip_case.run(*arguments)

    assert result.exit_code == 0, result.stdout + result.stderr
    expected_calls = [["show", "ag-1", "--json"]]
    if mode == "unblock":
        expected_calls = [
            ["--readonly", "show", "ag-1", "--json"],
            ["--readonly", "ready", "--explain", "--json"],
            ["--readonly", "dep", "tree", "ag-1", "--json"],
            ["--readonly", "dep", "list", "ag-1", "--json"],
        ]
    assert wip_case.calls() == expected_calls
    assert wip_case.issues() == [issue]
    report = wip_case.reports()[-1]
    assert report["processed"] == 1
    assert report["errors"] == 0
    if mode == "align":
        assert "bd update ag-1 --parent ag-canonical" in result.stdout


def test_classify_uses_current_parent_and_preserves_literal_empty_argument(
    wip_case: WipCase,
) -> None:
    """Clear the parent once and keep the empty argument intact."""
    wip_case.seed([_issue(issue_type="bug", parent="ag-epic")])
    first = wip_case.run("--mode", "classify", "--beads", "ag-1", "--apply")
    second = wip_case.run("--mode", "classify", "--beads", "ag-1", "--apply")

    assert first.exit_code == second.exit_code == 0
    writes = [call for call in wip_case.calls() if call[0] == "update"]
    assert writes == [["update", "ag-1", "--parent", ""]]
    assert wip_case.issues()[0]["parent"] is None
    assert wip_case.reports()[-1]["mutated"] == 0


@pytest.mark.parametrize(
    ("status", "assignee"),
    [
        ("open", 'agent "quoted"\n$(printf W10_ASSIGNEE); `printf ALSO_LITERAL`'),
        ("deferred", ""),
        ("in_progress", None),
    ],
)
def test_title_and_labels_are_literal_and_second_run_is_a_noop(
    wip_case: WipCase,
    status: str,
    assignee: str | None,
) -> None:
    """Preserve literal data and avoid rewriting the normalized record."""
    wip_case.freeze_clock()
    title = 'Preserve "quoted", $(printf W10_LITERAL)'
    labels = [" area:a,b ", 'quote"X"', "semi;colon", "priority:P0", "area:a,b"]
    issue = {**_issue(title=f"WIP {title}", status=status), "labels": labels}
    if assignee is None:
        del issue["assignee"]
    else:
        issue["assignee"] = assignee
    wip_case.seed([issue])
    first = wip_case.run("--mode", "title", "--beads", "ag-1", "--apply")
    second = wip_case.run("--mode", "title", "--beads", "ag-1", "--apply")

    assert first.exit_code == second.exit_code == 0
    calls = wip_case.calls()
    writes = [call for call in calls if call[0] == "update"]
    assert len(writes) == 1
    assert writes[0][:4] == ["update", "ag-1", "--title", title]
    assert writes[0][4] == "--set-labels"
    normalized = ["area:a,b", "priority:P0", 'quote"X"', "semi;colon"]
    assert next(csv.reader(io.StringIO(writes[0][5]))) == normalized
    assert writes[0][6:] == ["--if-status", status, "--if-assignee", assignee or ""]
    assert wip_case.issues()[0]["title"] == title
    assert wip_case.issues()[0]["labels"] == normalized
    assert wip_case.issues()[0]["status"] == status
    assert wip_case.issues()[0].get("assignee", "") == (assignee or "")
    assert calls[:4] == [
        ["context", "--json"],
        ["ping", "--json"],
        ["show", "ag-1", "--json"],
        ["show", "ag-1", "--json"],
    ]
    assert calls[5] == ["show", "ag-1", "--json"]
    assert "[APPLIED title]" in first.stdout
    assert wip_case.reports()[-1]["mutated"] == 0
    assert wip_case.reports()[0]["receipt"] != wip_case.reports()[-1]["receipt"]
    first_receipt = Path(str(wip_case.reports()[0]["receipt"]))
    second_receipt = Path(str(wip_case.reports()[-1]["receipt"]))
    assert first_receipt.name.startswith("2026-11-29T00:00:00+00:00-")
    assert second_receipt.name.startswith("2026-11-29T00:00:00+00:00-")
    assert "[APPLIED title]" in first_receipt.read_text(encoding="utf-8")
    second_text = second_receipt.read_text(encoding="utf-8")
    assert "[APPLIED title]" not in second_text
    assert "[SKIP title]" in second_text


def test_empty_normalized_title_preserves_native_rejection(wip_case: WipCase) -> None:
    """Surface the native empty-title rejection with its command and code."""
    original = _issue(title="WIP ")
    wip_case.seed([original])
    result = wip_case.run("--mode", "title", "--beads", "ag-1", "--apply")

    assert result.exit_code == 1
    assert "Error: title cannot be empty" in result.stdout + result.stderr
    assert "[APPLIED title]" not in result.stdout
    assert wip_case.issues() == [original]
    report = wip_case.reports()[-1]
    assert report["mutated"] == 0
    assert report["errors"] == 1
    failure = report["failure"]
    assert isinstance(failure, dict)
    assert failure["command"] == [
        "bd",
        "update",
        "ag-1",
        "--title",
        "",
        "--if-status",
        "open",
        "--if-assignee",
        "fixture-executor",
    ]
    assert failure["exit"] == 1


@pytest.mark.slow
@pytest.mark.parametrize("apply", [False, True])
def test_all_six_modes_keep_dry_run_reports_and_observed_notes(
    wip_case: WipCase, *, apply: bool
) -> None:
    """Compare mode receipts with the writes or previews they describe."""
    prior_note = "Existing note without a trailing newline"
    live = {
        **_issue(title="[WIP] Deferred task", status="deferred"),
        "notes": prior_note,
    }
    baseline = {**live, "status": "open"}
    wip_case.seed([live])
    inventory = wip_case.inventory([baseline])
    mapping = wip_case.directory / "map.csv"
    with mapping.open("w", newline="", encoding="utf-8") as stream:
        csv.writer(stream).writerows([
            ["bead_id", "desired_parent"],
            ["ag-1", "ag-canonical"],
        ])
    arguments = ("--apply",) if apply else ()
    result = wip_case.run(
        "--mode", "all", "--csv", str(inventory), "--map", str(mapping), *arguments
    )

    assert result.exit_code == 0, result.stdout + result.stderr
    reports = wip_case.reports()
    assert [row["mode"] for row in reports] == [
        "collect",
        "classify",
        "align",
        "unblock",
        "title",
        "deferred",
    ]
    expected_mutations = [1, 0, 1, 0, 1, 1]
    assert [row["mutated"] for row in reports] == expected_mutations
    assert all(row["processed"] == 1 and row["errors"] == 0 for row in reports)
    writes = [call for call in wip_case.calls() if call[0] in {"update", "note"}]
    if apply:
        assert len(writes) == sum(expected_mutations)
        assert wip_case.issues()[0]["parent"] == "ag-canonical"
        assert wip_case.issues()[0]["title"] == "Deferred task"
        notes = wip_case.notes()
        assert wip_case.issues()[0]["notes"] == prior_note + "\n" + "\n".join(notes)
        assert all(
            call[2] == "--file" and not Path(call[3]).exists()
            for call in writes
            if call[0] == "note"
        )
        assert "status open -> deferred" in notes[0]
        assert "receipt=" in notes[0]
        assert "submods" not in notes[0]
        assert "worktrees" not in notes[0]
        assert "Assignee: fixture-executor" in notes[1]
        assert "fixture-author" not in notes[1]
        assert "reavaliado" not in notes[1]
    else:
        assert not writes
        assert [call for call in wip_case.calls() if call[0] != "show"] == [
            ["--readonly", "show", "ag-1", "--json"],
            ["--readonly", "ready", "--explain", "--json"],
            ["--readonly", "dep", "tree", "ag-1", "--json"],
            ["--readonly", "dep", "list", "ag-1", "--json"],
        ]
        assert result.stdout.count("[DRY-RUN ") == sum(expected_mutations)


def _preview_note(wip_case: WipCase, mode: str, stdout: str) -> str:
    prefix = f"  [DRY-RUN {mode}] ag-1: "
    command = next(
        line[len(prefix) :] for line in stdout.splitlines() if line.startswith(prefix)
    )
    decoded = u.Cli.run(
        ("bash", "-c", f"set -- {command}; printf '%s\\0' \"$@\""),
        m.Cli.RunRequest(
            cwd=wip_case.directory,
            env=wip_case.environment,
            inherit_environment=False,
            timeout=10,
            output=c.Cli.ProcessOutputMode.BYTES,
        ),
    ).unwrap()
    tool, verb, identifier, payload, terminator = decoded.stdout_bytes.split(b"\0")
    assert (tool, verb, identifier) == (b"bd", b"note", b"ag-1")
    assert terminator == b""
    return payload.decode("utf-8")


@pytest.mark.parametrize("mode", ["collect", "deferred"])
def test_note_preview_preserves_the_applied_literal_payload(
    wip_case: WipCase, mode: str
) -> None:
    """Compare the exact preview and applied note apart from the receipt."""
    literal = 'multiline "quoted"\n$(printf NOT_EVALUATED); `printf ALSO_LITERAL`'
    issue = {**_issue(status="deferred"), "assignee": literal}
    wip_case.seed([issue])
    wip_case.freeze_clock()
    arguments = ["--mode", mode, "--beads", "ag-1"]
    if mode == "collect":
        inventory = wip_case.inventory([{**issue, "status": "open"}]).rename(
            wip_case.directory / f"{literal}.csv"
        )
        arguments.extend(("--csv", str(inventory)))
    dry_run = wip_case.run(*arguments)

    assert dry_run.exit_code == 0, dry_run.stdout + dry_run.stderr
    assert wip_case.calls() == [["show", "ag-1", "--json"]]
    assert wip_case.issues() == [issue]
    dry_report = wip_case.reports()[-1]
    assert dry_report["mutated"] == 1
    preview = _preview_note(wip_case, mode, dry_run.stdout)
    assert literal in preview
    assert not list((wip_case.directory / "logs" / "wip-beads").glob("note.*"))

    applied = wip_case.run(*arguments, "--apply")

    assert applied.exit_code == 0, applied.stdout + applied.stderr
    preview_text, separator, preview_receipt = preview.rpartition("receipt=")
    assert separator == "receipt="
    assert preview_receipt == f"{dry_report['receipt']}.\n"
    assert wip_case.notes() == [
        f"{preview_text}receipt={wip_case.reports()[-1]['receipt']}.\n"
    ]
    writes = [call for call in wip_case.calls() if call[0] == "note"]
    assert len(writes) == 1
    assert writes[0][2] == "--file"
    assert not Path(writes[0][3]).exists()


@pytest.mark.parametrize(
    ("related_status", "apply"), [("open", False), ("closed", True)]
)
def test_unblock_reports_native_readiness_and_selected_chains_without_a_write(
    wip_case: WipCase,
    related_status: str,
    *,
    apply: bool,
) -> None:
    """Keep native readiness global and dependency detail selection scoped."""
    issues = [_issue(), _issue("ag-2"), _issue("ag-3", status="blocked")]
    ready = {**issues[0], "resolved_blockers": ["ag-blocker"]}
    blocked = {
        **issues[1],
        "blocked_by": [{"id": "ag-active", "status": "open"}],
        "blocked_by_count": 1,
    }
    explanation = {
        "ready": [ready, _issue("ag-outside", title="Unselected ready item")],
        "blocked": [blocked, _issue("ag-hidden", title="Unselected blocked item")],
        "summary": {"total_ready": 2, "total_blocked": 2, "cycle_count": 0},
    }
    dependencies = [
        {"id": "ag-blocker", "status": "closed", "dependency_type": "blocks"},
        {"id": "ag-related", "status": related_status, "dependency_type": "relates-to"},
        {"id": "ag-parent", "status": "closed", "dependency_type": "parent-child"},
    ]
    tree = [
        {**issues[0], "depth": 0, "parent_id": "", "truncated": False},
        *[
            {
                "id": item["id"],
                "status": item["status"],
                "depth": 1,
                "parent_id": "ag-1",
                "edge_from_parent": item["dependency_type"],
                "truncated": False,
            }
            for item in dependencies
            if item["dependency_type"] != "relates-to"
        ],
    ]
    wip_case.seed(
        issues,
        explanation=explanation,
        dependencies={"ag-1": dependencies},
        trees={"ag-1": tree},
    )
    arguments = ("--apply",) if apply else ()
    result = wip_case.run(
        "--mode", "unblock", "--beads", "ag-1,ag-2,ag-3", "--limits", "1", *arguments
    )

    assert result.exit_code == 0, result.stdout + result.stderr
    assert "[unblock] ag-1: status=open; pronto segundo bd ready" in result.stdout
    assert "[unblock] ag-2: status=open; bloqueado segundo bd ready" in result.stdout
    assert (
        "[unblock] ag-3: status=blocked; fora da explicacao nativa; "
        "prontidao nao classificada" in result.stdout
    )
    assert "ag-outside" not in result.stdout
    assert "ag-hidden" not in result.stdout
    for label, expected in [("cadeia", tree), ("relacoes", dependencies)]:
        line = next(
            line
            for line in result.stdout.splitlines()
            if line.startswith(f"  [unblock {label}] ag-1: ")
        )
        assert json.loads(line.partition(": ")[2]) == expected
    line = next(
        line
        for line in result.stdout.splitlines()
        if line.startswith("  [unblock resumo] ")
    )
    assert json.loads(line.partition("] ")[2]) == {
        "global": explanation["summary"],
        "selected": {"total": 3, "total_ready": 1},
    }
    expected_calls = [
        ["--readonly", "show", "ag-1", "ag-2", "ag-3", "--json"],
        ["--readonly", "ready", "--explain", "--json"],
        *[
            ["--readonly", "dep", command, identifier, "--json"]
            for identifier in ["ag-1", "ag-2", "ag-3"]
            for command in ["tree", "list"]
        ],
    ]
    if apply:
        expected_calls[:0] = [
            ["--readonly", "context", "--json"],
            ["--readonly", "ping", "--json"],
        ]
    assert wip_case.calls() == expected_calls
    assert wip_case.issues() == issues
    assert wip_case.reports()[-1]["processed"] == len(issues)
    assert wip_case.reports()[-1]["mutated"] == 0


@pytest.mark.parametrize(
    ("controls", "command"),
    [
        ({"readonly_exit": 27}, ["--readonly", "show", "ag-1", "--json"]),
        ({"ready_exit": 23}, ["--readonly", "ready", "--explain", "--json"]),
        ({"tree_exit": 24}, ["--readonly", "dep", "tree", "ag-1", "--json"]),
        ({"list_exit": 25}, ["--readonly", "dep", "list", "ag-1", "--json"]),
    ],
)
def test_unblock_preserves_native_refusals_without_a_writable_fallback(
    wip_case: WipCase, controls: dict[str, int], command: list[str]
) -> None:
    """Retain native errors and issue only read-only queries."""
    issue = _issue(status="blocked")
    wip_case.seed([issue], **controls)
    result = wip_case.run("--mode", "unblock", "--beads", "ag-1")

    assert result.exit_code == next(iter(controls.values()))
    assert wip_case.calls()[-1] == command
    assert all(call[0] == "--readonly" for call in wip_case.calls())
    assert "[unblock resumo]" not in result.stdout
    assert wip_case.issues() == [issue]
    report = wip_case.reports()[-1]
    assert report["errors"] == 1
    assert report["mutated"] == 0
    failure = report["failure"]
    assert isinstance(failure, dict)
    assert failure["command"] == ["bd", *command]
    assert failure["exit"] == result.exit_code


@pytest.mark.parametrize(
    "controls",
    [
        {"bad_ready_json": True},
        {"explanation": {"ready": [], "blocked": []}},
        {
            "explanation": {
                "ready": [_issue()],
                "blocked": [],
                "summary": {"total_ready": 0, "total_blocked": 0},
            }
        },
        {"tree_payload": {}},
        {"list_payload": {}},
    ],
)
def test_unblock_rejects_missing_or_invalid_native_report_data(
    wip_case: WipCase, controls: dict[str, object]
) -> None:
    """Reject incomplete readiness evidence before producing a summary."""
    issue = _issue()
    wip_case.seed([issue], **controls)
    result = wip_case.run("--mode", "unblock", "--beads", "ag-1")

    assert result.exit_code != 0
    assert "[unblock resumo]" not in result.stdout
    assert not any(
        line.startswith("  [unblock] ag-1: ") for line in result.stdout.splitlines()
    )
    assert wip_case.issues() == [issue]
    report = wip_case.reports()[-1]
    assert report["errors"] == 1
    assert report["mutated"] == 0
    failure = report["failure"]
    assert isinstance(failure, dict)
    assert failure["command"][0] == "jq"
    assert failure["exit"] == result.exit_code


@pytest.mark.parametrize(
    "controls",
    [{"read_exit": 23}, {"bad_json": True}, {"omit_id": "ag-1"}],
)
def test_invalid_read_stops_before_any_write_with_a_failure_receipt(
    wip_case: WipCase, controls: dict[str, object]
) -> None:
    """Record failed reads and stop before sending any updates."""
    wip_case.seed([_issue(title="WIP title")], **controls)
    result = wip_case.run("--mode", "title", "--beads", "ag-1", "--apply")

    assert result.exit_code != 0
    if "read_exit" in controls:
        assert result.exit_code == controls["read_exit"]
        assert "fixture read failure" in result.stdout + result.stderr
    assert not any(call[0] in {"update", "note"} for call in wip_case.calls())
    report = wip_case.reports()[-1]
    assert report["errors"] == 1
    assert report["mutated"] == 0
    failure = report["failure"]
    assert isinstance(failure, dict)
    assert failure["exit"] == result.exit_code
    assert failure["command"][0] in {"bd", "jq"}


def test_preflight_failure_precedes_inventory_and_writes(wip_case: WipCase) -> None:
    """Stop at the failed ping before inventory or mutation."""
    ping_exit = 17
    wip_case.seed(
        [_issue(title="WIP title")], preflight_command="ping", preflight_exit=ping_exit
    )
    result = wip_case.run("--mode", "title", "--beads", "ag-1", "--apply")

    assert result.exit_code == ping_exit
    assert wip_case.calls() == [["context", "--json"], ["ping", "--json"]]
    assert wip_case.reports()[-1]["errors"] == 1


def test_write_failure_preserves_exit_and_stops_later_beads(
    wip_case: WipCase,
) -> None:
    """Preserve the failed update code and leave later records untouched."""
    write_exit = 37
    wip_case.seed(
        [_issue(f"ag-{number}", issue_type="bug") for number in range(1, 4)],
        fail_write=2,
        write_exit=write_exit,
    )
    result = wip_case.run(
        "--mode", "classify", "--beads", "ag-1,ag-2,ag-3", "--limits", "2", "--apply"
    )

    assert result.exit_code == write_exit
    writes = [call for call in wip_case.calls() if call[0] == "update"]
    assert [call[1] for call in writes] == ["ag-1", "ag-2"]
    assert result.stdout.count("[APPLIED classify]") == 1
    report = wip_case.reports()[-1]
    assert report["processed"] == len(writes)
    assert report["mutated"] == 1
    assert report["errors"] == 1
    failure = report["failure"]
    assert isinstance(failure, dict)
    assert failure["command"] == ["bd", "update", "ag-2", "--parent", ""]
    assert failure["exit"] == write_exit


def test_readback_failure_reports_the_acknowledged_write(wip_case: WipCase) -> None:
    """Distinguish an acknowledged update from failed verification."""
    readback_exit = 29
    wip_case.seed([_issue(title="WIP title")], readback_exit=readback_exit)
    result = wip_case.run("--mode", "title", "--beads", "ag-1", "--apply")

    assert result.exit_code == readback_exit
    assert wip_case.issues()[0]["title"] == "title"
    assert "[APPLIED title]" not in result.stdout
    report = wip_case.reports()[-1]
    assert report["mutated"] == 1
    assert report["errors"] == 1
    failure = report["failure"]
    assert isinstance(failure, dict)
    assert failure["effect"] == "write_succeeded_readback_failed"
    assert failure["command"] == ["bd", "show", "ag-1", "--json"]


def test_title_propagates_guard_refusal_without_writes(
    wip_case: WipCase,
) -> None:
    """Keep the optimistic guard and propagate its rejection unchanged."""
    issues = [_issue("ag-1", title="WIP title"), _issue("ag-2", title="WIP later")]
    guard_exit = 13
    wip_case.seed(issues, fail_write=1, write_exit=guard_exit)
    result = wip_case.run("--mode", "title", "--beads", "ag-1,ag-2", "--apply")

    assert result.exit_code == guard_exit
    assert "[APPLIED " not in result.stdout
    assert wip_case.issues() == issues
    command = [
        "update",
        "ag-1",
        "--title",
        "title",
        "--if-status",
        "open",
        "--if-assignee",
        "fixture-executor",
    ]
    assert [call for call in wip_case.calls() if call[0] == "update"] == [command]
    assert wip_case.calls()[-1] == command
    report = wip_case.reports()[-1]
    assert report["processed"] == 1
    assert report["mutated"] == 0
    assert report["errors"] == 1
    failure = report["failure"]
    assert isinstance(failure, dict)
    assert failure["command"] == ["bd", *command]
    assert failure["exit"] == guard_exit
    assert failure["effect"] == "write_outcome_unknown"


@pytest.mark.parametrize("mode", ["title", "collect"])
def test_write_acknowledgement_without_persistence_is_not_applied(
    wip_case: WipCase, mode: str
) -> None:
    """Require the live postcondition before claiming an applied change."""
    issue = _issue(title="WIP title", status="in_progress")
    wip_case.seed([issue], ignore_write=True)
    arguments = ["--mode", mode, "--beads", "ag-1", "--apply"]
    if mode == "collect":
        inventory = wip_case.inventory([{**issue, "status": "open"}])
        arguments.extend(("--csv", str(inventory)))
    result = wip_case.run(*arguments)

    assert result.exit_code != 0
    assert "[APPLIED " not in result.stdout
    failure = wip_case.reports()[-1]["failure"]
    assert isinstance(failure, dict)
    assert failure["effect"] == "write_succeeded_postcondition_failed"
    assert all(
        not Path(call[3]).exists() for call in wip_case.calls() if call[0] == "note"
    )


def test_observed_concurrent_change_stops_the_stale_intent(wip_case: WipCase) -> None:
    """Reject stale intent when the second read observes a new revision."""
    wip_case.seed([_issue(title="WIP title")], change_on_show=2)
    result = wip_case.run("--mode", "title", "--beads", "ag-1", "--apply")

    assert result.exit_code != 0
    assert "mudou desde o snapshot" in result.stdout
    assert not any(call[0] in {"update", "note"} for call in wip_case.calls())
    assert wip_case.issues()[0]["title"] == "Concurrent change"


@pytest.mark.parametrize(
    "arguments",
    [
        ("--limits", "0"),
        ("--limits", "-1"),
        ("--limits", "not-a-number"),
        ("--mode", "unknown"),
        ("--limits",),
    ],
)
def test_invalid_cli_input_stops_before_bd(
    wip_case: WipCase, arguments: tuple[str, ...]
) -> None:
    """Reject malformed options before contacting the tracker."""
    wip_case.seed([_issue()])
    result = wip_case.run("--beads", "ag-1", *arguments)

    assert result.exit_code != 0
    assert not wip_case.calls()


@pytest.mark.parametrize(
    "content",
    [
        (
            "id,title,status,issue_type,priority,parent_id,labels,dep_count\n"
            'ag-1,"unfinished,open,task,2,ag-epic,,0\n'
        ),
        "id,title,status\nag-1,title,open\n",
    ],
)
@pytest.mark.parametrize("mode", ["collect", "all"])
@pytest.mark.parametrize("selected", [False, True])
def test_malformed_csv_is_rejected_before_bd(
    wip_case: WipCase, content: str, mode: str, *, selected: bool
) -> None:
    """Validate CSV structure before running any tracker command."""
    wip_case.seed([_issue()])
    source = wip_case.directory / "bad.csv"
    source.write_text(content, encoding="utf-8")
    selection = ("--beads", "ag-1") if selected else ()
    result = wip_case.run("--mode", mode, "--csv", str(source), *selection, "--apply")

    assert result.exit_code != 0
    assert not wip_case.calls()


@pytest.mark.slow
def test_preloading_is_bounded_to_the_requested_ids(wip_case: WipCase) -> None:
    """Split a selection one item above the native batch limit."""
    issues = [_issue(f"ag-{number}") for number in range(201)]
    wip_case.seed(issues)
    ids = ",".join(str(issue["id"]) for issue in issues)
    result = wip_case.run("--mode", "classify", "--beads", ids)

    assert result.exit_code == 0, result.stdout + result.stderr
    calls = wip_case.calls()
    batch_sizes = [200, 1]
    assert len(calls) == len(batch_sizes)
    assert all(call[0] == "show" and call[-1] == "--json" for call in calls)
    assert [len(call[1:-1]) for call in calls] == batch_sizes
    assert [identifier for call in calls for identifier in call[1:-1]] == [
        issue["id"] for issue in issues
    ]
    assert wip_case.reports()[-1]["processed"] == len(issues)
