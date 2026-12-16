# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Run the packaged CLI/API boundary ast-grep catalog over one population.

The catalog lives with the owning skill (``$flext-cli``); this module composes
the generic config, the injected ast-grep port and the typed findings. One
catalog invocation scans the whole population; rules are never spawned one by
one.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path, PurePath
from typing import Any, Protocol

import yaml

from agents_governance._process import run_process

_CATALOG = Path("skills/framework/flext-cli/references/cli-api-boundary")


@dataclass(frozen=True, slots=True)
class RawMatch:
    """One match reported by the ast-grep engine, with its rule id."""

    code: str
    path: Path
    line: int
    message: str


class AstGrepPort(Protocol):
    """Port: run the declared ast-grep catalog over one population."""

    def scan(self, catalog: Path, population: Path) -> tuple[RawMatch, ...]:
        """Return every raw match for the catalog."""
        ...


class SubprocessAstGrep:
    """Adapter: invoke the native ast-grep executable once per population."""

    def __init__(self, binary: str = "ast-grep") -> None:
        """Bind the declared executable name."""
        self._binary = binary

    def scan(self, catalog: Path, population: Path) -> tuple[RawMatch, ...]:
        """Run the catalog config and parse its JSON matches.

        Returns:
            The matches in engine order.

        Raises:
            ChildProcessError: ast-grep exits outside its documented 0/1.

        """
        status, stdout, stderr = run_process(
            self._binary,
            "scan",
            "--config",
            str(catalog / "sgconfig.yml"),
            "--json",
            str(population),
        )
        if status not in {0, 1}:
            msg = f"ast-grep failed with exit {status}: {stderr.strip()}"
            raise ChildProcessError(msg)
        payload: Any = json.loads(stdout or "[]")
        matches = payload if isinstance(payload, list) else []
        return tuple(
            RawMatch(
                code=str(match.get("ruleId") or ""),
                path=Path(match["file"]),
                line=int(match["range"]["start"]["line"]) + 1,
                message=str(match.get("message") or ""),
            )
            for match in matches
            if isinstance(match, dict)
        )


def _names(value: object) -> tuple[str, ...]:
    if isinstance(value, str):
        return (value,)
    if isinstance(value, (list, tuple)):
        return tuple(str(item) for item in value)
    msg = f"boundary config path class must be a string or list: {value!r}"
    raise TypeError(msg)


@dataclass(frozen=True, slots=True)
class RuleScope:
    """Path classes one rule applies to, and the ones it exempts."""

    applies_to: tuple[str, ...]
    exempt: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class BoundaryConfig:
    """Generic boundary config: path classes per rule, no component name."""

    paths: dict[str, tuple[str, ...]]
    rules: dict[str, RuleScope]

    @classmethod
    def load(cls, path: Path) -> BoundaryConfig:
        """Read the generic config document.

        Returns:
            The typed config.

        Raises:
            TypeError: The document is not a mapping.

        """
        document: Any = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(document, dict):
            msg = f"boundary config is not a mapping: {path}"
            raise TypeError(msg)
        paths = {
            str(name): tuple(str(item) for item in globs)
            for name, globs in document["paths"].items()
        }
        rules = {
            str(code): RuleScope(
                applies_to=_names(scope["applies_to"]),
                exempt=_names(scope.get("exempt", ())),
            )
            for code, scope in document["rules"].items()
        }
        return cls(paths=paths, rules=rules)


@dataclass(frozen=True, slots=True)
class BoundaryFinding:
    """One typed boundary violation, relative to the scanned population."""

    code: str
    path: Path
    line: int
    message: str


def _matches(relative: PurePath, globs: tuple[str, ...]) -> bool:
    return any(relative.full_match(glob) for glob in globs)


def scan(
    population: Path,
    *,
    catalog_root: Path,
    runner: AstGrepPort,
) -> tuple[BoundaryFinding, ...]:
    """Scan one population with the declared catalog in one engine call.

    Args:
        population: The directory containing the code under audit.
        catalog_root: The installed governance root that carries the catalog.
        runner: The ast-grep port, composed by the caller.

    Returns:
        The findings sorted by code, path and line.

    Raises:
        ValueError: The population is not a directory.

    """
    root = population.resolve(strict=True)
    if not root.is_dir():
        msg = f"boundary population is not a directory: {population}"
        raise ValueError(msg)
    catalog = (catalog_root / _CATALOG).resolve(strict=True)
    config = BoundaryConfig.load(catalog / "config.yaml")
    findings: list[BoundaryFinding] = []
    for match in runner.scan(catalog, root):
        scope = config.rules.get(match.code)
        if scope is None:
            continue
        located = match.path if match.path.is_absolute() else Path.cwd() / match.path
        relative = located.resolve().relative_to(root)
        unrestricted = "all" in scope.applies_to
        includes = (
            ()
            if unrestricted
            else tuple(glob for name in scope.applies_to for glob in config.paths[name])
        )
        exempts = tuple(glob for name in scope.exempt for glob in config.paths[name])
        if not unrestricted and not _matches(relative, includes):
            continue
        if exempts and _matches(relative, exempts):
            continue
        findings.append(
            BoundaryFinding(
                code=match.code,
                path=relative,
                line=match.line,
                message=match.message,
            )
        )
    return tuple(
        sorted(findings, key=lambda item: (item.code, str(item.path), item.line))
    )


__all__ = [
    "AstGrepPort",
    "BoundaryConfig",
    "BoundaryFinding",
    "RawMatch",
    "RuleScope",
    "SubprocessAstGrep",
    "scan",
]
