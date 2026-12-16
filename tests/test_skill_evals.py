# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Check that a transferred suite leaves no distributed entries."""

from __future__ import annotations

from pathlib import Path
from shutil import copyfile

import pytest

from agents_governance import GovernanceBundle, audit_skill_evals


def test_transferred_suite_inventory(
    tmp_path: Path,
    governance_bundle: GovernanceBundle,
) -> None:
    """Only empty directories vanish in a checkout or distribution."""
    config = Path("config/evals.json")
    (tmp_path / config.parent).mkdir()
    copyfile(governance_bundle.root / config, tmp_path / config)
    nested = tmp_path / "evals" / "transferred" / "tasks"
    nested.mkdir(parents=True)
    audit_skill_evals(tmp_path, ())
    with pytest.raises(ValueError, match="missing="):
        audit_skill_evals(tmp_path, governance_bundle.skills)
    (nested / "dangling").symlink_to(nested / "absent")
    with pytest.raises(ValueError, match=r"orphaned=.*transferred"):
        audit_skill_evals(tmp_path, ())
    (nested / "dangling").unlink()
    (nested / "task.yaml").write_text("description: transfer", encoding="utf-8")
    with pytest.raises(ValueError, match=r"orphaned=.*transferred"):
        audit_skill_evals(tmp_path, ())
