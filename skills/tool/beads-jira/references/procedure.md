# Epic-Link Gap Procedure

The authorized channel for Jira is the Atlassian MCP connection (read/write); REST
outside `bd jira` is authorized by the operator (2026-12-14). `bd jira sync` is not the
channel: it does not map `parent`, comments or assignee, and it must never depend on a
token in `bd config`. The FLEXT service below remains the only custom code for epic
linking when a repository needs it.

## Service

`CosmosMainJiraService(s)` in `src/cosmos_main/services/jira.py` with:

- `fetch_unparented() -> r[Sequence[m.JiraIssueRef]]` — list Jira issues without a
  parent that belong to the configured project.
- `link_to_epic(plan: JiraLinkRequest) -> r[Sequence[m.JiraLinkPlan]]` — set `parent` on
  each issue via `u.Cli.run_raw(("curl", ...))`.

HTTP calls use `u.Cli.run_raw` (never `urllib.request`, `requests`, or `httpx`).
Credentials belong to the MCP connection (OAuth) and, for FLEXT code, to the AI Hub
credential projection (ADR-0040) — never to `bd config` (`jira.api_token`), settings,
config YAML or env files. The first exception escapes; no retry, no fallback, no
catch-to-None.

## Recovery Runbook: duplicate/unparented tickets

1. Inventory the damage through the MCP: JQL
   `project = COSM206 AND parent IS EMPTY AND created >= "<date>"`.
2. Decide per ticket: the ledger's canonical `external_ref` copy is the owner; strays
   transition to Done with comment `duplicate from sync <date>; canonical mirror is <key>`,
   or get a bead if the work is real and unowned.
3. Apply only reviewed diffs through the MCP, each with an audit comment naming the bead.
4. Prove: the parity pass is a no-op (ref ↔ key ↔ status ↔ priority), and every open
   mirrored bead has one canonical ref.

## Model

`src/cosmos_main/_models/jira.py` — declaration-only Pydantic 2 models:

- `m.CosmosMain.JiraIssueRef(key: str, summary: str = "")` — frozen.
- `m.CosmosMain.JiraLinkPlan(bead_id: str, jira_key: str, epic_key: str)` — frozen.

## Protocol

`src/cosmos_main/_protocols/jira.py`:

- `p.CosmosMain.JiraLinkRequest` — `Protocol` with `epic_key: str` and
  `issue_keys: Sequence[str]` read-only properties.

## Settings and Config

Settings fields in `src/cosmos_main/_models/settings.py`:

```python
jira_base_url: str = ""
jira_project_key: str = ""
jira_epic_key: str = ""
```

Config values in `src/cosmos_main/config/cosmos-main.yaml`:

```yaml
jira:
  base_url: https://datacosmos.atlassian.net
  project_key: COSM206
  epic_key: COSM206-148
```

## MRO Registration

Add `CosmosMainJiraService` to the `CosmosMainApi` cooperative MRO in
`src/cosmos_main/api.py`. Update lazy exports in `src/cosmos_main/__init__.py`.

## CLI Adapter

`scripts/jira/link_epic.py` — thin `flext_cli` adapter. Calls
`cosmos_main.link_to_epic()`. Zero business logic. Zero HTTP calls. Zero credential
handling.

## Verification

1. `scripts/jira/` contains only `link_epic.py`.
2. No Git-visible `.csv`, `.sh`, or legacy scripts remain; repository-ignored caches are
   outside the inventory.
3. `git status --short` shows only the expected FLEXT artifacts.
4. Every mirrored bead has one canonical `external_ref`, and the MCP parity pass is a
   no-op (ref ↔ key ↔ status ↔ priority).

## Sync Policy (beads is SSOT; Jira mirrors OPEN work)

- Only OPEN beads are mirrored. Closed beads and `bug` type never create Jira issues.
- `external_ref` is the single dedup key and must be canonical
  (`<jira.url>/browse/<KEY>`); a bare key or `jira-<KEY>` is a defect to normalize.
- One bead per Jira key; an N:1 (one bead, two tickets) is documented on the ticket and
  the open bead is the owner.
- A stray Jira ticket the ledger cannot see is audited with
  `project = <KEY> AND parent IS EMPTY AND created >= "<date>"` and either gets a bead
  or transitions to Done with a cause comment.
- No Jira credential lives in `bd config`, transcripts, git or env files.

## Configuration (correlation only)

```bash
bd config set jira.url "https://<instance>.atlassian.net"
bd config set jira.project "<PROJECT_KEY>"
bd config set jira.push_prefix "<bead-prefix>"
bd config set jira.username "<email>"
# NEVER: bd config set jira.api_token "<token>"
```

The token is not a beads config value. It belongs to the MCP connection (OAuth) or to the
AI Hub credential projection; `bd config set jira.api_token` is prohibited.
