# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Run the packaged CLI/API boundary ast-grep catalog over one population.

The catalog lives with the owning skill (``$flext-cli``); this module composes
the generic config, the injected ast-grep port and the typed findings.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path, PurePath
from typing import Any, Protocol

import yaml

from agents_governance._process import run_process

_DEFAULT_RULES = Path("skills/framework/flext-cli/references/cli-api-boundary/rules")
_DEFAULT_CONFIG = Path(
    "skills/framework/flext-cli/references/cli-api-boundary/config.yaml"
)


@dataclass(frozen=True, slots=True)
class RawMatch:
    """One match reported by the ast-grep engine."""

    path: Path
    line: int
    message: str


class AstGrepPort(Protocol):
    """Port: run one ast-grep rule over one population."""

    def scan(self, rule: Path, population: Path) -> tuple[RawMatch, ...]:
        """Return every raw match for one rule."""
        ...


class SubprocessAstGrep:
    """Adapter: invoke the native ast-grep executable."""

    def __init__(self, binary: str = "ast-grep") -> None:
        """Bind the declared executable name."""
        self._binary = binary

    def scan(self, rule: Path, population: Path) -> tuple[RawMatch, ...]:
        """Run one rule file and parse its JSON matches.

        Returns:
            The matches in engine order.

        Raises:
            ChildProcessError: ast-grep exits outside its documented 0/1.

        """
        status, stdout, stderr = run_process(
            self._binary,
            "scan",
            "--rule",
            str(rule),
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
                path=Path(match["file"]),
                line=int(match["range"]["start"]["line"]) + 1,
                message=str(match.get("message") or ""),
            )
            for match in matches
            if isinstance(match, dict)
        )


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
            str(name): cls._names(globs, field="paths")
            for name, globs in document["paths"].items()
        }
        rules = {
            str(code): RuleScope(
                applies_to=cls._names(scope["applies_to"], field="applies_to"),
                exempt=cls._names(scope.get("exempt", ()), field="exempt"),
            )
            for code, scope in document["rules"].items()
        }
        return cls(paths=paths, rules=rules)

    @staticmethod
    def _names(value: object, *, field: str) -> tuple[str, ...]:
        """Normalize one scalar-or-list class name field to a tuple.

        Returns:
            The declared class names.

        Raises:
            TypeError: The field is neither text nor a list of names.

        """
        if isinstance(value, str):
            return (value,)
        if not isinstance(value, list | tuple):
            msg = f"boundary config {field} must be text or a list of names"
            raise TypeError(msg)
        return tuple(str(item) for item in value)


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
    rules_dir: Path | None = None,
    config_path: Path | None = None,
) -> tuple[BoundaryFinding, ...]:
    """Scan one population with every declared rule.

    Args:
        population: The directory containing the code under audit.
        catalog_root: The installed governance root that carries the catalog.
        runner: The ast-grep port, composed by the caller.
        rules_dir: Override for the packaged rules.
        config_path: Override for the packaged config.

    Returns:
        The findings sorted by code, path and line.

    Raises:
        ValueError: The population is not a directory.

    """
    root = population.resolve(strict=True)
    if not root.is_dir():
        msg = f"boundary population is not a directory: {population}"
        raise ValueError(msg)
    rules = (rules_dir or catalog_root / _DEFAULT_RULES).resolve(strict=True)
    config = BoundaryConfig.load(
        (config_path or catalog_root / _DEFAULT_CONFIG).resolve(strict=True)
    )
    findings: list[BoundaryFinding] = []
    for rule_file in sorted(rules.glob("*.yml")):
        document: Any = yaml.safe_load(rule_file.read_text(encoding="utf-8"))
        code = str(document["id"])
        scope = config.rules.get(code)
        if scope is None:
            continue
        unrestricted = "all" in scope.applies_to
        includes = (
            ()
            if unrestricted
            else tuple(glob for name in scope.applies_to for glob in config.paths[name])
        )
        exempts = tuple(glob for name in scope.exempt for glob in config.paths[name])
        for match in runner.scan(rule_file, root):
            located = (
                match.path if match.path.is_absolute() else Path.cwd() / match.path
            )
            relative = located.resolve().relative_to(root)
            if not unrestricted and not _matches(relative, includes):
                continue
            if exempts and _matches(relative, exempts):
                continue
            findings.append(
                BoundaryFinding(
                    code=code,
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
