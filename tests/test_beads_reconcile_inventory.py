# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Exercise the Beads reconciliation script through its public skill resource."""

from __future__ import annotations

import csv
import io
import json
import os
import shlex
from pathlib import Path

from flext_infra import m, p, u

from agents_governance import GovernanceBundle


def _issue(identifier: str, *, status: str = "open") -> dict[str, object]:
    return {
        "id": identifier,
        "revision": 1,
        "status": status,
        "priority": 2,
        "issue_type": "task",
        "title": f"Reconcile {identifier}",
        "parent": None,
        "assignee": None,
        "defer_until": None,
        "labels": [],
        "description": "A complete public behavior fixture for reconciliation output.",
    }


def _run(
    governance_bundle: GovernanceBundle,
    tmp_path: Path,
    inventory: object,
    *selection: str,
) -> p.Cli.CommandOutput:
    skill = next(item for item in governance_bundle.skills if item.name == "wip-beads")
    script = skill.directory / "scripts" / "reconcile-inventory.sh"
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    bd = fake_bin / "bd"
    payload = shlex.quote(json.dumps(inventory))
    bd.write_text(
        "#!/usr/bin/env bash\n"
        "set -euo pipefail\n"
        '[[ "$*" == "list --all --limit 0 --flat --json" ]]\n'
        f"printf '%s\\n' {payload}\n",
        encoding="utf-8",
    )
    bd.chmod(0o755)
    environment = {k: v for k, v in os.environ.items() if k != "BASH_ENV"}
    environment["PATH"] = f"{fake_bin}:{environment['PATH']}"
    repository = Path(__file__).resolve().parents[1]
    return u.Cli.run(
        (
            str(script),
            "--limit",
            "0",
            "--integration",
            "HEAD",
            "--dry-run",
            *selection,
        ),
        m.Cli.RunRequest(
            cwd=repository, env=environment, inherit_environment=False, check=False
        ),
    ).unwrap()


def _rows(result: p.Cli.CommandOutput) -> list[dict[str, str]]:
    assert result.exit_code == 0, result.stderr
    return list(csv.DictReader(io.StringIO(result.stdout)))


def test_selected_existing_bead_is_the_only_csv_row(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Select a single existing bead from a larger inventory."""
    result = _run(
        governance_bundle,
        tmp_path,
        [_issue("ag-1"), _issue("ag-2")],
        "--beads",
        "ag-2",
    )

    assert [row["id"] for row in _rows(result)] == ["ag-2"]


def test_repeated_and_comma_separated_ids_are_selected_once(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Deduplicate IDs across options and preserve inventory order."""
    result = _run(
        governance_bundle,
        tmp_path,
        [_issue("ag-1"), _issue("ag-2"), _issue("ag-3")],
        "--beads",
        "ag-2,ag-1",
        "--beads",
        "ag-2",
    )

    assert [row["id"] for row in _rows(result)] == ["ag-1", "ag-2"]


def test_unknown_selected_id_fails_without_csv(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Reject a missing ID before emitting a partial inventory."""
    result = _run(
        governance_bundle,
        tmp_path,
        [_issue("ag-1")],
        "--beads",
        "ag-missing",
    )

    assert result.exit_code != 0
    assert not result.stdout
    assert "unknown bead IDs: ag-missing" in result.stderr


def test_empty_selection_includes_every_non_closed_bead(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Include all open records and omit closed ones by default."""
    result = _run(
        governance_bundle,
        tmp_path,
        [_issue("ag-1"), _issue("ag-2"), _issue("ag-closed", status="closed")],
    )

    assert [row["id"] for row in _rows(result)] == ["ag-1", "ag-2"]


def test_object_shaped_bd_list_payload_is_rejected(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Reject a wrapped inventory instead of producing empty CSV."""
    result = _run(
        governance_bundle,
        tmp_path,
        {"issues": [_issue("ag-1")]},
    )

    assert result.exit_code != 0
    assert not result.stdout
    assert "bd list JSON must be an array" in result.stderr


def test_requested_id_lookup_does_not_index_the_requested_array_as_an_object(
    governance_bundle: GovernanceBundle, tmp_path: Path
) -> None:
    """Resolve the requested ID against the native array response."""
    result = _run(
        governance_bundle,
        tmp_path,
        [_issue("ag-regression")],
        "--beads",
        "ag-regression",
    )

    assert [row["id"] for row in _rows(result)] == ["ag-regression"]
    assert 'Cannot index array with string "id"' not in result.stderr
