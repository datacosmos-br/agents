---
name: lane-landing-cycle
description: "Executa o ciclo mecânico de uma unidade de trabalho: worktree, PR, CI, merge e aposentadoria da lane. USE FOR: levar uma lane do início ao landing."
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0038","detect:opt-in:lane-landing-cycle","effective:2026-12-17","route:agent","subject:beads","subject:git","subject:github","usage:router"]'
---

# Lane landing cycle

The verified mechanical cycle for one work unit on a governed repository lane,
from authorized placement to any authorized retirement, under `rules/law.md` item 10.
The plan-level loop that orders work units (epic, hotfix and bugfix variants, one PR
per phase, post-merge proof, bead closure) is owned by `$anti-phase-skip`; this skill
executes one unit's lane mechanics.

## 1. Lane and bead first

Placement follows `rules/git/gitflow-branch-pr.md`, the environment `rules/storage.md`,
and WIP is kept (`rules/law.md` item 11). The tracker, the coordination channel and the
Bead/branch/PR declaration follow `rules/workflow/beads-traceability.md` and
`rules/coordination/inter-session-mail.md`; loading this skill selects no mail command
or append-notes loop. During a plan this skill executes one unit: the bead is the
durable state (`$wip-beads`), the plan cursor stays within 4k tokens and each slice is
one subagent handoff (`$dispatch-agent`); phase ordering is `$anti-phase-skip`.

## 2. The gate, in order

First complete documented alignment, implementation and real public-runtime proof
(`rules/law.md` items 9 and 12). Only then commit or change regression tests;
validation is not permission for test-first work.

Discover public verbs, contexts, population and evidence requirements from the selected
repository's root Make catalog. `rules/workflow/canonical-commands.md` owns operation
boundaries, deadlines and test selection. Run each verb with the selected worktree
as the process working directory. Commit and push the complete slice through its
native hooks and let the exact-head integration CI gate the merge. Diagnose and
repair a red hook or CI result at its owner. For FLEXT lanes, use the
[Engineering SOP](https://github.com/flext-sh/flext/blob/0.12.0-dev/docs/standards/engineering-sop.md)
for closure evidence. Prove the required generation fixed point through
its owner.
Keep the physical environment selected by its owner. A red invocation requires causal
repair and revalidation in the same phase; recording it alone never clears acceptance.

## 3. Classify generated outputs by owner

Read the project generator declaration and inspect each changed output before
staging. A generated file belongs in the PR when its tracked source changed and
the canonical generator produced it. Elect generated paths and their versioning
from the repository's current declaration, not a remembered artifact list.
Regenerate through that project's declared CI context where required and verify the fixed
point. Preserve unrelated worktree changes and repair source drift at its owner.

## 4. Land, prove, retire

Resolve repository, remote identity, working branch, integration base and PR through
`rules/git/gitflow-branch-pr.md`; its existing pipeline owns publication and reviewed
landing. Do not copy a sibling repository/base, select a PR by number alone or build
another merge-command workflow here. Follow its divergence, current-head CI/review,
merged-revision and required runtime proof before tracker closure.

The independent reviewer subagent (`rules/workflow/revisao-independente.md`) records
its own verdict: once `wip save` has opened the PR, on approval of that head it runs
`ai-hub wip approve --bead <id>` in the lane.
`wip ship` and `wip land` require `gc.review.verdict=APPROVED` on the PR head SHA
(ai-hub ADR-0045). The author never records its own approval.

Assess retirement only through that owner's explicit disposable-lane authority,
fresh ancestry and complete preservation/runtime-reference proof. Integration ancestry
alone authorizes no removal. Preserve adopted primary, integration, shared and foreign
contexts. A clean or stable checkout is not a development prerequisite; unresolved preservation
evidence blocks the destructive retirement only, never authorizes forced removal.

## 5. Judgment calls this cycle encodes

- Before starting: research branches, PRs, and beads for prior art; adopt the
  survivor, never re-implement (`rules/coordination/inter-session-mail.md`).
- Environmental timeouts require the profile and measured-cause repair prescribed by
  `rules/workflow/canonical-commands.md`; host load never authorizes an unchanged rerun.
- Historical cycle reports are evidence for their recorded revision and scope, not
  a command catalog or current execution permission for another project.
- A gate's evidence covers the tree it hashed: nothing is edited or committed in a
  worktree while a gate runs there.
- Where the base requires an up-to-date head and a required reviewer is slow, a fully
  green PR that falls behind takes the moved base at once and lands the moment it is
  clean; one watcher on the PR's merge state does both, a stop on conflict included.

## 6. Budget and durable state

A goal of at most 4k characters states the end and its acceptance; each phase fits in
ten lines and runs in one subagent. The bead is the durable state for the phase, its
evidence (command, cwd, exit, decisive output), the cursor and the open items. The chat
is disposable; the bead is not. Where no tracker is available, the PR carries that state
(`rules/workflow/beads-traceability.md`).
