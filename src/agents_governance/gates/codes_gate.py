# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Assign and verify the global codes of the governance artifacts.

Every rule, skill and command declares one stable code in its level-one heading;
every ADR uses its existing number. ``docs/codes-index.md`` records each
assignment with its state, so a code is never reused or renumbered and a
reference can be resolved from any project. The check mode fails on a missing,
duplicated or orphaned code; the apply mode converges the headings and the index,
retiring the code of a removed artifact instead of reusing it.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

from agents_governance.frontmatter import parse_frontmatter
from agents_governance.gates.checkout import checkout_root

INDEX = Path("docs/codes-index.md")
_HEADING = re.compile(r"^# (?P<text>.+)$", re.MULTILINE)
_CODE = re.compile(r"^\[(?P<code>[RSCA]\d{4})\] ")
_ROW = re.compile(
    r"^\| (?P<code>[RSCA]\d{4}) +\| `(?P<path>[^`]+)` +\|"
    r"(?: (?P<status>ativo|aposentado) +\|)?$"
)
_ADR = re.compile(r"ADR-(?P<number>\d{4})")
_KINDS = ("A", "C", "R", "S")


@dataclass(frozen=True)
class Artifact:
    """One governance artifact and its current heading."""

    path: Path
    relative: str
    kind: str
    heading: str
    insert: bool = False


@dataclass(frozen=True)
class Registry:
    """Active path-to-code assignments and retired codes."""

    active: dict[str, str]
    retired: dict[str, str]


def _artifacts(root: Path) -> tuple[Artifact, ...]:
    found: list[Artifact] = []
    groups = (
        ("R", root / "rules", "*.md"),
        ("S", root / "skills", "SKILL.md"),
        ("C", root / "commands", "*.md"),
        ("A", root / "docs/adr", "ADR-*.md"),
    )
    for kind, directory, pattern in groups:
        for path in sorted(directory.rglob(pattern)):
            if not path.is_file():
                continue
            metadata, body = parse_frontmatter(path, required=False)
            match = _HEADING.search(body)
            relative = path.relative_to(root).as_posix()
            if match is None:
                name = None if metadata is None else metadata.get("name")
                if kind != "S" or not isinstance(name, str) or not name:
                    msg = f"{path}: no level-one heading"
                    raise ValueError(msg)
                found.append(Artifact(path, relative, kind, name, insert=True))
                continue
            found.append(Artifact(path, relative, kind, match.group("text")))
    return tuple(found)


def _declared(root: Path) -> dict[str, tuple[str, bool]]:
    path = root / INDEX
    if not path.exists():
        return {}
    declared: dict[str, tuple[str, bool]] = {}
    active_paths: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if "`" not in line:
            continue
        row = _ROW.match(line)
        if row is None:
            msg = f"{path}: malformed index row: {line}"
            raise ValueError(msg)
        code = row.group("code")
        artifact = row.group("path")
        retired = row.group("status") == "aposentado"
        if code in declared:
            msg = f"{path}: code declared twice: {code}"
            raise ValueError(msg)
        if not retired:
            if artifact in active_paths:
                msg = f"{path}: artifact declared twice: {artifact}"
                raise ValueError(msg)
            active_paths.add(artifact)
        declared[code] = (artifact, retired)
    return declared


def _heading_codes(artifacts: tuple[Artifact, ...]) -> dict[str, list[str]]:
    codes: dict[str, list[str]] = {}
    for artifact in artifacts:
        artifact_code = _code(artifact.heading)
        if artifact_code is not None:
            codes.setdefault(artifact_code, []).append(artifact.relative)
    return codes


def _move_or_retire(
    active: dict[str, str],
    retired: dict[str, str],
    artifacts: tuple[Artifact, ...],
    *,
    converge: bool,
) -> None:
    known = {artifact.relative for artifact in artifacts}
    heading_codes = _heading_codes(artifacts)
    kinds = {artifact.relative: artifact.kind for artifact in artifacts}
    for path in sorted(set(active) - known):
        code = active.pop(path)
        if not converge:
            msg = f"{INDEX}: active artifact is missing: {path} ({code})"
            raise ValueError(msg)
        candidates = [
            candidate
            for candidate in heading_codes.get(code, [])
            if candidate not in active and kinds[candidate] == code[0]
        ]
        if len(candidates) == 1:
            active[candidates[0]] = code
        else:
            retired[code] = path


def _assign(
    artifacts: tuple[Artifact, ...], active: dict[str, str], retired: dict[str, str]
) -> None:
    maxima = dict.fromkeys(_KINDS, 0)
    for code in (*active.values(), *retired):
        maxima[code[0]] = max(maxima[code[0]], int(code[1:]))
    owned = set(active.values())
    for artifact in sorted(artifacts, key=lambda item: item.relative):
        if artifact.relative in active:
            continue
        if artifact.kind == "A":
            number = _ADR.search(artifact.path.name)
            if number is None:
                msg = f"{artifact.path}: ADR name carries no number"
                raise ValueError(msg)
            code = f"A{number.group('number')}"
            if retired.get(code, artifact.relative) != artifact.relative:
                msg = (
                    f"{artifact.path}: ADR code {code} is retired at "
                    f"{retired[code]}; a code is never reused"
                )
                raise ValueError(msg)
            retired.pop(code, None)
            if code in owned:
                msg = f"{artifact.path}: ADR code already used: {code}"
                raise ValueError(msg)
        else:
            if _code(artifact.heading) is not None:
                msg = f"{artifact.path}: unindexed artifact declares a code"
                raise ValueError(msg)
            maxima[artifact.kind] += 1
            code = f"{artifact.kind}{maxima[artifact.kind]:04d}"
        owned.add(code)
        active[artifact.relative] = code


