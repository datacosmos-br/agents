"""Locate canonical data files bundled with the installed runtime.

For a release wheel, all canonical data (config/, skills/, rules/, etc.) is
bundled under ``_data`` inside the package.  For an editable / development
install the data files remain at the source checkout root and are resolved via
PEP 610 metadata (see :mod:`provenance`).
"""

# Copyright 2026 Datacosmos.

from __future__ import annotations

import hashlib
import stat
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass
from io import BytesIO, TextIOWrapper
from pathlib import Path, PurePath, PurePosixPath
from typing import TYPE_CHECKING

from agents_governance.capsule import render_capsule
from agents_governance.frontmatter import cast_mapping
from agents_governance.provenance import source_root

if TYPE_CHECKING:
    from agents_governance.bundle import GovernanceBundle


@dataclass(frozen=True)
class CatalogResource:
    """One neutral central-catalog publication, not a source checkout pointer."""

    relative_path: str
    content: bytes
    mode: int
    sha256: str

    def __post_init__(self) -> None:
        if not isinstance(self.relative_path, str):
            raise TypeError("catalog resource identity must be text")
        _relative_path(self.relative_path)
        if not isinstance(self.content, bytes):
            raise TypeError("catalog resource content must be immutable bytes")
        permission_bits = (
            stat.S_IRWXU
            | stat.S_IRWXG
            | stat.S_IRWXO
            | stat.S_ISUID
            | stat.S_ISGID
            | stat.S_ISVTX
        )
        if type(self.mode) is not int or self.mode & ~permission_bits:
            raise ValueError("catalog resource mode must contain permission bits only")
        if self.sha256 != hashlib.sha256(self.content).hexdigest():
            raise ValueError("catalog resource digest must match its immutable bytes")


def resource_root() -> Path:
    """Return the filesystem path to canonical data files.

    A release wheel bundles data under ``_data/`` inside the package directory;
    that path is returned directly.  An editable / development install has no
    ``_data`` directory, so the source checkout root is resolved via PEP 610
    ``direct_url.json`` instead.
    """

    package_dir = Path(__file__).resolve().parent
    bundled = package_dir / "_data"
    if bundled.is_dir():
        return bundled
    return source_root()


def _relative_path(value: str, *, parsed: PurePosixPath | None = None) -> PurePosixPath:
    path = PurePosixPath(value) if parsed is None else parsed
    if (
        path.is_absolute()
        or path.as_posix() != value
        or ".." in path.parts
        or value == "."
        or "\\" in value
        or "\x00" in value
    ):
        raise ValueError(f"catalog path must be portable and relative: {value!r}")
    return path


def _physical_path(root: Path, relative: PurePosixPath) -> Path:
    cursor = root
    for part in relative.parts:
        cursor /= part
        mode = cursor.lstat().st_mode
        if not stat.S_ISDIR(mode) and not stat.S_ISREG(mode):
            raise ValueError(f"catalog path must be physical: {cursor}")
    return cursor


def source_bytes(
    path: Path, captured: Mapping[Path, CatalogResource] | None = None
) -> bytes:
    """Read the captured source, or the physical input of an isolated reader."""
    return path.read_bytes() if captured is None else captured[path].content


def source_text(
    path: Path, captured: Mapping[Path, CatalogResource] | None = None
) -> str:
    """Decode source with the same universal-newline behavior as Path.read_text."""
    content = source_bytes(path, captured)
    if type(content) is bytes:
        return content.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    with TextIOWrapper(BytesIO(content), encoding="utf-8") as source:
        return source.read()


def bytecode_cache(relative: PurePath, depth: int = 0) -> bool:
    """Whether a catalog path lies in a Python bytecode cache (PEP 3147).

    The interpreter or an installer derives such a cache from a bundled script;
    it is never a published resource, so no catalog walk enrolls it.
    """
    return "__pycache__" in relative.parts[depth:]


def catalog_members(directory: Path) -> tuple[Path, ...]:
    """Every authored member below ``directory``, sorted, without bytecode caches."""
    depth = len(directory.parts)
    return tuple(
        sorted(path for path in directory.rglob("*") if not bytecode_cache(path, depth))
    )


