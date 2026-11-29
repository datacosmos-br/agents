---
name: release-closeout
description:
  "integration closeout, push-sync audit, superproject merge, lane commits, tracker
  evidence"
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-09-10","usage:router"]'
  version: 1.1.0
---

# Release Closeout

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
`git add .`. Staging by explicit path keeps another lane's in-flight source edits out of
the projection commit. If the projection commit cannot be made without sweeping unknown
WIP, stop and coordinate instead of committing.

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
  `.git/index.lock`; never delete a live lock, never kill the other lane's processes.
- Coordinate and serialize index mutations with the current owner; retry only within
  the agreed bounded window. Contention does not select another worktree.
- Commit by explicit paths only: gitlinks + stable projections first; leave files a
  sibling lane is actively rewriting (for example the typed dependency config or
  generated `pyproject.toml`) to that lane, then verify and adopt after their push. A
  banned lock/pin file is never preserved as concurrent WIP; fix the producer and remove
  the artifact.

## Beads evidence contract during closeout

- For each acceptance criterion, record the native command, working directory,
  exit code, decisive output and receipt on its Bead. Link the exact reviewed
  and merged SHA.
- After the merge, identify the revision consumed by the published runtime
  and repeat the acceptance through its public entry point. Record the
  deployment and runtime receipts on that same Bead.
- Track newly discovered work with `--deps discovered-from:<integration-bead>`.
  Apply the closure criteria in `rules/workflow/agent-delivery-doctrine.md`.


## Runner environment gates (CI closeout)

- GitHub runners check out files as 0664 (umask 002), which exact-mode gates reject; the
  CI workflow template normalizes modes once after checkout, before any gate, and the
  canonical verification is never weakened.
- A remote gate failure is reproduced locally under the runner's umask before it is
  fixed; only a failure matching the CI log proves the cause, and a clone under the
  developer's own umask proves nothing about the runner.
