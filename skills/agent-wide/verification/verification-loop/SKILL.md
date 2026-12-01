---
name: verification-loop
description: "completion evidence, runtime verification, native gates"
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","usage:router"]'
  version: 2.0.0
---

# Verification Loop

Before claiming that a change works, is done or is ready, prove it on the smallest real
runtime (`rules/law.md` law 9). Native hooks and integration CI run the declared
gates (`rules/workflow/canonical-commands.md`).

- Each claim carries law 1 evidence from this turn; a run that executed nothing is not a
  pass.
- The first failure is the result: fix its cause and rerun from the runtime proof; law 6
  owns the one red-base exception.
- A later edit voids earlier evidence for the scope it touches.
- Each boundary (resume, before code, commit, merge) starts from live state: the
  integration tip merged into the lane and the owner's source read; a snapshot,
  brief or memory is a lead, never evidence.
- A hook's refusal is a failing gate, never bypassed (law 8); done is defined by
  `rules/workflow/agent-delivery-doctrine.md`.
- DONE is mandatory: no blocker — another actor's red gate or unsynced lock, a long
  operation, a reproduced environment fault — excuses stopping short; remove the cause
  and finish, stopping only for what only the operator can grant (law 10).
