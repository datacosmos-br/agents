---
name: flext-development
description: "Aplica a lei FLEXT: facades, ownership gerado e desenvolvimento de frota. USE FOR: trabalhar em qualquer projeto FLEXT first-party. DO NOT USE FOR: forks de terceiros (seguem o upstream)."
metadata:
  aihub.tags: '["activation:detected", "decision:ADR-0038", "detect:dependency:python:flext-core", "detect:selected-tag:flext", "effective:2026-11-03", "extends:dry", "extends:py-dev", "extends:ssot", "route:project", "subject:flext", "subject:python", "usage:router"]'
---

# FLEXT development routing

Activate from the selected first-party FLEXT profile and current manifest evidence; a
third-party fork keeps its upstream governance even when it depends on flext-core.

Compose $py-dev, then read the FLEXT root that owns this checkout (an attached member uses
its containing workspace; a standalone consumer uses the FLEXT branch or release it is
built from), that root's branch-matched local flext-law and the nearest member delta.
They alone own FLEXT architecture, runtime floor, family shape, MRO, ports and imports.
This skill holds no second copy, and a same-named global skill, another checkout or a
protected default branch never stands in for them.

Test assertions route to that root's local `flext-test-assertions` skill (tm matchers and
the `rewire-test-assert-*` catalog), which owns the procedure.

CLI/API boundaries route to `$flext-cli` and `$flext-service` under
`rules/architecture/cli-api-boundary.md`.

Any architectural change or claim, and any statement of what a rule, a check result or a
check configuration is, first passes `rules/architecture/change-admission.md`. That root's
`AGENTS.md` section "Architectural Change Admission" is its FLEXT form.

Change the declared source owner and verify the real public contract before acceptance.
When the change settles who owns a fact or removes a duplicated one, compose the broad
owners first and keep only the FLEXT delta here: `$ssot` owns one writable authority per
fact and `$dry` owns duplicate elimination. FLEXT architecture itself stays with the
branch-matched flext-law above; these routes add no second authority.
Lane closure: `wip close` never delivers work. A lane carrying work the integration tip
lacks delivers it through `wip save`, `ship`, `approve` and `land` first; a "close …
without changes" commit whose own diff since the merge base is not empty violates FLEXT
SOP DONE and is reverted at its cause (`rules/workflow/agent-delivery-doctrine.md`,
cycle step 9).
Missing or conflicting authority stops only the dependent effect. A broken implementation
is a pending repair, never a reason for another rule.