def _planned(
    artifacts: tuple[Artifact, ...],
    declared: dict[str, tuple[str, bool]],
    *,
    converge: bool,
) -> Registry:
    active = {path: code for code, (path, retired) in declared.items() if not retired}
    retired = {code: path for code, (path, gone) in declared.items() if gone}
    _move_or_retire(active, retired, artifacts, converge=converge)
    _assign(artifacts, active, retired)
    return Registry(active, retired)


def _code(heading: str) -> str | None:
    match = _CODE.match(heading)
    return None if match is None else match.group("code")


def _require_indexed(artifacts: tuple[Artifact, ...], indexed: set[str]) -> None:
    for artifact in artifacts:
        if artifact.relative not in indexed:
            msg = f"{INDEX}: artifact is not indexed: {artifact.relative}"
            raise ValueError(msg)


def _verify(
    artifacts: tuple[Artifact, ...], registry: Registry, indexed: set[str]
) -> None:
    _require_indexed(artifacts, indexed)
    present = {artifact.relative for artifact in artifacts}
    for path in registry.active:
        if path not in present:
            msg = f"{INDEX}: active artifact is missing: {path}"
            raise ValueError(msg)
    for code, path in registry.retired.items():
        if path in present and path not in registry.active:
            msg = f"{INDEX}: retired code {code} still owns {path}"
            raise ValueError(msg)
    for artifact in artifacts:
        expected = registry.active[artifact.relative]
        current = _code(artifact.heading)
        if artifact.kind == "A":
            number = _ADR.search(artifact.path.name)
            if number is None or f"A{number.group('number')}" != expected:
                msg = f"{artifact.path}: ADR number disagrees with {expected}"
                raise ValueError(msg)
            continue
        if current != expected:
            msg = f"{artifact.path}: heading declares {current}, expected {expected}"
            raise ValueError(msg)


def _rewrite(artifact: Artifact, code: str) -> str:
    if artifact.kind == "A":
        return artifact.heading
    if _code(artifact.heading) is None:
        return f"[{code}] {artifact.heading}"
    return _CODE.sub(f"[{code}] ", artifact.heading, count=1)


def _apply(artifacts: tuple[Artifact, ...], active: dict[str, str]) -> None:
    for artifact in artifacts:
        heading = _rewrite(artifact, active[artifact.relative])
        if heading == artifact.heading:
            continue
        text = artifact.path.read_text(encoding="utf-8")
        if artifact.insert:
            end = text.find("\n---\n", 4)
            if end < 0:
                msg = f"{artifact.path}: unterminated frontmatter"
                raise ValueError(msg)
            boundary = end + len("\n---\n")
            updated = text[:boundary] + f"\n# {heading}\n" + text[boundary:]
        else:
            current = _HEADING.search(text)
            if current is None:
                msg = f"{artifact.path}: no level-one heading to replace"
                raise ValueError(msg)
            updated = text[: current.start()] + f"# {heading}" + text[current.end() :]
        artifact.path.write_text(updated, encoding="utf-8")


def _write_index(root: Path, registry: Registry) -> None:
    rows = [(code, path, "ativo") for path, code in registry.active.items()]
    rows.extend((code, path, "aposentado") for code, path in registry.retired.items())
    header = ("Código", "Caminho", "Estado")
    cells = [(code, f"`{path}`", state) for code, path, state in sorted(rows)]
    widths = [max(len(row[column]) for row in (header, *cells)) for column in range(3)]
    table = [header, tuple("-" * width for width in widths), *cells]
    lines = [
        "# Códigos dos artefatos",
        "",
        "<!-- generated by src/agents_governance/gates/codes_gate.py; do not edit -->",
        "",
        *(
            "| "
            + " | ".join(
                cell.ljust(width) for cell, width in zip(row, widths, strict=True)
            )
            + " |"
            for row in table
        ),
    ]
    (root / INDEX).write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> None:
    """Converge or verify every artifact code against the index.

    Raises:
        ValueError: A code is missing, duplicated, orphaned or disagrees.

    """
    arguments = list(sys.argv[1:] if argv is None else argv)
    mode = "check"
    if "--mode" in arguments:
        mode = arguments[arguments.index("--mode") + 1]
    if mode not in {"apply", "check"}:
        msg = f"unknown mode: {mode}"
        raise ValueError(msg)
    root = (
        Path(arguments[arguments.index("--root") + 1]).resolve()
        if "--root" in arguments
        else checkout_root()
    )
    artifacts = _artifacts(root)
    declared = _declared(root)
    registry = _planned(artifacts, declared, converge=mode == "apply")
    if mode == "apply":
        _apply(artifacts, registry.active)
        _write_index(root, registry)
        sys.stdout.write(f"codes applied: {len(artifacts)} artifacts\n")
        return
    indexed = {path for path, retired in declared.values() if not retired}
    _verify(artifacts, registry, indexed)
    sys.stdout.write(f"codes verified: {len(artifacts)} artifacts\n")


if __name__ == "__main__":
    main()
