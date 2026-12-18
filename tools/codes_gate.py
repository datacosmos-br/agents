# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Assign and verify the global codes of the governance artifacts.

Every rule, skill and command declares one stable code in its level-one heading;
every ADR uses its existing number. ``docs/codes-index.md`` records each
assignment, so a code is never reused or renumbered and a reference can be
resolved from any project. The check mode fails on a missing, duplicated or
orphaned code; the apply mode converges the headings and the index.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from operator import itemgetter
from pathlib import Path

from agents_governance.frontmatter import parse_frontmatter

INDEX = Path("docs/codes-index.md")
_HEADING = re.compile(r"^# (?P<text>.+)$", re.MULTILINE)
_CODE = re.compile(r"^\[(?P<code>[RSCA]\d{4})\] ")
_ROW = re.compile(r"^\| (?P<code>[RSCA]\d{4}) \| `(?P<path>[^`]+)` \|$")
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


def _declared(root: Path) -> dict[str, str]:
    path = root / INDEX
    if not path.exists():
        return {}
    declared: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "`" not in line:
            continue
        row = _ROW.match(line)
        if row is None:
            msg = f"{path}: malformed index row: {line}"
            raise ValueError(msg)
        code = row.group("code")
        artifact = row.group("path")
        if code in declared:
            msg = f"{path}: code declared twice: {code}"
            raise ValueError(msg)
        if artifact in declared.values():
            msg = f"{path}: artifact declared twice: {artifact}"
            raise ValueError(msg)
        declared[code] = artifact
    return declared


def _planned(
    artifacts: tuple[Artifact, ...], declared: dict[str, str]
) -> dict[str, str]:
    by_path = {artifact: code for code, artifact in declared.items()}
    known = {artifact.relative for artifact in artifacts}
    for artifact in sorted(set(by_path) - known):
        msg = f"{INDEX}: indexed artifact is missing: {artifact}"
        raise ValueError(msg)
    maxima = dict.fromkeys(_KINDS, 0)
    for code in declared:
        maxima[code[0]] = max(maxima[code[0]], int(code[1:]))
    planned = dict(by_path)
    used = set(declared)
    for artifact in sorted(artifacts, key=lambda item: item.relative):
        if artifact.relative in planned:
            continue
        if artifact.kind == "A":
            number = _ADR.search(artifact.path.name)
            if number is None:
                msg = f"{artifact.path}: ADR name carries no number"
                raise ValueError(msg)
            code = f"A{number.group('number')}"
            if code in used:
                msg = f"{artifact.path}: ADR code already used: {code}"
                raise ValueError(msg)
        else:
            maxima[artifact.kind] += 1
            code = f"{artifact.kind}{maxima[artifact.kind]:04d}"
        used.add(code)
        planned[artifact.relative] = code
    return planned


def _code(heading: str) -> str | None:
    match = _CODE.match(heading)
    return None if match is None else match.group("code")


def _verify(artifacts: tuple[Artifact, ...], planned: dict[str, str]) -> None:
    for artifact in artifacts:
        expected = planned[artifact.relative]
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


def _apply(artifacts: tuple[Artifact, ...], planned: dict[str, str]) -> None:
    for artifact in artifacts:
        heading = _rewrite(artifact, planned[artifact.relative])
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


def _write_index(root: Path, planned: dict[str, str]) -> None:
    lines = [
        "# Códigos dos artefatos",
        "",
        "<!-- generated by tools/codes_gate.py; do not edit -->",
        "",
        "| Código | Caminho |",
        "| --- | --- |",
    ]
    rows = sorted(planned.items(), key=itemgetter(1))
    lines.extend(f"| {code} | `{path}` |" for path, code in rows)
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
    root = Path(__file__).resolve().parents[1]
    if "--root" in arguments:
        root = Path(arguments[arguments.index("--root") + 1]).resolve()
    artifacts = _artifacts(root)
    planned = _planned(artifacts, _declared(root))
    if mode == "apply":
        _apply(artifacts, planned)
        _write_index(root, planned)
        sys.stdout.write(f"codes applied: {len(artifacts)} artifacts\n")
        return
    _verify(artifacts, planned)
    sys.stdout.write(f"codes verified: {len(artifacts)} artifacts\n")


if __name__ == "__main__":
    main()