def _catalog_files(
    root: Path, manifest: CatalogResource
) -> tuple[tuple[Path, str], ...]:
    """Use the existing artifact enrollment, never scan the checkout root."""
    document = tomllib.loads(manifest.content.decode("utf-8"))
    enrollment = cast_mapping(
        document["tool"]["hatch"]["build"]["targets"]["wheel"]["force-include"],
        "wheel force-include",
    )
    files: dict[Path, str] = {}

    def collect(path: Path, relative: PurePosixPath) -> None:
        if bytecode_cache(relative):
            return
        identity = relative.as_posix()
        _relative_path(identity, parsed=relative)
        mode = path.lstat().st_mode
        if stat.S_ISREG(mode):
            if path in files:
                raise ValueError(f"overlapping catalog enrollment: {path}")
            files[path] = identity
        elif stat.S_ISDIR(mode):
            for child in sorted(path.iterdir()):
                collect(child, relative / child.name)
        else:
            raise ValueError(f"unsupported catalog resource type: {path}")

    for source, destination in sorted(enrollment.items()):
        relative = _relative_path(source)
        expected = f"agents_governance/_data/{relative.as_posix()}"
        if destination != expected:
            raise ValueError(f"catalog enrollment must preserve identity: {source}")
        path = _physical_path(root, relative)
        collect(path, PurePosixPath(path.relative_to(root).as_posix()))
    return tuple(sorted(files.items(), key=lambda item: item[1]))


def capture_resources(root: Path) -> tuple[CatalogResource, ...]:
    """Capture enrolled bytes once, including private inputs used by SDK readers.

    Regular hardlinks retain their distinct path identities, as in the skill
    resource owner. Symlinks and unsupported entries fail before content is read.
    No publication, filesystem writes or consumer-specific adaptation occurs.
    """
    if root.is_symlink() or not root.is_dir() or root != root.resolve(strict=True):
        raise ValueError(f"catalog root must be a resolved physical directory: {root}")
    manifest_path = _physical_path(root, PurePosixPath("pyproject.toml"))
    manifest_content = manifest_path.read_bytes()
    manifest = CatalogResource(
        "pyproject.toml",
        manifest_content,
        stat.S_IMODE(manifest_path.lstat().st_mode),
        hashlib.sha256(manifest_content).hexdigest(),
    )
    captured: list[CatalogResource] = []
    for path, identity in _catalog_files(root, manifest):
        if identity == manifest.relative_path:
            captured.append(manifest)
            continue
        content = path.read_bytes()
        captured.append(
            CatalogResource(
                identity,
                content,
                stat.S_IMODE(path.lstat().st_mode),
                hashlib.sha256(content).hexdigest(),
            )
        )
    return tuple(captured)


def catalog_resources(bundle: GovernanceBundle) -> tuple[CatalogResource, ...]:
    """Return the frozen public catalog, never reread its mutable source checkout."""
    skill_resources = {
        resource.path: resource
        for skill in bundle.skills
        for resource in skill.resources
    }
    captured: list[CatalogResource] = []
    for original in bundle._catalog_resources:
        identity = original.relative_path
        # These captured inputs serve SDK loading, not the central catalog.
        if identity == "pyproject.toml" or PurePosixPath(identity).parts[0] == "config":
            continue
        path = bundle.root / identity
        resource = skill_resources.get(path)
        # Execute bits are legitimate only where a skill declares the mode.
        if original.mode & (0o7022 if resource is not None else 0o7133):
            raise ValueError(
                f"catalog resource mode is unsafe: {path} ({original.mode:#o})"
            )
        if identity == "AGENTS.md":
            content = (bundle.law.prelude + "\n" + render_capsule(bundle).text).encode(
                "utf-8"
            )
            record = CatalogResource(
                identity, content, original.mode, hashlib.sha256(content).hexdigest()
            )
        else:
            record = original
        if resource is not None and (
            record.sha256 != resource.sha256 or record.mode != resource.mode
        ):
            raise ValueError(f"skill resource changed bytes or declared mode: {path}")
        captured.append(record)
    if skill_resources.keys() - {bundle.root / item.relative_path for item in captured}:
        raise ValueError("catalog enrollment omits validated skill resources")
    if not any(item.relative_path == "AGENTS.md" for item in captured):
        raise ValueError("catalog enrollment omits neutral AGENTS.md")
    return tuple(captured)


__all__ = ("CatalogResource", "catalog_resources", "resource_root")
