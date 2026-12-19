# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Portable Beads activation contract for fresh linked worktrees."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from uuid import uuid4

import pytest
import yaml
from flext_infra import u

from agents_governance.gates.strict_subprocess import run_main
from agents_governance.gates.sync_beads_activation import main


class TestsBeadsActivation:
    """Verify that only portable metadata is projected into each worktree."""

    @staticmethod
    @pytest.mark.slow
    def test_cli_generates_and_repairs_the_portable_metadata(tmp_path: Path) -> None:
        """A new checkout receives the configured store and stable identity.

        The generated ``.envrc`` belongs to flext-infra codegen (ADR-0044); this
        projection never writes it.
        """
        source = Path(__file__).resolve().parents[1]
        (tmp_path / "config").mkdir()
        (tmp_path / ".beads").mkdir()
        database = f"test_{uuid4().hex}"
        project_id = uuid4()
        workspace = yaml.safe_load(
            (source / "config/beads.yaml").read_text(encoding="utf-8")
        )
        workspace["database"] = database
        (tmp_path / "config/beads.yaml").write_text(
            yaml.safe_dump(workspace), encoding="utf-8"
        )
        shutil.copyfile(
            source / "config/beads-activation.yaml",
            tmp_path / "config/beads-activation.yaml",
        )
        (tmp_path / ".beads/identity.toml").write_text(
            f'[project]\nid = "{project_id}"\n', encoding="utf-8"
        )
        command = (
            sys.executable,
            str(source / "src/agents_governance/gates/sync_beads_activation.py"),
            "--root",
            str(tmp_path),
        )

        u.Cli.run(command).unwrap()
        metadata_path = tmp_path / ".beads/metadata.json"
        envrc_path = tmp_path / ".envrc"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        protocol = yaml.safe_load(
            (tmp_path / "config/beads-activation.yaml").read_text(encoding="utf-8")
        )
        assert metadata["backend"] == protocol["backend"]
        assert metadata["database"] == protocol["storage_database"]
        assert metadata["dolt_mode"] == protocol["dolt_mode"]
        assert metadata["dolt_database"] == database
        assert metadata["project_id"] == str(project_id)
        assert not envrc_path.exists()

        metadata_path.write_text("stale\n", encoding="utf-8")
        u.Cli.run(command).unwrap()
        assert json.loads(metadata_path.read_text(encoding="utf-8")) == metadata
        before = metadata_path.stat().st_mtime_ns
        u.Cli.run(command).unwrap()
        assert metadata_path.stat().st_mtime_ns == before
        assert not envrc_path.exists()

    @staticmethod
    def test_cli_rejects_invalid_identity_without_publishing(
        tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """An invalid tracked owner leaves no apparently usable activation."""
        source = Path(__file__).resolve().parents[1]
        (tmp_path / "config").mkdir()
        (tmp_path / ".beads").mkdir()
        shutil.copyfile(source / "config/beads.yaml", tmp_path / "config/beads.yaml")
        shutil.copyfile(
            source / "config/beads-activation.yaml",
            tmp_path / "config/beads-activation.yaml",
        )
        (tmp_path / ".beads/identity.toml").write_text(
            '[project]\nid = "invalid"\n', encoding="utf-8"
        )
        with pytest.raises(SystemExit) as failure:
            run_main(lambda: main(("--root", str(tmp_path))))
        assert failure.value.code == 1
        assert "ValidationError" in capsys.readouterr().err
        assert not (tmp_path / ".beads/metadata.json").exists()
        assert not (tmp_path / ".envrc").exists()
