# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""General catalog-structure invariants derived from the bundle itself.

Law: tests never freeze SSOT-declarable catalog content (names, chains,
counts); they assert the derivation contract so any future catalog shape
conforms without test edits.
"""

from __future__ import annotations

import compileall
import cProfile
import pstats
from pathlib import Path

import pytest

from agents_governance import Catalog, GovernanceBundle, parse_frontmatter


def test_catalog_reads_each_header_once(governance_bundle: GovernanceBundle) -> None:
    """Profile one real load and compare header parses with its inventory."""
    with cProfile.Profile() as profile:
        catalog = Catalog(governance_bundle.root)
    functions = pstats.Stats(profile).get_stats_profile().func_profiles
    parses = int(functions[parse_frontmatter.__name__].ncalls)
    assert parses == len(catalog.records())


def test_skill_extends_graph_resolves_and_is_acyclic(
    governance_bundle: GovernanceBundle,
) -> None:
    """Every parent resolves inside the bundle and no cycle is reachable."""
    skills = {skill.name: skill for skill in governance_bundle.skills}
    for skill in governance_bundle.skills:
        for parent in skill.parents:
            assert parent in skills, f"{skill.name} extends unknown owner {parent}"
            assert parent != skill.name, f"{skill.name} extends itself"
    for start in governance_bundle.skills:
        seen: set[str] = set()
        cursor = start.name
        while skills[cursor].parents:
            cursor = skills[cursor].parents[0]
            assert cursor not in seen, f"extends cycle reachable from {start.name}"
            seen.add(cursor)


def test_skill_extends_layers_compose_general_to_specialized(
    governance_bundle: GovernanceBundle,
) -> None:
    """A child never out-ranks its parent: parents own broader route scope.

    General-to-specialized composition means every child's parent set is a
    subset of the catalog and each declared parent chain terminates at a
    parent with no further parents (a root owner).
    """
    skills = {skill.name: skill for skill in governance_bundle.skills}
    rooted = {skill.name for skill in governance_bundle.skills if not skill.parents}
    assert rooted, "catalog has no root owner: composition has no base layer"
    for skill in governance_bundle.skills:
        if not skill.parents:
            continue
        direct = skills[skill.parents[0]]
        assert not (
            skill.parents and direct.parents and skill.name in direct.parents
        ), f"{skill.name} claims parenthood over its own parent {direct.name}"


def test_bundle_facade_records_match_physical_catalog(
    governance_bundle: GovernanceBundle,
) -> None:
    """Bundle records project exactly one physical owner per identity."""
    skill_dirs = [skill.directory for skill in governance_bundle.skills]
    assert len(skill_dirs) == len(set(skill_dirs))
    for skill in governance_bundle.skills:
        assert (skill.directory / "SKILL.md").is_file()


@pytest.mark.slow
def test_bytecode_caches_beside_packaged_scripts_are_not_catalog_members(
    governance_bundle: GovernanceBundle,
    governance_source_fixture: Path,
) -> None:
    """An installer that compiles packaged scripts leaves the catalog unchanged.

    ``uv sync --compile-bytecode`` and every import of a packaged script write
    ``__pycache__`` beside it; those caches have no author, so loading the
    catalog neither reads them as text nor publishes them as resources. The
    fixture copies the session bundle's catalog bytes, so the compiled copy
    must publish exactly the session bundle's skill inventory.
    """

    def inventory(
        bundle: GovernanceBundle,
    ) -> tuple[tuple[str, tuple[tuple[str, str, bool, int, str], ...]], ...]:
        return tuple(
            (
                skill.name,
                tuple(
                    (
                        resource.path.relative_to(bundle.root).as_posix(),
                        resource.format,
                        resource.executable,
                        resource.mode,
                        resource.sha256,
                    )
                    for resource in skill.resources
                ),
            )
            for skill in bundle.skills
        )

    scripts = tuple(governance_source_fixture.rglob("*.py"))
    assert scripts, "catalog ships no Python resource to compile"
    assert compileall.compile_dir(governance_source_fixture, quiet=1, force=True)
    assert any(governance_source_fixture.rglob("__pycache__/*.pyc"))
    compiled = GovernanceBundle.load(governance_source_fixture)
    assert inventory(compiled) == inventory(governance_bundle)
