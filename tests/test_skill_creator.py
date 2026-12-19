# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Exercise the skill authoring entry points in an isolated destination."""

from __future__ import annotations

import sys
from pathlib import Path
from zipfile import ZipFile

import pytest
from flext_infra import c, m, u

from agents_governance import GovernanceBundle, parse_frontmatter


@pytest.fixture
def scripts(governance_bundle: GovernanceBundle) -> Path:
    """Locate the installed authoring resources.

    Returns:
        The script directory from the current catalog.

    """
    owner = next(s for s in governance_bundle.skills if s.name == "skill-creator")
    return owner.directory / "scripts"


def _run(script: Path, cwd: Path, *args: str, accepted: bool = False) -> bytes:
    result = u.Cli.run(
        (sys.executable, "-B", str(script), *args),
        m.Cli.RunRequest(cwd=cwd, check=False, output=c.Cli.ProcessOutputMode.BYTES),
    ).unwrap()
    assert result.exit_code == (0 if accepted else 1), result.stderr_bytes
    if not accepted:
        assert result.stderr_bytes.lower().count(b"critical") == 1, result.stderr_bytes
        assert b"Traceback" not in result.stderr_bytes
    return result.stderr_bytes


@pytest.mark.slow
@pytest.mark.parametrize("script", ["quick_validate.py", "package_skill.py"])
def test_draft_is_not_a_distribution(
    scripts: Path, tmp_path: Path, script: str
) -> None:
    """Reject the initializer's unfinished template at both script boundaries."""
    name = "on"
    _run(scripts / "init_skill.py", tmp_path, name, "--path", ".", accepted=True)
    header, _ = parse_frontmatter(tmp_path / name / "SKILL.md")
    assert header["name"] == name
    _run(scripts / script, tmp_path, name)
    assert not (tmp_path / f"{name}.zip").exists()


@pytest.mark.parametrize(
    "header",
    [
        (
            "display_name: audit-orders\n"
            "description: 'Revisa pedidos. USE FOR: auditar uma ordem.'"
        ),
        "name: audit-orders\ndescription: [draft]",
        (
            "name: audit-orders\n"
            "description: 'Revisa pedidos. USE FOR: auditar uma ordem.'\n"
            "description: 'Revisa compras. USE FOR: auditar uma compra.'"
        ),
        "name: audit-orders\ndescription: 'Revisa pedidos. DO NOT USE FOR: cadastro.'",
        "name: another\ndescription: 'Revisa pedidos. USE FOR: auditar uma ordem.'",
    ],
)
def test_invalid_header_is_not_accepted(
    scripts: Path, tmp_path: Path, header: str
) -> None:
    """Do not mistake substrings, invalid YAML or another owner for valid metadata."""
    folder = tmp_path / "audit-orders"
    folder.mkdir()
    (folder / "SKILL.md").write_text(f"---\n{header}\n---\nBody\n", encoding="utf-8")
    _run(scripts / "quick_validate.py", tmp_path, folder.name)


@pytest.mark.parametrize("script", ["quick_validate.py", "package_skill.py"])
def test_malformed_yaml_retains_its_cause(
    scripts: Path, tmp_path: Path, script: str
) -> None:
    """Keep the parser exception visible through the final CLI diagnostic."""
    folder = tmp_path / "audit-orders"
    folder.mkdir()
    (folder / "SKILL.md").write_text(
        "---\nname: audit-orders\ndescription: [\n---\nBody\n", encoding="utf-8"
    )
    assert b"ParserError" in _run(scripts / script, tmp_path, folder.name)
    assert not (tmp_path / "audit-orders.zip").exists()


