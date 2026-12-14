# Beads ↔ Jira Alignment Procedure (MCP Atlassian)

Operator order 2026-12-14: the beads↔Jira link through `bd config set jira.api_token`
is exterminated. Align through the MCP Atlassian tools and never configure `jira.*` in
`bd config`.

## Identity rule

- `external_ref` on the bead holds the Jira key, written only via
  `bd update <bead> --external-ref <KEY>` after reading that issue through MCP.
- The Jira key is canonical on the Jira side; the bead id is canonical on the beads
  side. Neither system infers an identity it did not read.

## Read before write

1. `getAccessibleAtlassianResources` once per session; reuse the returned cloudId.
2. `getJiraIssue` for summary, status, parent, priority, labels and description.
3. `searchJiraIssuesUsingJql` for the inventory (`project = <KEY> ORDER BY key ASC`,
   paginated; `searchResultMode: count` when only the total is needed).

## Alignment writes

- Mirror one open bead: only when it carries no `external_ref` yet, `createJiraIssue`,
  read the returned key back with `getJiraIssue`, and only then write it with
  `bd update <bead> --external-ref <KEY>`. A bead that already has `external_ref` is
  never mirrored again. A failed `bd update` after a create leaves an orphan ticket:
  audit it with the recovery JQL below and record the orphan on the bead.
- Parent/epic link: `editJiraIssue` with the parent field; never a bespoke service.
- Status mirror: `transitionJiraIssue` only for a state change decided on the bead.
- Traceability: `addOrEditJiraIssueComment` naming the bead, and `bd update <bead>
  --append-notes` naming the key and status. Read both back.

## Hierarchy

| Beads                   | Jira               |
| ----------------------- | ------------------ |
| feature (macro épico)   | Task under Epic    |
| task (child of feature) | Subtask under Task |
| bug                     | not pushed to Jira |

Only OPEN beads mirror to Jira. Closed beads and bugs stay in beads.

## Recovery runbook: unparented or duplicate tickets

1. Inventory through MCP: `project = <KEY> AND parent IS EMPTY AND created >= "<date>"`.
2. Decide per ticket: the bead's `external_ref` copy is canonical; strays transition
   with `transitionJiraIssue` and a comment
   `duplicate from alignment <date>; canonical mirror is <key>`.
3. Re-read the bead (`bd show <id>`) and the issue (`getJiraIssue`) after each change.
4. Prove: every open mirror key resolves in Jira and every referenced key exists on a
   bead; report unresolved items with an owner and the next step.

## Verification

- `bd config list` of every store shows no `jira.*` key.
- Every open mirror bead has `external_ref`, and each referenced key was read back from
  Jira in the same session.
- One alignment pass is idempotent: the second read finds no pending difference.
