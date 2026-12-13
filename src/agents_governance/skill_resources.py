# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Declared resource policy for the canonical skill catalog."""

from __future__ import annotations

import hashlib
import stat
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Literal

from agents_governance.frontmatter import cast_mapping, require_exact_fields
from agents_governance.resources import CatalogResource, source_bytes


@dataclass(frozen=True)
class ResourceOptions:
    """Policy, never a guess from a filename or decoding failure."""

    format: Literal["utf-8", "binary"]
    executable: bool

    @classmethod
    def parse(cls, value: object, label: str) -> ResourceOptions:
        """Read the format and executable flag for a resource.

        Returns:
            The two validated resource options.

        Raises:
            TypeError: The executable flag is not a boolean.
            ValueError: The format is unknown.

        """
        document = cast_mapping(value, label)
        require_exact_fields(document, frozenset({"format", "executable"}), label)
        encoding = document["format"]
        executable = document["executable"]
        if encoding not in {"utf-8", "binary"}:
            msg = f"{label}.format must be utf-8 or binary"
            raise ValueError(msg)
        if not isinstance(executable, bool):
            msg = f"{label}.executable must be boolean"
            raise TypeError(msg)
        if encoding == "utf-8":
            return cls("utf-8", executable)
        return cls("binary", executable)


@dataclass(frozen=True)
class SkillResource:
    """One discovered physical resource with its declared publication contract."""

    path: Path
    format: Literal["utf-8", "binary"]
    executable: bool
    mode: int
    sha256: str


@dataclass(frozen=True)
class ResourcePolicy:
    """The resource section of config/skills.json, parsed exactly once."""

    default: ResourceOptions
    overrides: Mapping[str, ResourceOptions]
    file_mode: int
    executable_mode: int

    @classmethod
    def parse(cls, value: object) -> ResourcePolicy:
        """Read and validate the declared resource policy.

        Returns:
            The default and per-path options with their required modes.

        Raises:
            TypeError: A mapping or executable flag has the wrong type.
            ValueError: A mode is invalid or an override identity is unsafe.

        """
        document = cast_mapping(value, "resources")
        require_exact_fields(
            document,
            frozenset({"default", "overrides", "file_mode", "executable_mode"}),
            "resources",
        )
        file_mode = document["file_mode"]
        executable_mode = document["executable_mode"]
        for label, mode in (
            ("file_mode", file_mode),
            ("executable_mode", executable_mode),
        ):
            if (
                type(mode) is not int
                or not 0 <= mode <= (stat.S_IRWXU | stat.S_IRWXG | stat.S_IRWXO)
                or mode & 0o022
                or not mode & 0o200
            ):
                msg = f"resources.{label} must be an owner-writable safe mode"
                raise ValueError(msg)
        if not isinstance(file_mode, int) or not isinstance(executable_mode, int):
            msg = "resource modes must be integers"
            raise TypeError(msg)
        if file_mode & 0o111 or not executable_mode & 0o100:
            msg = "resource modes must distinguish executable files"
            raise ValueError(msg)
        overrides: dict[str, ResourceOptions] = {}
        for identity, options in cast_mapping(
            document["overrides"], "resources.overrides"
        ).items():
            path = PurePosixPath(identity)
            if (
                path.is_absolute()
                or ".." in path.parts
                or any(char in identity for char in ("\\", "\x00"))
                or path.as_posix() != identity
                or path.name in {"", "SKILL.md"}
            ):
                msg = f"invalid resource override identity: {identity}"
                raise ValueError(msg)
            overrides[identity] = ResourceOptions.parse(
                options, f"resources.overrides.{identity}"
            )
        return cls(
            ResourceOptions.parse(document["default"], "resources.default"),
            MappingProxyType(overrides),
            file_mode,
            executable_mode,
        )

    def resource(
        self,
        root: Path,
        path: Path,
        *,
        captured: Mapping[Path, CatalogResource] | None = None,
    ) -> SkillResource:
        """Bind one physical catalog member to configured policy and exact bytes.

        Returns:
            A resource bound to its expected mode and content digest.

        """
        identity = path.relative_to(root / "skills").as_posix()
        options = self.overrides.get(identity, self.default)
        content = source_bytes(path, captured)
        if options.format == "utf-8":
            content.decode("utf-8")
        return SkillResource(
            path,
            options.format,
            options.executable,
            self.executable_mode if options.executable else self.file_mode,
            hashlib.sha256(content).hexdigest(),
        )

    def validate_inventory(
        self, root: Path, resources: tuple[SkillResource, ...]
    ) -> None:
        """Reject stale policy entries instead of silently retaining dead overrides.

        Raises:
            ValueError: An override does not correspond to a declared resource.

        """
        known = {
            resource.path.relative_to(root / "skills").as_posix()
            for resource in resources
        }
        unknown = self.overrides.keys() - known
        if unknown:
            msg = f"resource overrides have no catalog owner: {sorted(unknown)}"
            raise ValueError(msg)
