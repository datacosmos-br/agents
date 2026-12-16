---
name: fleet-lane-discipline
description: "Coordena lanes entre superprojeto e submódulos com landing fix-forward. USE FOR: trabalhar em submódulos de um superprojeto ou recuperar uma lane."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-09-10","usage:router"]'
  version: 1.0.0
---

# Fleet Lane Discipline

Use when coordinating lanes across a superproject and submodule trees.
Use the execution context selected by the current invocation, including an authorized
primary/shared checkout; this procedure adds no isolation prerequisite.

- Serialize each shared Git index, merge or publication through its current owner;
  bounded file owners collaborate in the same authorized checkout, and no cleanliness,
  stability or exclusive-writer precondition applies (`rules/law.md` item 11).
- Apply the abandonment test of `rules/coordination/inter-session-mail.md` to activity
  attributable to the lane. Resume the existing `task_id` with the ready decision,
  current evidence, next command and acceptance condition; never add a timer or tree
  owner, or infer abandonment from mtime alone.
- CI workspace validation follows gitlinks: gate every submodule projection before
  changing its root pointer. Land submodules first, then update pointers in a separate
  root commit.
- Keep lane logs in the canonical durable location. Never use `/tmp` for lane logs or
  recovery evidence.
- Use absolute fix-forward: preserve and adopt the current authorized worktree,
  integrate with `git merge --no-ff`, and revalidate the combined tree. Adopt another
  lane through the delivery doctrine (`rules/workflow/agent-delivery-doctrine.md`),
  after the ownership and WIP-preservation gates in `rules/coordination/lane-collision.md`;
  rebase, force-push, and branch rewriting (replaying a branch over its shared history)
  are prohibited.
- Open PRs early so CI can run in parallel while gates close. An early PR is a
  coordination surface, not merge authorization.

## Conformance sweep over superprojects

Apply when executing cleanup/conformance sweeps on hosted projects with submodule fleets
and parallel actors.

- The tracker store is per-project: when touching another project's tracker, unset the
  provider-database session override for the command family. Never inherit or guess a
  database; verify the resolved store first.
- Roll up superproject gitlinks in a dedicated root commit after the submodule merge is
  on its declared integration branch; re-fetch the remote and prove
  `git merge-base --is-ancestor <sha> origin/<base>` before any deletion the rollup
  justifies.
- Retire only an owned disposable isolated context with explicit removal authority,
  the Git owner's preservation/runtime-reference proofs and ancestry against a
  just-fetched base. Never remove adopted primary, integration, shared or foreign
  contexts. Account for the authorized lane only, not an empty global worktree list.
- Prove zero residue (`*.bak`, `*.tmp`, generated backups) through the generator itself
  — a green fixed point of the project's generation verb — `make check`, which absorbs
  gen/fix/fmt; see the delivery doctrine — never through a manual `find` after
  failed or
  partial runs, and never through literal-grep heuristics (a literal environment probe
  cannot prove a grouped-Make variable test).
- Join another actor's live lane through its owner; adopt a stopped owner's lane only
  after the ownership and WIP-preservation gates in `rules/coordination/lane-collision.md`.
  Land the existing work instead of re-solving it beside the lane.
- Ping the fleet before claiming a shared theme (message/mail surface) and re-absorb the
  integration tip at every material step; late discovery of a moving tip costs one full
  lane cycle per miss.
- Close a bead only with evidence scoped to the exact gate state at closure: a partially
  failing pipeline is never cited as green; name which part is green and file the
  failing remainder as its own bead.
- Integration merges follow `rules/git/gitflow-branch-pr.md`: only the operator, never
  an agent, may use an administrative merge to bypass a missing review; red, missing
  or pending CI still blocks.
  After every merge, rerun the affected gates on the merged SHA before the next wave and
  record which gates were rerun.
- Bulk edits over many files need a declared owner (Make verb or generator), per-file
  review intent, and downstream gates rerun; blanket textual replacement over prose
  without reading each diff is a residue generator.
- A new governance index entry (skill, rule, command) requires a capsule-budget ADR when
  the delivery contract reports the budget near-exhausted; wording updates to an
  existing body do not.

## Global automation stack for sweep execution

Use the declared automation surface instead of manual bulk edits; every step below is
evidence-producing and stays within the project Make dispatcher.

- `make mod` is the only sanctioned structural mutation: it composes the
  native codemod rule
  plan (universal → runtime-transitive → local layers, rules inherited through installed
  distributions, so consumers inherit the fleet rule library automatically). Run
  `make mod` from the repository root; its fixed point ("zero findings") is the
  acceptance evidence. Bulk formatting converges inside `make check`. A raw
  `native codemod scan` invocation is a research probe only — mutations go through the Make
  owner.
- Convergence to a fixed point happens in the commit hook's `make check`, never in a
  manual run; in CI `make check` only
  verifies the committed bytes (no convergence). Never rerun it to prove that. A run
  that emits unstable diffs is a defect at the generator,
  never a projection to hand-fix.
- Language-level native codemod rules (agent-law contract, hardcoded-value bands, boundary
  bans) are reusable across repos; verify rule ownership and layer scope before assuming
  a rule applies, and register a new rule at its owning distribution rather than copying
  it locally.
- Before congested refactors, refresh the touched project's code-review graph and read
  blast radius from it per `$crg`; refresh again after landing. A stale or partial graph
  is RED — rebuild, do not navigate stale truth.
- For exact definition/reference sites during consumer rewiring, use `$crg query` with a
  fresh index; grep stays reserved for literal evidence that CRG cannot answer.
- Pilot rollout for fleet-wide changes: converge one non-core member to full green
  (`make check`'s generation fixed point, then the narrow incremental
  tests per `rules/workflow/make-check-uma-vez.md`; the full suite only by explicit
  operator order), then propagate waves across
  remaining members with the same gates per wave. Fleet changes land on the declared
  integration branch only.
- Graph-backed claims about code state pass the `$crg` freshness gate first; a graph
  built at an older commit than the claimed base is evidence of nothing.
- Antes de criar bead ou lane, busque (`bd search`, `ai-hub wip status`); uma duplicata
  é fechada relacionada ao item canônico, nunca mantida em paralelo.
