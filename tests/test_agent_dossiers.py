# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Validate the 10-agent dossier corpus, TOCs, sources, and neutral agent profiles."""

from __future__ import annotations

import re
from pathlib import Path

from agents_governance import audit_agent_profiles

_REPO_ROOT = Path(__file__).resolve().parents[1]
_AGENTS_DOCS = _REPO_ROOT / "docs" / "agents"
_FLEET_AGENT_COUNT = 10
_REQUIRED_HEADINGS = (
    "## Comportamento e descoberta nativa",
    "## Como configurar",
    "## Como precisa ser configurado na frota",
    "## Boas práticas (canônicas e de terceiros)",
    "## Fontes",
)
_DOSSIER_LINK = re.compile(r"^- \[[^\]]+\]\(([a-z0-9-]+\.md)\)$", re.MULTILINE)
_HTTP_LINK = re.compile(r"https?://\S+")


def test_agent_dossiers_bijection_and_structure() -> None:
    """Every fleet agent listed in docs/agents/README.md has a standardized dossier."""
    index_text = (_AGENTS_DOCS / "README.md").read_text(encoding="utf-8")
    linked = sorted(_DOSSIER_LINK.findall(index_text))
    physical = sorted(
        path.name for path in _AGENTS_DOCS.glob("*.md") if path.name != "README.md"
    )
    assert len(physical) == _FLEET_AGENT_COUNT
    assert linked == physical

    for filename in physical:
        text = (_AGENTS_DOCS / filename).read_text(encoding="utf-8")
        toc = re.search(
            r"<!-- TOC START -->(.*?)<!-- TOC END -->", text, re.DOTALL
        )
        assert toc and len(
            re.findall(r"^- \[[^\]]+\]\(#[a-z0-9-]+\)$", toc.group(1), re.MULTILINE)
        ) == len(_REQUIRED_HEADINGS), filename
        for heading in _REQUIRED_HEADINGS:
            assert heading in text, f"{filename}: missing {heading}"
        sources = text.partition("## Fontes")[2]
        assert _HTTP_LINK.search(sources), f"{filename}: missing external source URL"


def test_neutral_agent_profiles_conform_to_documented_contract() -> None:
    """All profiles in agents/ pass contract audit with valid modes and scopes."""
    profiles = audit_agent_profiles(_REPO_ROOT)
    assert profiles
    for profile in profiles:
        assert profile.distribution in {"agent-wide", "project-wide"}
        if profile.distribution == "agent-wide":
            assert profile.activation == "always"
        else:
            assert profile.activation != "always"
        assert profile.mode in {"debug", "execute", "operate", "plan", "review"}
