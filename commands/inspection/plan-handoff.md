---
name: plan-handoff
description:
  Start a file-owned execution handoff from plan files and measured current state, never
  a transcript.
argument-hint: "<plan directory containing 00-index.md>"
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-09-03","route:agent"]'
---

# [C0020] Plan handoff

Treat `$ARGUMENTS` as one local plan directory. Require `00-index.md`; reject an
ambiguous, missing, symlinked, or transcript-only handoff before any effect.

1. Read `00-index.md` first, then the handoff file, context/evidence, bead
   reorganization, and the phase named as current. Never resume a source session or
   import its cursor as authority. Resolve its owner/source revision, checkout and
   integration refs, last gate evidence, freshness conditions and exact next action.
   Reuse verified owner links; repeat discovery only for changed or unproven inputs. Do
   not copy a second inventory or status ledger into the handoff. The resumption cursor
   links live checkout state, source and integration SHAs, PR, current Bead, first
   failing command/cwd/exit, owning boundary and next authorized effect. Distinguish
   source integration from installed runtime proof; preserve answered operator decisions
   instead of asking them again.
2. Run the plan's preflight commands exactly, read-only where it declares read-only.
   Record command, working directory, exit code, and decisive output. On divergence,
   investigate provenance, correct the plan at its owner, and preserve all dirty work.
3. When the tracker is selected and available, reconcile the next bead with the
   canonical tracker before claiming. If the tracker is absent, selected but
   unavailable, or suspended, do not create a substitute; proceed only through
   separately authorized Git/PR/CI evidence and leave closure open.
4. When the tracker is selected and available, claim one concrete next bead. In every
   handoff, state the objective, owned paths, allowed worktree, gates, stop condition,
   and current integration lane before mutation; without a tracker, record them in the
   session branch and its PR description.

Return the accepted/rejected handoff decision, the first claimed bead, measured
preflight deltas, and the exact next command. A failed gate, dirty unexplained work,
missing authority, or conflicting plan keeps the handoff unaccepted.
