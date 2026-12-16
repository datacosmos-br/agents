---
name: gc-agents
description: "Gerencia agentes do Gas City: ciclo de sessão, capacidade de pool, drain, restart e reconciliação. USE FOR: operar sessões ou pools de agentes do Gas City."
allowed-tools: Bash(ai-hub run -- gc *)
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0008","detect:opt-in:gc-agents","effective:2026-08-30","route:agent","route:project","subject:gascity","usage:on-demand"]'
---

## Verification (mandatory)

Before acting on any bead, verify it under `rules/workflow/beads-traceability.md` and
run the session context cycle of `rules/workflow/context-record.md`.

# Agent Management

Agents are the workers in a Gas City workspace. Each runs in its own session (tmux pane,
container, etc). Follow the complete [procedure](references/router-procedure.md) and
preserve its owners, evidence contracts, failure propagation, and required output
standard.

For session state, the controller reconciliation tick, the drain/restart handshake, pool
capacity keys, and claim identity, read
[lifecycle reconciliation](references/lifecycle-reconciliation.md) before diagnosing a
session that will not start, will not stop, restarts in a loop, or ignores a drain.

Managed availability is proven by `systemctl --user`, `ai-hub run -- gc order check`,
supervisor log, and Dolt runtime publication—not by a process census. Never send a
signal to a process inside a unit; ask the unit owner to stop or restart.
