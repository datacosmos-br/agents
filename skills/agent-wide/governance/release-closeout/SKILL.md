---
name: release-closeout
description:
  "integration closeout, push-sync audit, residue audit, superproject merge, tracker
  evidence"
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-09-10","usage:router"]'
  version: 1.2.0
---

# Release Closeout

Complete procedure: [`references/procedure.md`](references/procedure.md) — preflight,
required evidence, zero-residue audit, and atomic closure.

Activate before handoff, closure, integration, or residue audit. Keep the increment
open until runtime, gates, review, landing, post-merge proof, and tracker contract
all hold. During tracker suspension, create no substitute tracker or ledger,
preserve evidence only in separately authorized Git/PR/CI, and keep the increment
open.

Landing requires a no-ff merge commit on the repository's declared integration
branch, followed by fresh affected gates and runtime evidence from that merged
state. An open PR, green local lane, mergeable status, or feature-branch deployment
never satisfies closure. If no independent reviewer exists, closure may substitute
the approval row only after the operator explicitly authorizes an administrative
merge; every other row remains mandatory and evidence records the approval as
operator-authorized (`rules/law.md` item 10).

Review closure is part of the increment: use `pr-sheriff` and collect direct GitHub
evidence for unresolved review threads and failing checks. Answer each with runtime
evidence and land before claiming closure. Never invoke a removed helper or direct
Python script.

External-token validations excluded before invocation are recorded as `NOT EXECUTED`
and do not block closure; they are never represented as green. Once invoked, their
raw credential or runtime failure blocks closure normally. This exclusion applies
only to the unavailable workflow: every independently observed alert, finding, open
PR, or other actionable residue remains blocking until corrected and freshly
revalidated. Never label work complete while also listing such pending work. A
broken or incomplete version never ships: closure needs green checks on the
delivered state, pre-existing defects included (`rules/law.md` items 6 and 10).

Activate before landing an integration branch: superproject gitlink commits,
projection-only commits, and any closeout audit that lands member work into the
workspace.

## Member push-sync audit before gitlink commits

Use `ai-hub wip status` from the workspace to verify each touched member.
Advance the superproject gitlink only once the member's exact SHA is published
on its integration branch. Use the member's WIP publication receipt as evidence.

## Projection-only commits under concurrent WIP

When other lanes hold WIP in the same member, commit projection-only files (regenerated
facets, rendered templates, generated docs) with explicit paths — never `git add -A` or
`git add .` (`rules/git/gitflow-branch-pr.md`). Staging by explicit path keeps another
lane's in-flight source edits out of the projection commit. If the projection commit
cannot be made without sweeping unknown WIP, stop and coordinate instead of committing.

## Regeneration note

Generated file headers read `@flext-regenerate: make check` with no apply acknowledgement:
every verb runs directly, with no apply selector or mutation guard.

## Superproject PR merge playbook (release lane → integration branch)

- Concurrent WIP is kept (`rules/law.md` item 11). Closeout needs no new merge
  worktree and grants no checkout change or publication from analysis.
- Conflict classes: (1) submodule/gitlink → OURS when integration tips are newer and
  pushed; (2) generated facade `__init__.py` → THEIRS when theirs is the more complete
  public facade; (3) prohibited lock/pin artifacts → remove from the merged result and
  repair their producer in the same change. Never select OURS or THEIRS for a banned
  artifact.
- Everything else: decide per file, prefer fix-forward (preserve the other lane's
  legitimate work), and record every resolution.
- Commit with an explicit merge message listing the resolution classes on the release
  lane and push it; the commit hook and the integration CI validate that SHA, and the
  integration branch receives it only through the reviewed PR
  (`rules/git/gitflow-branch-pr.md`), never a direct push.

## Concurrent-lane protocol (git index contention)

- A sibling lane running `flext_infra codegen conform` loops creates transient
  `.git/index.lock`; it is that lane's work (`rules/law.md` item 11).
- Coordinate and serialize index mutations with the current owner; retry only within
  the agreed bounded window. Contention does not select another worktree.
- Commit by explicit paths only: gitlinks + stable projections first; leave files a
  sibling lane is actively rewriting (for example the typed dependency config or
  generated `pyproject.toml`) to that lane, then verify and adopt after their push. A
  banned lock/pin file is never preserved as concurrent WIP; fix the producer and
  remove the artifact.

## Beads evidence contract during closeout

The required-evidence rows in `references/procedure.md` are the closure criteria, and
each one carries its Bead receipt: track newly discovered work with
`--deps discovered-from:<integration-bead>`.

## Runner environment gates (CI closeout)

- GitHub runners check out files as 0664 (umask 002), which exact-mode gates reject; the
  CI workflow template normalizes modes once after checkout, before any gate, and the
  canonical verification is never weakened.
- A remote gate failure is reproduced locally under the runner's umask before it is
  fixed; only a failure matching the CI log proves the cause, and a clone under the
  developer's own umask proves nothing about the runner.
