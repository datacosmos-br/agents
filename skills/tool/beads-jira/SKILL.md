---
name: beads-jira
description: "Alinha beads com o Jira Cloud via MCP Atlassian. USE FOR: integrar beads ao Jira ou ligar epics."
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0008","detect:opt-in:beads-jira","effective:2026-12-14","route:agent","subject:beads","subject:flext","supersedes:skill:beads-jira-integration","usage:router"]'
---

# Beads Jira Integration

Activate when aligning beads with Jira Cloud. Jira is reached through the MCP
Atlassian tools, which read and write it directly; the `bd` CLI never holds Jira
credentials. Read the [complete procedure](references/procedure.md) before the first
write — it owns the identity rule, the alignment policy and the recovery runbook.

## Alignment (MCP Atlassian)

1. Resolve the site once with `getAccessibleAtlassianResources` and reuse its cloudId.
2. Read the Jira issue (`getJiraIssue`) before writing anything.
3. The bead's `external_ref` is the single bidirectional key, written only through
   `bd update <id> --external-ref <JIRA-KEY>` after that verified read.
4. Record the mirror on both sides: one Jira comment naming the bead, one bead note
   naming the Jira key and its status.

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

Parent links, priorities and status transitions are edited on the Jira side through
`editJiraIssue`/`transitionJiraIssue`, never by a custom HTTP service. Only OPEN beads
mirror to Jira.

## Prohibited Patterns

- `bd config set jira.*` or any Jira credential held by beads, the shell or files.
- Direct REST calls outside the MCP tools (`curl`, `urllib.request`, `requests`,
  `httpx` included).
- Linking by title similarity; identity needs evidence (canonical ref, body, code).
- CSV data layers; data lives in beads; no superseded feature beads open; no hand-edited
  `custom.mk` with bead IDs or Jira keys.
