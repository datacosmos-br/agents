---
name: workspace-toolchain
description: "Decide onde cada binário, pin de ferramenta e PATH pertence no workspace. USE FOR: precisar instalar ou fixar uma ferramenta ou decidir seu dono. DO NOT USE FOR: mudança geral de código sem pergunta de dono de ferramenta."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","usage:router"]'
  version: 1.0.0
---

# Workspace Toolchain

Activate when a task needs a binary, runtime dependency, PATH surface, tool pin, local
environment, or a decision about where that tool belongs. General code changes without a
tool-ownership question do not activate it.

Resolve the tool layer and its one canonical owner before any effect. Host tools,
project fleet tools, project-specific tools, and development dependencies have different
owners and generators; a host decision never becomes a project pin by proximity or
convenience. Follow the [ownership procedure](references/procedure.md) for the exact routing and
runtime proof.

Never write a generated tool surface by hand or add an undeclared PATH entry, alias,
checkout dependency, keyring, retry, fallback, or duplicate installer. The first missing
owner, conflicting owner, invalid pin, failed generator, or failed runtime check stops
the workflow unchanged.

- Dependency floors vs ceilings: floors written into flext-infra `config/codegen.yaml`
  `dependency_profiles` must never exceed a transitive ceiling coming from another
  member's third-party dependency (resolver cannot satisfy floor > ceiling, e.g. click
  floored 8.5.0 against meltano's `click<8.4`). When adding/raising a floor a
  third-party package caps, keep the floor <= ceiling and record the ceiling in the
  profile comment.
- System-owned binaries vs mise: `make`, `curl`, and `git` are system package-manager
  binaries — never declare them as mise-managed tools. Mise shims for them break
  bootstrap credential paths and PATH resolution; the host package manager is their only
  owner.
- Locked-runtime preflight for debt maps (ADR-0028): a census, smell or enforcement
  finding counts only when the installed dependency commit (`direct_url.json`
  `vcs_info.commit_id`) equals the commit the lock resolves; on mismatch, sync through
  the declared upgrade verb and recompute before planning.
- Root ownership: binaries, virtualenvs and activated tools belong to the workspace
  root, never to a subproject checkout; a toolchain pin is declared once in mise/locks
  and every other copy or installer is deleted in the same cutover.
