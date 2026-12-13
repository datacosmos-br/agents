# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Project this repository's portable Beads identity."""

from __future__ import annotations

import tomllib
from argparse import ArgumentParser
from pathlib import Path
from uuid import UUID

import yaml
from flext_infra import m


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
    spec = m.Infra.BeadsProjectSpec.model_validate(
        yaml.safe_load((root / "config/beads.yaml").read_text(encoding="utf-8"))
    )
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
    print("Beads activation projected: metadata")


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[1]
    )
    arguments = parser.parse_args()
    project(arguments.root)


if __name__ == "__main__":
    from strict_subprocess import run_main

    run_main(main)
