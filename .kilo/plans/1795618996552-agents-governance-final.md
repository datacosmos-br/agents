# Plan: close agents governance debts to DONE

**Revision:** 2026-11-29.1 · **Author:** Marlon Costa <marlon.costa@datacosmos.com.br> · Datacosmos.

> **Status: IN PROGRESS.** Preserve the remaining acceptance and Bead identities below.
> Integrated implementation and CI evidence do not establish live tracker closure or
> AI Hub publication to recipient agents.

Goal: leave **no** open debt in `~/agents` for (a) `docs/plans/*` status, (b) skill
placement/duplication, (c) `lane-guard` worktree wording, (d) the 2026-11-25 plan's
self-contradiction, (e) `mise.lock` version skew, **(f) gate contract contradiction**,
**(g) plan deletion vs status-block deviation**, **(h) active plan stale refs**,
**(i) open governance beads**, **(j) unaudited rules/commands/agents/skills**. Then land via
one cycle (hook + CI) and re-prove.

## Current owners and integrated evidence

[ADR-0042](../../docs/adr/ADR-0042-single-check-gate.md) resolves the gate choice that
was still open in the 2026-11-26 handoff and supersedes ADR-0041. The
[delivery doctrine](../../rules/workflow/agent-delivery-doctrine.md#the-delivery-cycle),
[canonical commands](../../rules/workflow/canonical-commands.md), root
[Makefile](../../Makefile) and [validation guide](../../VALIDATE_ON_CHANGE.md) own
execution. This repository's native incremental test verb is `make test`.
`make upg` alone changes locks. The active operator's setup/check convergence,
runtime, tests and integration requirements remain applicable; this plan supplies
neither a competing command sequence nor a gate bypass.

PRs #451/#452/#453 implemented the single check gate and fixed-point convergence.
PRs #455/#456/#458/#457 subsequently reconciled documentation and preserved WIP in
integration `b1b1a5ba91fc253ed2a9b97c6114855ac0774c28`.
[Integrated CI 46197373707 / job 141141527358](https://github.com/datacosmos-br/agents/actions/runs/46197373707/job/141141527358)
executed that exact SHA on 2026-11-28: setup and check passed; isolated sdist and
wheel 0.7.1 each exposed 241 resources, 1,243 neutral catalog entries and 128 skills;
Waza proved two identical generations and 128 suites. Incremental tests reported
`collected=108 executed=0 deselected=108 integrity=ok`: an integrity-checked cache
hit, not 108 newly executed tests. These receipts are not transferred to later edits.

The [2026-11-26 handoff as retained in Git](https://github.com/datacosmos-br/agents/blob/b1b1a5ba91fc253ed2a9b97c6114855ac0774c28/.kilo/plans/1795618996552-agents-governance-final.md)
preserves the prior false DONE finding, measured counts, dirty-checkout snapshot,
old gate alternatives and their original evidence. They are historical observations,
not a current command catalog or live tracker inventory.

## Ordered tasks and retained acceptance

### A–E. Preserve landed work

- **A — Plan records:** preserve the authorized removal of delivered/superseded plans
  recorded at `fa89696b` and the ADR-0022/0023 reference repairs. Git is recovery;
  do not restore those records as local backups.
- **B — Skill placement:** retain the landed moves of `clean-architecture` and
  `dep-injection` to `skills/project-wide/architecture/`, and `runtime-level` to
  `skills/technology/`, with the ADR-0002 amendment. Keep `upstream-forks` in
  `domain/`; regrouping it remains outside this work.
- **C — Lane wording:** retain the landed `lane-guard` correction without reviving
  the rejected universal worktree rule (`ag-wibx.2`).
- **D — Mise compatibility:** the handoff reported the lock-format warning repaired
  at the host shim. Revalidate `ag-b3hm` and the AI Hub owner `ag-24cl` against
  current runtime evidence; never repair compatibility by hand-editing a lock.
- **E — Earlier landings:** #444/#445 and `b8c1d6ea` are historical integration
  evidence. They neither close the remaining scope nor qualify a new candidate.

### F. Gate contract — implementation landed, candidate qualification required

- F1 Read ADR-0042 and the branch-matched Makefile, hook and CI owners.
- F2 Preserve the implemented local convergence and CI verify-only behavior.
  Retired public commands and the old adopt-or-keep decision are not pending work.
- F3 Reconcile consumer instructions with that accepted decision; a new rule or ADR
  is not needed to describe the implementation already admitted.
- F4 Record the candidate's native setup/check/runtime/test and CI receipts,
  followed by the required evidence on the integrated revision.

### G. Plan retirement — preserve complete transfer

- G1 Keep the already authorized plan deletions and ADR reference updates.
- G2 Reconcile the surviving plans against their current owners and registered
  requirements. Do not infer completion from a later file's supersession claim.
- G3 Retire a surviving record only after its still-valid requirements and unique
  evidence have a canonical owner; retain no backup copy outside Git.

### H. Active plan reconciliation

- H1 Preserve the corrected Phase 1 artifact paths in
  `docs/plans/pydantic-governance-plan.md`: `rules/python.md`,
  `skills/technology/py-dev`, `skills/technology/pydantic-development` and
  `commands/inspection/pydantic-boundary-audit.md`.
- H2 Reconcile that plan's remaining instructions, removed references and historical
  lock-removal campaign with current owners. Preserve enforcement, migration and
  convergence acceptance until their canonical Beads are revalidated.
- H3 The AI Hub runtime handoff is historical under AI Hub's selected environment
  plan; it cannot close this governance scope or authorize deleting this file.

### I. Beads reconciliation

- I1 Through the selected tracker route, read the current records for `ag-pwmy`,
  `ag-sa5q`, `ag-1jrs`, `ag-t8r3`, `ag-24cl` and `ag-b3hm`, including
  their dependencies and closure evidence. The handoff's open count is not live state.
- I2 Reconcile each premise with integration, measured behavior and its owning plan.
  Preserve real demands and unique evidence; record the canonical survivor for a
  superseded item. A merged PR alone does not establish DONE.
- I3 For `ag-b3hm`, measure the current Mise/lock-format contract before resolving
  the record; for `ag-t8r3`, this repository's bounded alignment is `ag-2sc.3`.
- I4 Follow [Beads traceability](../../rules/workflow/beads-traceability.md) and its
  revalidation procedure. An unavailable selected store leaves closure unresolved;
  this document is not a replacement ledger.

### J. Content audit and sweep report

- J1 Audit the complete current population of rules, commands, agents, skills and
  evaluations. The previous 23/23/71/125 inventory is a historical baseline, not a
  fixed population or permission to omit newly declared resources.
- J2 Revalidate the prior `gc-change`/`ws-lifecycle` description overlap (0.71),
  the 74 agent pairs at or above 0.35 and the three reported subject splits
  (`flext`, `gascity`, `python`). Also cover duplicated obligations,
  stale paths and agent tool vocabulary. Keep the original adjudication acceptance:
  no unadjudicated overlaps at or above 0.5 description similarity or 0.25 body
  shingle overlap. Measurements and dispositions belong to the reviewed revision.
- J3 Supply the existing full-standards-conformance sweep report: complete population,
  per-unit before/after findings, owner and consumer changes, removed residue,
  command/directory/exit evidence, integration disposition and remaining obligations.
  A newly discovered red is recorded through the selected tracker when available.

### K. Land and prove

- K1 Adopt the current integration tip and concurrent work through the existing
  [branch and PR owner](../../rules/git/gitflow-branch-pr.md).
- K2 Publish the authorized scoped WIP and keep the branch and PR current. Preserve
  native hooks and qualify the complete candidate before integration.
- K3 Verify the declared required CI and review results on the exact candidate;
  inspect the executed checkout identity and selected population in the receipts.
- K4 Record the actual branch, PR, Bead, decisions and blockers through the configured
  inter-session channel and tracker; do not invent an endpoint or claim a broadcast.
- K5 Re-prove the integrated revision with the native gate/runtime owners. AI Hub
  publication and recipient consumption retain their own acceptance.

## Validation and guards

- One delivery-cycle owner; no stale command recipes or broken source references in
  active instructions. Source searches are discovery, not execution proof.
- Native check covers docs, bundle, code, Waza and artifact acceptance; record its
  actual population and result, then the native incremental test receipt.
- All six governance records and their dependencies are revalidated, with truthful
  disposition and runtime evidence where required.
- The content audit and sweep report cover the entire current population.
- Preserve concurrent WIP, the admitted taxonomy and already-authorized deletions.
  No suppressions, weakened contracts, lock edits, generated-file patches or backup
  copies are admitted by this plan.
- Semantic overlaps that would change a rule follow existing change admission;
  a numerical similarity score alone authorizes no deletion.

## Out of scope

- FLEXT workspace/Makefile regeneration and generated header repair remain at their
  FLEXT owners; do not patch a generated consumer to repair a producer defect.
- Regrouping `upstream-forks`.
- AI Hub publication fixes for `ag-pwmy`/`ag-sa5q`; this governance scope preserves
  their acceptance and records the owning implementation's evidence.
- Fleet-wide reorganization under `ag-t8r3` beyond `ag-2sc.3`.

## Revision history

- 2026-11-29.1 — Marlon Costa: reconciled integrated gate behavior, historical
  evidence, remaining acceptance and ownership; removed obsolete gate alternatives
  and the duplicated footer. No tracker closure or runtime publication claimed.
