# Beads ↔ Jira Alignment Procedure (MCP Atlassian)

The authorized channel for Jira is the Atlassian MCP connection (read/write). `bd jira
sync` is not the channel: it does not map `parent`, comments or assignee, and must
never depend on a token in `bd config`. The FLEXT service below remains the only
custom code for epic linking when a repository needs it.

## Identity rule

- `external_ref` on the bead holds the Jira key, written only via
  `bd update <bead> --external-ref <KEY>` after reading that issue through MCP.
- The Jira key is canonical on the Jira side; the bead id is canonical on the beads
  side. Neither system infers an identity it did not read.

## Read before write

HTTP calls use `u.Cli.run_raw` (never `urllib.request`, `requests`, or `httpx`).
Credentials belong to the MCP connection (OAuth) and, for FLEXT code, to the AI Hub
credential projection (ADR-0040) — never to `bd config` (`jira.api_token`), settings,
config YAML or env files. The first exception escapes; no retry, no fallback, no
catch-to-None.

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

## Verification

1. Every open mirrored bead has one canonical `external_ref`, and each referenced key was
   read back from Jira in the same session.
2. One alignment pass is idempotent: the second read finds no pending difference
   (ref ↔ key ↔ status ↔ priority).
3. No Jira credential lives in `bd config`, transcripts, git or env files.
