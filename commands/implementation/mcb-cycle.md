---
name: mcb-cycle
description:
  "Run one full marlonsc/mcb work cycle for a bead — lane, battery, PR, no-ff merge,
  bead closure, lane retirement."
argument-hint: "<bead-id> [branch-slug] [--match nextest-filter]"
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-09-27","route:project"]'
---

# [C0015] mcb cycle

Treat `$ARGUMENTS` as the bead id, an optional branch slug, and an optional nextest
match filter. Load the repository's `docs/developer/AGENT-OPERATIONS.md` runbook and
follow it exactly; the command only sequences the cycle.
This command is selected only for the current operator-authorized mcb context;
its invocation does not grant isolation, Git publication or retirement authority.

1. **Startup**: pull the integration branch with drift restored; search open PRs and
   remote branches for pre-existing work on the bead; when the tracker is selected and
   available, claim the bead with a lane-note comment; mail the coordinator the bead,
   branch, and (later) PR, or, without a selected and available tracker, the subject,
   branch, and (later) PR.
2. **Placement**: `rules/git/gitflow-branch-pr.md`; runtime root: `rules/storage.md`.
3. **Gates**: commit; the commit hook and CI run the battery in the delivery sequence
   of `rules/workflow/canonical-commands.md`. Read a red gate's log, never a bare rc.
4. **Landing**: push, `gh pr create --base develop --body-file <file>` with the proof
   table, merge with a merge commit, post-merge proof on the integration branch.
5. **Closure**: when the tracker is selected and available, close the bead with the full
   evidence trail; otherwise leave closure open and record the receipts in the PR. Mail
   the landing.
   Retire only an owned disposable isolated context with explicit authority and
   the Git owner's preservation proofs, never an adopted primary, integration,
   shared or foreign context.
