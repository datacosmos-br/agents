# Copyright (c) 2026 Datacosmos.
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
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest

from agents_governance import GovernanceBundle

_BD_STUB = r"""#!/usr/bin/env python3
import csv
import io
import json
import os
import sys
from pathlib import Path

state_path = Path(os.environ["WIP_BEADS_TEST_STATE"])
calls_path = Path(os.environ["WIP_BEADS_TEST_CALLS"])
args = sys.argv[1:]
with calls_path.open("a", encoding="utf-8") as stream:
    stream.write(json.dumps(args) + "\n")
state = json.loads(state_path.read_text(encoding="utf-8"))

def save():
    state_path.write_text(json.dumps(state), encoding="utf-8")

def fail(code, message):
    print(message, file=sys.stderr)
    raise SystemExit(code)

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
elif command == "dep":
    if len(args) != 4 or args[1] != "list" or args[3] != "--json":
        fail(90, "unexpected dependency arguments")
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
            note = Path(args[3]).read_text(encoding="utf-8")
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
            elif flag in {"--set-labels", "--add-label"}:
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
    labels: list[str] | None = None,
) -> dict[str, object]:
    return {
        "id": identifier,
        "revision": "1",
        "title": title,
        "status": status,
        "issue_type": issue_type,
        "priority": 2,
        "parent": parent,
        "labels": [] if labels is None else labels,
        "owner": "fixture-author",
        "assignee": "fixture-executor",
    }


@dataclass(frozen=True)
class WipCase:
    script: Path
    converter: Path
    directory: Path
    environment: dict[str, str]

    def seed(self, issues: list[dict[str, object]], **controls: object) -> None:
        (self.directory / "state.json").write_text(
            json.dumps({"issues": issues, **controls}), encoding="utf-8"
        )

    def freeze_clock(self) -> None:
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
        source = self.directory / "inventory.json"
        target = self.directory / "inventory.csv"
        source.write_text(json.dumps(issues), encoding="utf-8")
        subprocess.run(
            (sys.executable, str(self.converter), str(source), str(target)),
            cwd=self.directory,
            env=self.environment,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        return target

    def run(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            (
                str(self.script),
                "--json-report",
                str(self.directory / "report.jsonl"),
                *arguments,
            ),
            cwd=self.directory,
            env=self.environment,
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )

    def calls(self) -> list[list[str]]:
        return [
            json.loads(line)
            for line in (self.directory / "calls.jsonl").read_text().splitlines()
        ]

    def issues(self) -> list[dict[str, object]]:
        return json.loads((self.directory / "state.json").read_text())["issues"]

    def notes(self) -> list[str]:
        return json.loads((self.directory / "state.json").read_text())["note_bodies"]

    def reports(self) -> list[dict[str, object]]:
        return [
            json.loads(line)
            for line in (self.directory / "report.jsonl").read_text().splitlines()
        ]


@pytest.fixture
def wip_case(governance_bundle: GovernanceBundle, tmp_path: Path) -> WipCase:
    skill = next(item for item in governance_bundle.skills if item.name == "wip-beads")
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    bd = fake_bin / "bd"
    bd.write_text(_BD_STUB, encoding="utf-8")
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
    issue = _issue(title='Title, "quoted"\nnext line', parent="ag-parent")
    wip_case.seed([issue])
    inventory = wip_case.inventory([issue])
    selection = ("--beads", "ag-1") if selected else ()
    result = wip_case.run("--mode", "collect", "--csv", str(inventory), *selection)

    assert result.returncode == 0, result.stdout + result.stderr
    assert "[SKIP collect]" in result.stdout
    assert wip_case.calls() == [["show", "ag-1", "--json"]]
    assert wip_case.reports()[0]["mutated"] == 0


@pytest.mark.parametrize("mode", ["classify", "align", "unblock", "title", "deferred"])
@pytest.mark.parametrize("explicit_csv", [False, True])
def test_explicit_selection_ignores_unconsumed_inventory(
    wip_case: WipCase, mode: str, *, explicit_csv: bool
) -> None:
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

    assert result.returncode == 0, result.stdout + result.stderr
    assert wip_case.calls() == [["show", "ag-1", "--json"]]
    assert wip_case.issues() == [issue]
    report = wip_case.reports()[-1]
    assert report["processed"] == 1 and report["errors"] == 0
    if mode == "align":
        assert "bd update ag-1 --parent ag-canonical" in result.stdout


def test_classify_uses_current_parent_and_preserves_literal_empty_argument(
    wip_case: WipCase,
) -> None:
    wip_case.seed([_issue(issue_type="bug", parent="ag-epic")])
    first = wip_case.run("--mode", "classify", "--beads", "ag-1", "--apply")
    second = wip_case.run("--mode", "classify", "--beads", "ag-1", "--apply")

    assert first.returncode == second.returncode == 0
    writes = [call for call in wip_case.calls() if call[0] == "update"]
    assert writes == [["update", "ag-1", "--parent", ""]]
    assert wip_case.issues()[0]["parent"] is None
    assert wip_case.reports()[-1]["mutated"] == 0


def test_title_and_labels_are_literal_and_second_run_is_a_noop(
    wip_case: WipCase,
) -> None:
    wip_case.freeze_clock()
    title = 'Preserve "quoted", $(printf W10_LITERAL)'
    labels = [" area:a,b ", 'quote"X"', "semi;colon", "priority:P0", "area:a,b"]
    wip_case.seed([_issue(title=f"WIP {title}", labels=labels)])
    first = wip_case.run("--mode", "title", "--beads", "ag-1", "--apply")
    second = wip_case.run("--mode", "title", "--beads", "ag-1", "--apply")

    assert first.returncode == second.returncode == 0
    calls = wip_case.calls()
    writes = [call for call in calls if call[0] == "update"]
    assert len(writes) == 1
    assert writes[0][:4] == ["update", "ag-1", "--title", title]
    assert writes[0][4] == "--set-labels"
    normalized = ["area:a,b", "priority:P0", 'quote"X"', "semi;colon"]
    assert next(csv.reader(io.StringIO(writes[0][5]))) == normalized
    assert wip_case.issues()[0]["title"] == title
    assert wip_case.issues()[0]["labels"] == normalized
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
    assert "[APPLIED title]" in first_receipt.read_text()
    assert "[APPLIED title]" not in second_receipt.read_text()
    assert "[SKIP title]" in second_receipt.read_text()


def test_empty_normalized_title_preserves_native_rejection(wip_case: WipCase) -> None:
    original = _issue(title="WIP ")
    wip_case.seed([original])
    result = wip_case.run("--mode", "title", "--beads", "ag-1", "--apply")

    assert result.returncode == 1
    assert "Error: title cannot be empty" in result.stdout + result.stderr
    assert "[APPLIED title]" not in result.stdout
    assert wip_case.issues() == [original]
    report = wip_case.reports()[-1]
    assert report["mutated"] == 0 and report["errors"] == 1
    failure = report["failure"]
    assert isinstance(failure, dict)
    assert failure["command"] == ["bd", "update", "ag-1", "--title", ""]
    assert failure["exit"] == 1


@pytest.mark.parametrize("apply", [False, True])
def test_all_six_modes_keep_dry_run_reports_and_observed_notes(
    wip_case: WipCase, *, apply: bool
) -> None:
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
        csv.writer(stream).writerows(
            [["bead_id", "desired_parent"], ["ag-1", "ag-canonical"]]
        )
    arguments = ("--apply",) if apply else ()
    result = wip_case.run(
        "--mode", "all", "--csv", str(inventory), "--map", str(mapping), *arguments
    )

    assert result.returncode == 0, result.stdout + result.stderr
    reports = wip_case.reports()
    assert [row["mode"] for row in reports] == [
        "collect",
        "classify",
        "align",
        "unblock",
        "title",
        "deferred",
    ]
    assert [row["mutated"] for row in reports] == [1, 0, 1, 0, 1, 1]
    assert all(row["processed"] == 1 and row["errors"] == 0 for row in reports)
    writes = [call for call in wip_case.calls() if call[0] in {"update", "note"}]
    if apply:
        assert len(writes) == 4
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
        assert "submods" not in notes[0] and "worktrees" not in notes[0]
        assert "Assignee: fixture-executor" in notes[1]
        assert "fixture-author" not in notes[1]
        assert "reavaliado" not in notes[1]
    else:
        assert not writes
        assert all(call[0] == "show" for call in wip_case.calls())
        assert result.stdout.count("[DRY-RUN ") == 4


@pytest.mark.parametrize("mode", ["collect", "deferred"])
def test_note_preview_preserves_the_applied_literal_payload(
    wip_case: WipCase, mode: str
) -> None:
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

    assert dry_run.returncode == 0, dry_run.stdout + dry_run.stderr
    assert wip_case.calls() == [["show", "ag-1", "--json"]]
    assert wip_case.issues() == [issue]
    dry_report = wip_case.reports()[-1]
    assert dry_report["mutated"] == 1
    prefix = f"  [DRY-RUN {mode}] ag-1: "
    command = next(
        line[len(prefix) :]
        for line in dry_run.stdout.splitlines()
        if line.startswith(prefix)
    )
    decoded = subprocess.run(
        ("bash", "-c", f"set -- {command}; printf '%s\\0' \"$@\""),
        cwd=wip_case.directory,
        env=wip_case.environment,
        capture_output=True,
        check=True,
        timeout=10,
    )
    argv = decoded.stdout.split(b"\0")
    assert len(argv) == 5 and argv[-1] == b""
    assert argv[:3] == [b"bd", b"note", b"ag-1"]
    preview = argv[3].decode("utf-8")
    assert literal in preview
    assert not list((wip_case.directory / "logs" / "wip-beads").glob("note.*"))

    applied = wip_case.run(*arguments, "--apply")

    assert applied.returncode == 0, applied.stdout + applied.stderr
    notes = wip_case.notes()
    assert len(notes) == 1
    preview_text, preview_separator, preview_receipt = preview.rpartition("receipt=")
    applied_text, applied_separator, applied_receipt = notes[0].rpartition("receipt=")
    assert preview_text == applied_text
    assert preview_separator == applied_separator == "receipt="
    assert preview_receipt == f"{dry_report['receipt']}.\n"
    assert applied_receipt == f"{wip_case.reports()[-1]['receipt']}.\n"
    writes = [call for call in wip_case.calls() if call[0] == "note"]
    assert len(writes) == 1 and writes[0][2] == "--file"
    assert not Path(writes[0][3]).exists()


@pytest.mark.parametrize("related_status", ["open", "closed"])
def test_unblock_reports_current_dependencies_without_a_write(
    wip_case: WipCase,
    related_status: str,
) -> None:
    dependencies = [
        {"id": "ag-blocker", "status": "closed", "dependency_type": "blocks"},
        {"id": "ag-related", "status": related_status, "dependency_type": "relates-to"},
        {"id": "ag-parent", "status": "closed", "dependency_type": "parent-child"},
    ]
    wip_case.seed(
        [_issue(status="blocked")],
        dependencies={"ag-1": dependencies},
    )
    result = wip_case.run("--mode", "unblock", "--beads", "ag-1")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "3 relacoes observadas; prontidao nao avaliada" in result.stdout
    observed = [
        json.loads(line.partition(": ")[2])
        for line in result.stdout.splitlines()
        if line.startswith("  [unblock] ag-1: {")
    ]
    assert observed == dependencies
    assert "pode desbloquear" not in result.stdout
    assert "blockers fechados" not in result.stdout
    assert "destravavel" not in result.stdout
    assert wip_case.calls() == [
        ["show", "ag-1", "--json"],
        ["dep", "list", "ag-1", "--json"],
    ]


@pytest.mark.parametrize(
    "controls",
    [{"read_exit": 23}, {"bad_json": True}, {"omit_id": "ag-1"}],
)
def test_invalid_read_stops_before_any_write_with_a_failure_receipt(
    wip_case: WipCase, controls: dict[str, object]
) -> None:
    wip_case.seed([_issue(title="WIP title")], **controls)
    result = wip_case.run("--mode", "title", "--beads", "ag-1", "--apply")

    assert result.returncode != 0
    if "read_exit" in controls:
        assert result.returncode == controls["read_exit"]
        assert "fixture read failure" in result.stdout + result.stderr
    assert not any(call[0] in {"update", "note"} for call in wip_case.calls())
    report = wip_case.reports()[-1]
    assert report["errors"] == 1
    assert report["mutated"] == 0
    failure = report["failure"]
    assert isinstance(failure, dict)
    assert failure["exit"] == result.returncode
    assert failure["command"][0] in {"bd", "jq"}


def test_preflight_failure_precedes_inventory_and_writes(wip_case: WipCase) -> None:
    wip_case.seed(
        [_issue(title="WIP title")], preflight_command="ping", preflight_exit=17
    )
    result = wip_case.run("--mode", "title", "--beads", "ag-1", "--apply")

    assert result.returncode == 17
    assert wip_case.calls() == [["context", "--json"], ["ping", "--json"]]
    assert wip_case.reports()[-1]["errors"] == 1


def test_write_failure_preserves_exit_and_stops_later_beads(
    wip_case: WipCase,
) -> None:
    wip_case.seed(
        [_issue(f"ag-{number}", issue_type="bug") for number in range(1, 4)],
        fail_write=2,
        write_exit=37,
    )
    result = wip_case.run(
        "--mode", "classify", "--beads", "ag-1,ag-2,ag-3", "--limits", "2", "--apply"
    )

    assert result.returncode == 37
    writes = [call for call in wip_case.calls() if call[0] == "update"]
    assert [call[1] for call in writes] == ["ag-1", "ag-2"]
    assert result.stdout.count("[APPLIED classify]") == 1
    report = wip_case.reports()[-1]
    assert report["processed"] == 2
    assert report["mutated"] == 1 and report["errors"] == 1
    failure = report["failure"]
    assert isinstance(failure, dict)
    assert failure["command"] == ["bd", "update", "ag-2", "--parent", ""]
    assert failure["exit"] == 37


def test_readback_failure_reports_the_acknowledged_write(wip_case: WipCase) -> None:
    wip_case.seed([_issue(title="WIP title")], readback_exit=29)
    result = wip_case.run("--mode", "title", "--beads", "ag-1", "--apply")

    assert result.returncode == 29
    assert wip_case.issues()[0]["title"] == "title"
    assert "[APPLIED title]" not in result.stdout
    report = wip_case.reports()[-1]
    assert report["mutated"] == 1 and report["errors"] == 1
    failure = report["failure"]
    assert isinstance(failure, dict)
    assert failure["effect"] == "write_succeeded_readback_failed"
    assert failure["command"] == ["bd", "show", "ag-1", "--json"]


@pytest.mark.parametrize("mode", ["title", "collect"])
def test_write_acknowledgement_without_persistence_is_not_applied(
    wip_case: WipCase, mode: str
) -> None:
    issue = _issue(title="WIP title", status="in_progress")
    wip_case.seed([issue], ignore_write=True)
    arguments = ["--mode", mode, "--beads", "ag-1", "--apply"]
    if mode == "collect":
        inventory = wip_case.inventory([{**issue, "status": "open"}])
        arguments.extend(("--csv", str(inventory)))
    result = wip_case.run(*arguments)

    assert result.returncode != 0
    assert "[APPLIED " not in result.stdout
    failure = wip_case.reports()[-1]["failure"]
    assert isinstance(failure, dict)
    assert failure["effect"] == "write_succeeded_postcondition_failed"
    assert all(
        not Path(call[3]).exists() for call in wip_case.calls() if call[0] == "note"
    )


def test_observed_concurrent_change_stops_the_stale_intent(wip_case: WipCase) -> None:
    wip_case.seed([_issue(title="WIP title")], change_on_show=2)
    result = wip_case.run("--mode", "title", "--beads", "ag-1", "--apply")

    assert result.returncode != 0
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
    wip_case.seed([_issue()])
    result = wip_case.run("--beads", "ag-1", *arguments)

    assert result.returncode != 0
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
    wip_case.seed([_issue()])
    source = wip_case.directory / "bad.csv"
    source.write_text(content, encoding="utf-8")
    selection = ("--beads", "ag-1") if selected else ()
    result = wip_case.run("--mode", mode, "--csv", str(source), *selection, "--apply")

    assert result.returncode != 0
    assert not wip_case.calls()


def test_preloading_is_bounded_to_the_requested_ids(wip_case: WipCase) -> None:
    issues = [_issue(f"ag-{number}") for number in range(201)]
    wip_case.seed(issues)
    ids = ",".join(str(issue["id"]) for issue in issues)
    result = wip_case.run("--mode", "unblock", "--beads", ids)

    assert result.returncode == 0, result.stdout + result.stderr
    calls = wip_case.calls()
    assert len(calls) == 2
    assert all(call[0] == "show" and call[-1] == "--json" for call in calls)
    assert [len(call[1:-1]) for call in calls] == [200, 1]
    assert [identifier for call in calls for identifier in call[1:-1]] == [
        issue["id"] for issue in issues
    ]
    assert wip_case.reports()[-1]["processed"] == 201