@pytest.fixture
def export_source(tmp_path: Path) -> Path:
    """Return a valid skill with a reference and a derived cache."""
    folder = tmp_path / "audit-orders"
    folder.mkdir()
    source = folder / "SKILL.md"
    source.write_text(
        "---\nname: audit-orders\n"
        "description: 'Revisa pedidos. USE FOR: auditar uma ordem.'\n"
        "---\nRead [criteria](references/criteria.md).\n",
        encoding="utf-8",
    )
    refs = folder / "references"
    refs.mkdir()
    (refs / "criteria.md").write_text("# Criteria\n", encoding="utf-8")
    cache = folder / "__pycache__"
    cache.mkdir()
    (cache / "unused.pyc").write_bytes(b"cache")
    return folder


@pytest.mark.parametrize("destination", ["relative", "double-slash"])
def test_export_rejects_self_inclusion(
    scripts: Path, export_source: Path, destination: str
) -> None:
    """Reject both aliases of the source directory before writing the archive."""
    target = export_source.name if destination == "relative" else f"/{export_source}"
    _run(scripts / "package_skill.py", export_source.parent, export_source.name, target)
    assert not (export_source / "audit-orders.zip").exists()


def test_export_preserves_files_without_self_inclusion(
    scripts: Path, export_source: Path
) -> None:
    """Package physical resources and keep derived caches outside the distribution."""
    tmp_path = export_source.parent
    source = export_source / "SKILL.md"
    _run(
        scripts / "package_skill.py",
        tmp_path,
        "audit-orders/references/..",
        "out",
        accepted=True,
    )
    with ZipFile(tmp_path / "out/audit-orders.zip") as archive:
        assert sorted(archive.namelist()) == [
            "audit-orders/SKILL.md",
            "audit-orders/references/criteria.md",
        ]
        assert archive.read("audit-orders/SKILL.md") == source.read_bytes()


def test_initializer_rejects_non_slug_before_creation(
    scripts: Path, tmp_path: Path
) -> None:
    """Validate the name before creating any directories."""
    _run(scripts / "init_skill.py", tmp_path, "bad/name", "--path", ".")
    assert not (tmp_path / "bad").exists()


@pytest.mark.parametrize(
    ("script", "args"),
    [
        ("init_skill.py", ("draft", "--path", "alias/new")),
        ("quick_validate.py", ("alias/audit-orders",)),
        ("package_skill.py", ("alias/audit-orders", "out")),
        ("package_skill.py", ("real/audit-orders", "alias/new")),
        ("package_skill.py", ("real/audit-orders", "alias/../out")),
    ],
)
@pytest.mark.slow
def test_authoring_rejects_linked_parents(
    scripts: Path, tmp_path: Path, script: str, args: tuple[str, ...]
) -> None:
    """Reject an alias before reading the skill or creating output directories."""
    folder = tmp_path / "real/audit-orders"
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(
        "---\nname: audit-orders\n"
        "description: 'Revisa pedidos. USE FOR: auditar uma ordem.'\n---\nBody\n",
        encoding="utf-8",
    )
    (tmp_path / "alias").symlink_to(folder.parent, target_is_directory=True)
    assert b"symlink" in _run(scripts / script, tmp_path, *args)
    assert not (tmp_path / "out").exists()
    assert not (folder.parent / "new").exists()


@pytest.mark.parametrize("location", ["member", "destination"])
def test_export_rejects_links_before_writing(
    scripts: Path, tmp_path: Path, location: str
) -> None:
    """Refuse linked resources or destinations without changing their targets."""
    folder = tmp_path / "audit-orders"
    folder.mkdir()
    source = folder / "SKILL.md"
    content = (
        "---\nname: audit-orders\n"
        "description: 'Revisa pedidos. USE FOR: auditar uma ordem.'\n---\nBody\n"
    )
    source.write_text(content, encoding="utf-8")
    target = tmp_path / "audit-orders.zip"
    link = target if location == "destination" else folder / "extra"
    link.symlink_to(source)
    _run(scripts / "package_skill.py", tmp_path, folder.name)
    assert link.is_symlink()
    assert source.read_text(encoding="utf-8") == content
    if location == "member":
        assert not target.exists()
