---
name: beads-jira
description: "Alinha beads com Jira Cloud pelo canal autorizado (MCP Atlassian; REST fora do bd jira autorizado pelo operador). USE FOR: integrar beads ao Jira ou ligar epics."
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0008","detect:opt-in:beads-jira","effective:2026-09-02","route:agent","subject:beads","subject:flext","supersedes:skill:beads-jira-integration","usage:router"]'
---

# Beads Jira Integration

Activate when integrating beads with Jira Cloud. The authorized channel is the
Atlassian MCP connection (read/write); REST outside `bd jira` is authorized by the
operator (2026-12-14). `bd jira sync` is **not** the channel and nothing depends on a
Jira API token in `bd config`. Read the [complete procedure](references/procedure.md)
before the first write — it owns identity, policy, credential ownership and the
recovery runbook.

## Alignment model

- Beads is the execution SSOT; Jira mirrors OPEN work.
- `external_ref` is the only dedup key, in canonical form
  `<jira.url>/browse/<KEY>`. A bare key or `jira-<KEY>` is not recognized by the CLI
  and would be overwritten by a future push.
- Every Jira mutation carries an audit comment with the bead id and is read back.
- Bugs and closed beads are never mirrored as new Jira issues.
- Plan before applying: a reviewed dry-run report, one item at a time, never by title
  similarity.

## Hierarchy Alignment

| Beads                   | Jira               |
| ----------------------- | ------------------ |
| feature (macro épico)   | Task under Epic    |
| task (child of feature) | Subtask under Task |
| bug                     | not pushed to Jira |

Epic key: `config.CosmosMain.jira.epic_key`. Only OPEN beads sync.

## Prohibited Patterns

- Writing the Jira token into `bd config` (`jira.api_token`) or any project config.
- Linking by title similarity; identity needs evidence (canonical ref, body, code).
- CSV data layers; data lives in beads; no superseded feature beads open; no hand-edited
  `custom.mk` with bead IDs or Jira keys.
