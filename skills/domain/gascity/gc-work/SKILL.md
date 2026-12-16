---
name: gc-work
description: "Conduz o ciclo de uma bead no Gas City: claim, hook, ready e close. USE FOR: agente pegar, executar ou fechar trabalho do Gas City."
allowed-tools: Bash(ai-hub run -- gc *)
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0008","detect:opt-in:gc-work","effective:2026-08-30","route:agent","route:project","subject:gascity","usage:on-demand"]'
---

## Verification (mandatory)

Before acting on any bead, verify it under `rules/workflow/beads-traceability.md` and
run the session context cycle of `rules/workflow/context-record.md`.

# Work Items (Beads)

Everything in Gas City is a bead — tasks, messages, molecules, convoys. The `gc bd` CLI
is the primary interface for bead CRUD. Follow the complete
[procedure](references/router-procedure.md) and preserve its owners, evidence contracts,
failure propagation, and required output standard.
