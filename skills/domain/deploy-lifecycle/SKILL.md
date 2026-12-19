---
name: deploy-lifecycle
description: "Liga projeto, commit integrado, release imutável e deploy de runtime antes de efeitos. USE FOR: construir, liberar ou implantar um projeto num alvo de runtime."
license: MIT
metadata:
  aihub.tags: '["activation:detected","decision:ADR-0008","detect:selected-tag:internal","detect:selected-tag:third-party-fork","effective:2026-09-04","route:project","subject:deployment","supersedes:skill:deployment-lifecycle","usage:router"]'
---

# [S0065] Deployment lifecycle

Resolve project profile, source identity, upstream identity when applicable, integrated
commit, manifest-owned runtime, build owner, deployment target, and native acceptance
command before effects. Development state and source checkout execution are not
deployment evidence.

Build one immutable artifact from the integrated commit, record its version and digest,
stage on the destination filesystem, exercise the native public surface, activate
atomically, and prove the installed artifact and configuration after activation. A
failure preserves the previous active state, remains red, and leaves no partial
candidate.

For `third_party_fork`, compose this procedure with `upstream-forks`; do not introduce
local architecture, DI, typing, or language modernization.
