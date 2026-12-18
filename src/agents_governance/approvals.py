# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Typed approval-authority tags: effective dates and ADR references.

``docs/adr`` is the only approval authority for ``decision:`` lineage. ADR
documents are discovered physically at validation time; nothing hand-maintained
enumerates approvals.

``supersedes:`` carries two forms. A document reference records approval
lineage and resolves into ``docs/``. An artifact identity — the same
``kind:path`` grammar ``config/governance.json`` already uses — records that
this artifact replaced another one, and :func:`audit_precedence` requires the
named artifact to be absent from the active inventory. Old and new coexisting
is the residue defect the recency law exists to forbid.

``effective:`` is a UTC calendar date used to order semantic artifacts by
recency at the point of use.

A malformed, impossible, future-dated, or unresolvable reference fails loud.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path

from agents_governance._git import checked_git, read_git

_EFFECTIVE_TAG = re.compile(r"effective:(\d{4})-(\d{2})-(\d{2})\Z")
_DECISION_TAG = re.compile(r"decision:(.+)\Z")
_SUPERSEDES_TAG = re.compile(r"supersedes:(.+)\Z")
_APPROVAL_REFERENCE = re.compile(r"ADR-\d{4}\Z")
_SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
_ARTIFACT_IDENTITY = re.compile(
    rf"(?:rule:{_SLUG}(?:/{_SLUG})*|(?:skill|command):{_SLUG})\Z"
)

_ADR_DIRECTORY = Path("docs") / "adr"

APPROVAL_NAMESPACES = frozenset({"decision", "effective", "supersedes"})
_APPROVAL_PREFIXES = tuple(f"{namespace}:" for namespace in sorted(APPROVAL_NAMESPACES))


def _reference(tag: str, kind: str, pattern: re.Pattern[str]) -> str:
    match = pattern.fullmatch(tag)
    if match is None:
        msg = f"malformed {kind} tag: {tag!r}"
        raise ValueError(msg)
    reference = match.group(1)
    if _APPROVAL_REFERENCE.fullmatch(reference) is None:
        msg = f"unsupported approval reference in {kind} tag: {tag!r}"
        raise ValueError(msg)
    return reference


def validate_effective_tag(tag: str) -> None:
    """Validate one effective tag as a non-future UTC calendar date.

    Raises:
        ValueError: The tag is malformed or its date is invalid or in the future.

    """
    match = _EFFECTIVE_TAG.fullmatch(tag)
    if match is None:
        msg = f"malformed effective tag: {tag!r}"
        raise ValueError(msg)
    year, month, day = (int(part) for part in match.groups())
    effective = date(year, month, day)
    if effective > datetime.now(tz=UTC).date():
        msg = f"effective date is in the future: {tag!r}"
        raise ValueError(msg)


def validate_decision_tag(tag: str) -> str:
    """Return the approved decision identifier encoded by the tag.

    Returns:
        The reference without its namespace.

    """
    return _reference(tag, "decision", _DECISION_TAG)


def supersedes_identity(tag: str) -> str | None:
    """Return the artifact identity a supersedes tag names, or None for lineage.

    Raises:
        ValueError: The supersedes tag is malformed.

    """
    match = _SUPERSEDES_TAG.fullmatch(tag)
    if match is None:
        msg = f"malformed supersedes tag: {tag!r}"
        raise ValueError(msg)
    reference = match.group(1)
    if _ARTIFACT_IDENTITY.fullmatch(reference) is None:
        return None
    return reference


def validate_supersedes_tag(tag: str) -> str:
    """Validate a supersedes tag in either the identity or the lineage form.

    Returns:
        The predecessor identity or approval reference.

    """
    identity = supersedes_identity(tag)
    if identity is not None:
        return identity
    return _reference(tag, "supersedes", _SUPERSEDES_TAG)


def resolve_reference(root: Path, reference: str) -> Path:
    """Resolve one approval reference to exactly one physical docs/ document.

    Returns:
        The sole matching document path.

    Raises:
        ValueError: The reference has no match or is ambiguous.

    """
    directory = _ADR_DIRECTORY
    pattern = f"{reference}-*.md"
    matches = tuple(sorted((root / directory).glob(pattern)))
    if len(matches) != 1:
        msg = (
            "approval reference does not resolve to exactly one document: "
            f"{reference!r} -> {directory / pattern}"
        )
        raise ValueError(msg)
    return matches[0]


def resolve_approval_tags(root: Path, tags: tuple[str, ...], source: Path) -> None:
    """Validate format and resolution of every approval tag or raise loud.

    Raises:
        ValueError: A required tag is absent or repeated, a tag is malformed
            or future-dated, or a document reference fails to resolve uniquely.

    """
    for kind in ("decision", "effective"):
        matching = tuple(tag for tag in tags if tag.startswith(f"{kind}:"))
        if len(matching) != 1:
            msg = f"{source}: requires exactly one {kind}: tag; got {len(matching)}"
            raise ValueError(msg)
    for tag in tags:
        if tag.startswith("effective:"):
            validate_effective_tag(tag)
        elif tag.startswith("decision:"):
            resolve_reference(root, validate_decision_tag(tag))
        elif tag.startswith("supersedes:"):
            reference = validate_supersedes_tag(tag)
            if supersedes_identity(tag) is None:
                resolve_reference(root, reference)


@dataclass(frozen=True)
class ApprovedArtifact:
    """One active artifact carrying approval tags, addressed by its identity."""

    identity: str
    tags: tuple[str, ...]
    source: Path


