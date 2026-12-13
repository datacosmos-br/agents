# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Compose the session governance capsule from canonical sources.

The capsule is a compact, content-addressed rendering of the always-on
governance contract: the law prelude boundary, every bootstrap rule's
standing summary with its approval tags, and the capability index for
bootstrap skills and all declared commands.

Provider hook scripts, instruction pointers, and runtime plugins never
embed a hand-maintained capsule — they consume this projection. The
SHA-256 digest in the capsule header is the hash of the body, letting
every consumer prove freshness in O(1).
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import TYPE_CHECKING

from agents_governance.approvals import approval_tags

if TYPE_CHECKING:
    from agents_governance.bundle import GovernanceBundle

CAPSULE_MARKER = "AIHUB-GOVERNANCE-CAPSULE v1"
OPCODE_MARKER = "AIHUB-GOVERNANCE"

_CAPSULE_INTRO = (
    "This projection is derived from `GovernanceBundle`; edit canonical "
    "`AGENTS.md`, `rules/`, `skills/`, or `commands/`, never this output. "
    "AI Hub owns publication and provider activation. The operator's newest "
    "request has precedence. Provider hooks are delivery mechanisms, not policy "
    "owners. Each rule below is the standing summary of its canonical file in "
    "`rules/`; open that file when a decision turns on its detail."
)


@dataclass(frozen=True)
class Capsule:
    """A content-addressed session governance capsule.

    *text* is the full on-disk/on-wire string: header comment line, the
    body, and a trailing newline. *body* is everything after the header
    line, rstripped of trailing whitespace — its SHA-256 is the digest
    embedded in the header. *opencode_digest* hashes the full text and
    is used by the OpenCode block marker.
    """

    text: str
    body: str
    digest: str

    @property
    def header(self) -> str:
        """The capsule marker and digest as an HTML comment."""
        return f"<!-- {CAPSULE_MARKER} sha256:{self.digest} -->"

    @property
    def opencode_digest(self) -> str:
        """SHA-256 of the exact UTF-8 text delivered to OpenCode."""
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()


def render_capsule(bundle: GovernanceBundle) -> Capsule:
    """Render the session capsule from the validated governance bundle.

    Returns:
        The composed session text with its integrity digest.

    Raises:
        ValueError: A bootstrap rule lacks its required summary.

    """
    by_identity = {rule.identity: rule for rule in bundle.rules}
    lines: list[str] = [
        "# Generated session governance capsule",
        "",
        _CAPSULE_INTRO,
    ]
    for ident in bundle.config.bootstrap_rules:
        rule = by_identity[ident]
        summary = rule.capsule_summary
        if summary is None:
            msg = f"bootstrap rule {ident} declares no capsule summary"
            raise ValueError(msg)
        lines.extend([
            "",
            f"## Rule `{rule.identity}`",
            "",
            summary.strip(),
            "",
        ])
        approves = approval_tags(rule.tags)
        if approves:
            lines.append(f"<!-- aihub.approval: {'; '.join(approves)} -->")
    lines.extend([
        "",
        "## Capability indexes",
        "",
        f"Skills: {', '.join(bundle.config.bootstrap_skills)}",
        f"Commands: {', '.join(cmd.name for cmd in bundle.commands)}",
    ])
    body = "\n".join(lines)
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
    text = f"<!-- {CAPSULE_MARKER} sha256:{digest} -->\n{body}\n"
    return Capsule(text, body, digest)


__all__ = ("CAPSULE_MARKER", "OPCODE_MARKER", "Capsule", "render_capsule")
