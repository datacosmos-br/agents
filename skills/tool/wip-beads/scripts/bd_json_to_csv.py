#!/usr/bin/env python3
# Copyright (c) 2026 Datacosmos (modifications). All rights reserved.
# SPDX-License-Identifier: MIT
"""Convert `bd list --json` output to the wip-beads CSV input contract."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

_EXPECTED_ARGC = 3
COLUMNS = [
    "id",
    "title",
    "status",
    "issue_type",
    "priority",
    "parent_id",
    "labels",
    "dep_count",
]


def main() -> None:
    """Write the issue rows in the column order consumed by WIP.

    Raises:
        SystemExit: The input and output paths were not supplied.

    """
    if len(sys.argv) != _EXPECTED_ARGC:
        msg = "usage: bd_json_to_csv.py <bd-list.json> <wip-beads.csv>"
        raise SystemExit(msg)
    source = Path(sys.argv[1])
    target = Path(sys.argv[2])
    data = json.loads(source.read_text(encoding="utf-8"))
    rows = [
        [
            bead["id"],
            bead["title"],
            bead["status"],
            bead["issue_type"],
            bead["priority"],
            bead.get("parent") or "",
            "|".join(bead.get("labels", [])),
            bead.get("dependency_count", 0),
        ]
        for bead in data
    ]
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(COLUMNS)
        writer.writerows(rows)


if __name__ == "__main__":
    main()
