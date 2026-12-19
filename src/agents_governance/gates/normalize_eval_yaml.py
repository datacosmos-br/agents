# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Normalize evaluation YAML EOFs."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Literal, cast

from agents_governance.gates.strict_subprocess import run_main

_MODES = frozenset({"apply", "check"})


def run(mode: Literal["apply", "check"]) -> None:
    """Check or apply the canonical trailing newline on evaluation files.

    Raises:
        ValueError: A mode, input path or checked document is invalid.

    """
    if mode not in _MODES:
        msg = "EVAL_YAML_MODE must equal apply or check"
        raise ValueError(msg)
    repository = Path(__file__).resolve().parents[3]
    eval_root = repository / "evals"
    for path in sorted(eval_root.rglob("*.yaml")):
        if path.is_symlink() or not path.is_file():
            msg = f"evaluation YAML must be a physical file: {path}"
            raise ValueError(msg)
        source = path.read_text(encoding="utf-8")
        normalized = f"{source.strip()}\n"
        if source == normalized:
            continue
        if mode == "check":
            relative = path.relative_to(repository)
            msg = f"evaluation YAML is not normalized: {relative}"
            raise ValueError(msg)
        path.write_text(normalized, encoding="utf-8")


def main() -> None:
    """Check or apply evaluation YAML normalization using EVAL_YAML_MODE.

    Raises:
        ValueError: EVAL_YAML_MODE is invalid.

    """
    mode = os.environ.get("EVAL_YAML_MODE", "apply")
    if mode not in _MODES:
        msg = "EVAL_YAML_MODE must equal apply or check"
        raise ValueError(msg)
    run(cast(Literal["apply", "check"], mode))


if __name__ == "__main__":
    run_main(main)