def _history_pathspec(identity: str) -> str:
    kind, name = identity.split(":", 1)
    if kind == "rule":
        return f"rules/{name}.md"
    if kind == "skill":
        return f":(glob)skills/**/{name}/SKILL.md"
    if kind == "command":
        return f":(glob)commands/**/{name}.md"
    msg = f"unsupported artifact identity: {identity!r}"
    raise ValueError(msg)


def _historical_paths(root: Path, identities: tuple[str, ...]) -> frozenset[str]:
    """Return every path HEAD's history recorded under the identities' pathspecs.

    One ``git log`` answers all superseded identities at once; a process per
    identity made this proof half of every bundle load.
    """
    if not identities:
        return frozenset()
    paths = checked_git(
        root,
        "log",
        "--format=",
        "--name-only",
        "--no-renames",
        "HEAD",
        "--",
        *sorted({_history_pathspec(identity) for identity in identities}),
    )
    return frozenset(line for line in paths.splitlines() if line)


def _historical_match(identity: str, path: str) -> bool:
    """Apply ``_history_pathspec`` to one historical path.

    Returns:
        Whether the path is a historical location of the identity.

    Raises:
        ValueError: If the identity kind has no history pathspec.

    """
    kind, name = identity.split(":", 1)
    parts = path.split("/")
    if kind == "rule":
        return path == f"rules/{name}.md"
    if kind == "skill":
        return path.startswith("skills/") and path.endswith(f"/{name}/SKILL.md")
    if kind == "command":
        return parts[0] == "commands" and parts[-1] == f"{name}.md"
    message = f"unsupported artifact identity: {identity!r}"
    raise ValueError(message)


def _history_available(root: Path) -> bool:
    """Return True only when root is the authored Git repository itself.

    The historical-presence proof needs Git history rooted at the authored
    repository. The packaged distribution is a history-free snapshot by
    design (ADR-0006): its ``_data`` root is not a repository, and merely
    residing inside some unrelated work tree (a consumer's checkout) grants
    no authority over this catalog's history. There the active-inventory
    absence proof still applies in full; the history proof already ran at
    authoring time.

    Git exits 128 both for a legal absence and for every other fatal probe
    failure, so the exit code alone cannot carry the absence contract. The
    probe therefore pins ``LC_ALL=C``: Git's message catalog is bypassed and
    the absence diagnostic is the same under every operator locale.

    Raises:
        ValueError: Git cannot inspect the checkout for a reason other than absence.

    """
    status, stdout, stderr = read_git(root, "rev-parse", "--show-toplevel")
    if status == 0:
        if Path(stdout.strip()).resolve() != root.resolve():
            return False
        shallow_status, shallow_out, _ = read_git(
            root, "rev-parse", "--is-shallow-repository"
        )
        return not (shallow_status == 0 and shallow_out.strip() == "true")
    if "not a git repository" in stderr:
        return False
    msg = f"git history probe failed for {root}: {stderr.strip()}"
    raise ValueError(msg)


def audit_precedence(root: Path, artifacts: tuple[ApprovedArtifact, ...]) -> None:
    """Require every superseded artifact to be retired from the active inventory.

    An artifact that declares ``supersedes:<kind>:<path>`` asserts it replaced
    that artifact. The assertion is machine-checkable exactly once: the named
    artifact must no longer be active. Keeping both is the old/new coexistence
    the recency law forbids, so it raises instead of being ordered silently.
    Inside the authored work tree the named artifact must additionally resolve
    through Git history; the packaged snapshot carries no history (ADR-0006).

    Raises:
        ValueError: An identity is duplicated or its declared predecessor is invalid.

    """
    active = {artifact.identity: artifact for artifact in artifacts}
    if len(active) != len(artifacts):
        duplicated = sorted(
            identity
            for identity in active
            if sum(one.identity == identity for one in artifacts) > 1
        )
        msg = f"duplicate artifact identity: {duplicated[0]}"
        raise ValueError(msg)
    superseded_by: list[tuple[str, Path]] = []
    for artifact in sorted(artifacts, key=lambda one: one.identity):
        for tag in artifact.tags:
            if not tag.startswith("supersedes:"):
                continue
            identity = supersedes_identity(tag)
            if identity is None:
                continue
            superseded = active.get(identity)
            if superseded is not None:
                msg = (
                    f"{artifact.source}: supersedes {identity!r}, which is still "
                    f"active at {superseded.source}; retire it in this change"
                )
                raise ValueError(msg)
            superseded_by.append((identity, artifact.source))
    if not superseded_by or not _history_available(root):
        return
    historical = _historical_paths(
        root, tuple(identity for identity, _ in superseded_by)
    )
    for identity, source in superseded_by:
        if not any(_historical_match(identity, path) for path in historical):
            message = (
                f"{source}: supersedes {identity!r}, which does not resolve through "
                "Git history"
            )
            raise ValueError(message)


def core_tags(tags: tuple[str, ...]) -> tuple[str, ...]:
    """Return the tags outside the approval namespaces, order preserved."""
    return tuple(tag for tag in tags if not tag.startswith(_APPROVAL_PREFIXES))


def approval_tags(tags: tuple[str, ...]) -> tuple[str, ...]:
    """Return the approval-namespaced tags, order preserved."""
    return tuple(tag for tag in tags if tag.startswith(_APPROVAL_PREFIXES))


__all__ = (
    "APPROVAL_NAMESPACES",
    "ApprovedArtifact",
    "approval_tags",
    "audit_precedence",
    "core_tags",
    "resolve_approval_tags",
    "resolve_reference",
    "supersedes_identity",
    "validate_decision_tag",
    "validate_effective_tag",
    "validate_supersedes_tag",
)
