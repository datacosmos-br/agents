# Continuous bead governance cycle

## What the cycle is

The operating rhythm that keeps a `bd` ledger from rotting: regenerate the inventory,
reconcile it against the live workspace, classify and re-home beads, verify integrity,
and record evidence — in one repeatable cycle. Run it after every large delivery wave,
before backlog triage, or whenever `bd doctor`/`bd stats` look wrong.

The skill body owns the TOOL reference (flags, output semantics, failure modes); this
reference owns the CYCLE (order, gates, who decides). When both apply, follow the order
here and the tool detail there.

## Why the order is fixed

Each step shrinks the search space of the next: collect reconciles reality first (so
classify/align judge live truth, not stale CSV), classify defines WHAT a bead is, align
defines WHERE it lives, unblock reads the graph those two just cleaned, title/deferred
polish what remains, and the deep-clean gates only pass on a ledger already consistent.
Skipping ahead produces rework: a title pass before classify renames beads that classify
is about to re-parent.

## Canonical flow

`ai-hub run -- scripts/wip-beads.sh` (wip-beads skill bundle) with modes
`collect|classify|align|unblock|title|deferred|all` and flags
`--csv --beads --limits --apply --map --json-report`.

## Cycle steps (execute in order)

### 1. Regenerate CSV (source of truth)

Workspace-local scratch files:

```bash
ai-hub run -- bd list --status open --flat --limit 0 --json > ./wip-beads-open.json
<wip-beads-bundle>/scripts/bd_json_to_csv.py ./wip-beads-open.json ./wip-beads-open.csv
```

### 2. Collect workspace evidence

`ai-hub run -- scripts/wip-beads.sh --mode collect --csv ./wip-beads-open.csv`

- Scans root repo + submodules (declared submodules of the active workspace) + active
  worktrees
- Stamps `WORKSPACE SYNC` evidence via `ai-hub run -- bd note` per bead
- Output: updated CSV with `workspace_evidence` column

### 3. Classify bugfix/hotfix/bug (no epic)

`ai-hub run -- scripts/wip-beads.sh --mode classify --csv ./wip-beads-open.csv`

- Reports beads with `issue_type` in {bugfix,hotfix,bug} that have a parent epic
- Dry-run by default; `--apply` removes the parent after the agent's review
- Law: `bugfix`/`hotfix`/`bug` beads NEVER have epic parent

### 4. Align tasks/features to canonical epics

`ai-hub run -- scripts/wip-beads.sh --mode align --csv ./wip-beads-open.csv`

- Re-parents `task`/`feature` beads under FEW canonical epic families
- Prefers exact epic family from latest plan (§0.4/§0.7) over shallow parents
- One canonical survivor per concept (ADR/plan-defined)

### 5. Unblock dependencies

`ai-hub run -- scripts/wip-beads.sh --mode unblock --csv ./wip-beads-open.csv`

- Prints dependency chains and ready count (zero deps = ready)
- Identifies blocked beads and their blockers
- Output: ready list for next execution wave

### 6. Improve titles/tags

`ai-hub run -- scripts/wip-beads.sh --mode title --csv ./wip-beads-open.csv`

- Normalizes titles to pattern: `[area] <imperative verb> <object>`
- Adds/aligns labels: `P0`–`P3`, `area:<domain>`, `type:<issue_type>`
- Removes stale/duplicate tags

### 7. Adjust deferred statuses

`ai-hub run -- scripts/wip-beads.sh --mode deferred --csv ./wip-beads-open.csv`

- Deferred (❄) beads get revalidation notes, not silent reopening
- If revalidation proves scope alive → remove deferred, add evidence note
- If scope gone → close `OBSOLETE` with proof

### 8. Doctor deep-clean (test pollution + orphans)

```bash
ai-hub run -- bd doctor --check=validate --json
ai-hub run -- bd doctor --check=pollution --json
ai-hub run -- bd orphans --json
```

- **Test pollution**: `validate`/`pollution` reports a count but does not identify IDs.
  The detection criterion (extracted from bd 1.2.2) is a TITLE regex `^test[-:]`,
  case-insensitive — so legitimate beads like "test-law: ..." false-positive on it.
  Enumerate the complete ledger with
  `ai-hub run -- bd list --all --flat --limit 0 --json`, reproduce the criterion,
  inspect each hit with `ai-hub run -- bd show <id> --json`. A proven artifact closes
  (max 20/batch):
  `ai-hub run -- bd close <id> --force --reason "OBSOLETE: test artifact; see bd show <id>"`.
  A false positive gets its TITLE reworded past the regex — renaming preserves the
  description and clears the flag without touching closed history.
- **Orphans**: `ai-hub run -- bd orphans` reports commit-referenced issues that remain
  open/in_progress; it is not itself a dependency-graph report. Two causes, two fixes:
  (a) the referenced commit delivered only a SLICE of scope — keep the bead open and
  justify the flag with `ai-hub run -- bd note` (closing = false green); (b) fully
  delivered — close DONE with cmd/cwd/exit/output. True graph defects get fixed at the
  cause: `ai-hub run -- bd update <id> --parent <canonical>` or
  `ai-hub run -- bd dep remove <id> <dead-id>`. Re-run both gates until clean or each
  exception is justified on the coordinator bead.
- **Status-delta audit**: after every batch, diff the pre-cycle CSV against a fresh
  `ai-hub run -- bd list --all --flat --limit 0 --json` snapshot. Classify each status
  change as external lane activity (`updated_at` + owner) or an effect of this cycle;
  record the former, correct any unintended cycle effects forward at their owners. No
  unclassified drift — this is the proof you touched only what you planned.

### 9. Validate (mandatory after each batch)

```bash
ai-hub run -- bd doctor --check=validate                         # zero errors AND zero warnings required
ai-hub run -- bd find-duplicates --status open --limit 50 --json # output must be empty
ai-hub run -- bd orphans                                         # zero new orphans
```

Why these three: doctor proves internal consistency, dedup proves one survivor per
concept, orphans proves git history agrees with the ledger. A batch that skips them can
have "succeeded" while corrupting the graph.

- Cap 20 closes per batch (`bd batch`)
- Re-run dedup gate + validation after each batch
- Record pre/post counts on coordinator bead

Governance law, performance law, evidence format and completion criteria for the cycle:
[cycle law](cycle-law.md).
