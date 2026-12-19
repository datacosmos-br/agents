---
name: ws-lifecycle
description: "Conduz o ciclo de vida de workspaces no Gas City. USE FOR: criar, usar ou aposentar um workspace gerenciado."
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0008","detect:opt-in:gascity","effective:2026-08-30","route:agent","subject:gascity","supersedes:skill:gascity-workspace-lifecycle","usage:on-demand"]'
---

## Verification (mandatory)

Before bead effects, verify the bead under `rules/workflow/beads-traceability.md`.

# [S0147] Gas City Workspace Lifecycle

Activate only when the workflow explicitly selects a Gas City-managed workspace decision
(`gc-city` skill); installation or detection is not selection. Derive all placement and
identity from the declared city, rig, pinned Pack, agent, formula, provider, Beads store
and physical workspace; never infer or locally recreate configuration.

While runtime is suspended, validate supplied configuration statically and make no
workspace or runtime effect. A missing or conflicting declaration is the first cause; do
not invent a path, use a loose clone, worktree, temporary or cross-repository location,
translate another runtime's command, or substitute a provider.

Before effects read [execution modes](references/execution-modes.md); never mix modes or
use `make work`.

After explicit restoration, validate the complete placement graph, current owner
interface, authority, and non-derivable current-process credentials before creation or
dispatch. Apply one owner-selected workspace path atomically. The first runtime,
provider, filesystem, child, or publication failure propagates unchanged; do not retry,
retain a partial workspace, or fall back to another path, provider, model, credential
source, or compatibility interface.
