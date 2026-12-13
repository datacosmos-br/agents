# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Validate Python source and skill resources from the canonical inventory."""

from __future__ import annotations

import os
from pathlib import Path
from typing import TYPE_CHECKING

from agents_governance import GovernanceBundle

if TYPE_CHECKING or __package__:
    from tools.strict_subprocess import run_main, run_strict
else:
    from strict_subprocess import run_main, run_strict


def main() -> None:
    """Run the requested operation over every executable Python resource.

    Raises:
        ValueError: The inventory is empty or the operation is unsupported.

    """
    root = Path(__file__).resolve().parent.parent
    bundle = GovernanceBundle.load(root)
    resources = tuple(
        sorted(
            str(resource.path)
            for skill in bundle.skills
            for resource in skill.resources
            if resource.format == "utf-8" and resource.path.suffix == ".py"
        )
    )
    if not resources:
        msg = "bundle exposes no executable Python resources"
        raise ValueError(msg)
    operation = os.environ["PYTHON_RESOURCES_OPERATION"]
    commands: tuple[tuple[str, ...], ...]
    if operation == "format":
        commands = (("ruff", "format", *resources),)
    elif operation == "fix":
        commands = (("ruff", "check", "--fix", *resources),)
    elif operation == "check":
        commands = (
            ("ruff", "check", *resources),
            ("ruff", "format", "--check", *resources),
            (
                "pyrefly",
                "check",
                "--config",
                "pyproject.toml",
                "--search-path",
                str(root / "src"),
                "--search-path",
                str(root),
                *(
                    arg
                    for parent in sorted({str(Path(path).parent) for path in resources})
                    for arg in ("--search-path", parent)
                ),
                "src",
                "tests",
                "tools",
                *resources,
            ),
        )
    else:
        msg = f"unknown Python resource operation: {operation}"
        raise ValueError(msg)
    environment = dict(os.environ)
    environment.pop("PYTHONPATH", None)
    for command in commands:
        run_strict(command, root, f"Python resources: {operation}", environment)


if __name__ == "__main__":
    run_main(main)
