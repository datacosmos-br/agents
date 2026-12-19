---
name: session-preflight
description:
  Open a session from the recorded surfaces, verify runtime and tracker identity, and present the cursor before any effect.
argument-hint: "<optional repository paths>"
metadata:
  aihub.tags: '["decision:ADR-0028","effective:2026-09-27","route:agent","supersedes:command:session-recover","supersedes:command:session-startup"]'
---

# [C0008] Session preflight

Resolve each requested repository from `$ARGUMENTS`; otherwise use the active project.
Follow `rules/coordination/inter-session-mail.md`, which owns adoption and lane
declaration, and the operator's current scope. Run the steps in order before the first
edit. This preflight inspects and reports; claims, adoption, lane creation and
announcements are later, explicit effects. Each step records what it found, or that
its surface is absent.

1. Read `rules/law.md`, `rules/workflow/context-record.md`, the rules the work touches,
   and the newest handoff in the repository's handoff surface with the cursor plan it
   names. A handoff directory is
   opened by `plan-handoff <directory>`, whose accepted cursor and claim this preflight
   reuses. Resolve the project SOP from its governing checkout. Recover the
   operator's execution preference and the project checkpoint through the
   activated memory integration, then reconcile the next acceptance criterion
   with the active Bead and the integration tip. This preflight only reads that
   context; the closeout writes the updated checkpoint and next Bead back
   through the same integration (`release-closeout`).
2. Read the selected tracker route from its owner
   (`rules/workflow/beads-traceability.md`) and prove the intended identity through its
   declared context command before mutation. Installation, a directory or a local
   `.beads/` neither selects nor revokes a tracker. Apply the owner's selected,
   unavailable or explicitly suspended contract; create no substitute store or
   discovery probe, and keep unavailable orchestration and separately available
   tracking distinct.
3. Establish source, physical environment, lock and consumed dependency identities
   through the project's native provenance operation. A mismatch invalidates dependent
   receipts. Setup reconciles declared locks; dependency advancement uses its separate
   owner. Reuse a currently valid environment rather than reinstalling it per gate.
4. Resolve the coordinator and selected communication channel through their canonical
   rules. Read its inbox newest-first for directives, claims by other sessions,
   conflicts and critiques that concern the mandate. Report any missing declaration
   before the first coordinated effect; do not resume suspended orchestration.
5. Inspect the integration tip, open PRs, local and remote branches, worktrees, recent
   documents, ready beads and recorded ownership for the scope. Preserve relevant WIP
   (`rules/law.md` item 11) and adopt a survivor under the abandonment test of the
   coordination rule before creating a competing lane or bead; placement follows
   `rules/git/gitflow-branch-pr.md`. Do not infer abandonment from one old signal.
6. Read the session shell's own cgroup leaf (`.service` vs `.scope`), which classifies
   the process; record inherited unit markers as non-authoritative, and whether the
   worktree's generated artifacts exist for an honest battery.
7. Identify unpublished owned commits and incomplete prior units. Reconcile them through
   their existing lane and tracker before accumulating another independent unit.
8. Identify the active approved plan and every instruction, document, skill, rule and
   command the planned change would contradict (`rules/law.md` item 12); report each
   before implementation.
9. For an authorized transaction, identify the owner that makes its effect complete or
   absent (`rules/law.md` item 8) and report a missing one instead of inventing a
   substitute. The agreed specification stands (`rules/law.md`); a faster validation
   route keeps its declared population and acceptance evidence.

Run only discovered public commands under `rules/workflow/canonical-commands.md`.
Keep the evidence for each inspection in the session record. Before the first
effect, publish exactly these five lines with measured values. Use
`unverified` where evidence is unavailable.

```text
Done | last proven acceptance, revision and receipt
Missing | first open acceptance and its Bead
Exact Next Step | native action, working directory and expected result
Red Gates | failing gate, first cause and responsible owner
Risk | concurrent work, revision mismatch or pending decision
```

Keep the goal and its ordered steps in the host's visible task list, current as steps
change (`operator-order-2026-11-21-done-no-excuses`). Record the branch and PR in the
coordination channel. Where the selected tracker is available, claim the active Bead
through it unless the handoff already did; when unavailable or suspended, keep only
separately authorized Git, PR and CI evidence and leave closure open. Continue from the
first open acceptance in the approved plan. Keep publication and runtime proof on the
same integrated revision as required by `rules/workflow/agent-delivery-doctrine.md`.
