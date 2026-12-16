# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Project this repository's portable Beads identity."""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path
from typing import TYPE_CHECKING
from uuid import UUID

import yaml
from flext_infra import FlextInfraCli, m, p, r

if TYPE_CHECKING or __package__:
    from tools.strict_subprocess import run_main
else:
    from strict_subprocess import run_main


class _Options(m.FrozenModel):
    """Project this repository's portable Beads identity."""

    root: Path = m.Field(
        default=Path(__file__).resolve().parents[1], description="Repository root"
    )


class BeadsActivation(m.FrozenModel):
    """Tracked Beads protocol declaration for this standalone project."""

    backend: str = m.Field(min_length=1, description="Beads storage backend")
    storage_database: str = m.Field(
        min_length=1, description="Beads metadata storage identifier"
    )
    dolt_mode: str = m.Field(min_length=1, description="Dolt connection mode")


class BeadsProjectIdentity(m.FrozenModel):
    """Stable project identity published by Beads."""

    id: UUID = m.Field(description="Stable Beads project UUID")


class BeadsIdentityDocument(m.FrozenModel):
    """Tracked Beads identity document."""

    project: BeadsProjectIdentity = m.Field(description="Project identity")


class BeadsMetadata(m.FrozenModel):
    """Public Beads identity projected into every linked checkout."""

    backend: str = m.Field(description="Beads storage backend")
    database: str = m.Field(description="Beads metadata storage identifier")
    dolt_database: str = m.Field(description="Project Dolt database name")
    dolt_mode: str = m.Field(description="Dolt connection mode")
    project_id: str = m.Field(description="Stable Beads project UUID")


def project(root: Path) -> None:
    """Publish only byte changes after validating both tracked owners."""
    # YAML is the external document: decode its native forms once into the
    # contract's canonical types before strict validation (a list is not a
    # tuple, and a string is not a Path, under a strict model).
    document = yaml.safe_load((root / "config/beads.yaml").read_text(encoding="utf-8"))
    spec = m.Infra.BeadsProjectSpec.model_validate({
        **document,
        "ownership_command_prefix": tuple(
            document.get("ownership_command_prefix") or ()
        ),
        "custom_issue_types": tuple(document.get("custom_issue_types") or ()),
        "ownership_command_cwd": (
            Path(str(document["ownership_command_cwd"]))
            if document.get("ownership_command_cwd") is not None
            else None
        ),
    })
    activation = BeadsActivation.model_validate(
        yaml.safe_load(
            (root / "config/beads-activation.yaml").read_text(encoding="utf-8")
        )
    )
    identity = BeadsIdentityDocument.model_validate_strings(
        tomllib.loads((root / ".beads/identity.toml").read_text(encoding="utf-8"))
    )
    metadata = BeadsMetadata(
        backend=activation.backend,
        database=activation.storage_database,
        dolt_database=spec.database,
        dolt_mode=activation.dolt_mode,
        project_id=str(identity.project.id),
    )
    # The generated .envrc belongs to flext-infra codegen (ADR-0044); this
    # projection owns only the portable Beads metadata.
    path = root / ".beads/metadata.json"
    content = metadata.model_dump_json(indent=2) + "\n"
    if not path.is_file() or path.read_text(encoding="utf-8") != content:
        path.write_text(content, encoding="utf-8")
    sys.stdout.write("Beads activation projected: metadata\n")


def _activate(options: _Options) -> p.Result[bool]:
    project(options.root)
    return r[bool].ok(value=True)


def main(args: tuple[str, ...] | None = None) -> int:
    """Resolve the requested checkout and project its Beads metadata.

    Returns:
        The projection or argument validation exit code.

    """
    arguments = sys.argv[1:] if args is None else args
    return FlextInfraCli.run_result_command(
        _Options,
        _activate,
        m.Cli.CommandMetadata(name=Path(__file__).name),
        args=tuple("--help" if arg == "-h" else arg for arg in arguments),
    )


if __name__ == "__main__":
    run_main(main)
