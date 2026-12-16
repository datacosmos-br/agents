---
name: dry-refactoring
description: "Guia a eliminação de duplicação copy-paste detectada pelo jscpd. USE FOR: jscpd reportar clones."
allowed-tools: "Bash(make duplication)"
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0008","detect:opt-in:dry-refactoring","effective:2026-09-03","route:agent","route:project","subject:dry","usage:on-demand"]'
  version: 1.3.0
---

# dry-refactoring

Guided workflow to eliminate copy-paste duplication detected by jscpd.

## Detect clones

```bash
make duplication
```

Eight lines is the comparison floor. A project may change flags only through its
canonical gate and selected executable. Every reported clone ends in a recorded decision
(helper, FLEXT pattern or LEGITIMATE); there is no baseline or threshold suppression.
Record the before count for the same scope and configuration; the campaign baseline
location and the decision detail are in the [procedure](references/procedure.md).

## Workflow

1. Resolve the writable worktree, integration base, and gate owner.
2. Parse each clone line into its two locations (file + line range).
3. Read both fragments; decide each clone once as **helper** (extract at the existing
   canonical owner), **FLEXT pattern** (adopt the canonical pattern and regenerate the
   projection), or **LEGITIMATE** (intentional similarity, with the reason written).
   Textual similarity alone authorizes no edit; an undecided clone is red.
4. Remediate only confirmed semantic duplication ([procedure](references/procedure.md)).
5. Require a recorded decision for every clone, then prove the merged integration
   commit, command, working directory, exit code, before/after counts, and runtime.

Cross-format clones usually mean a port kept both implementations; consolidate at one
owner. Test clones often need a helper; unrelated-module clones often need a shared
utility.

The refactor shrinks: an extracted owner that adds more lines than it deletes is
re-decided, not accepted.

Never infer flags from another version: correct and execute the selector-free root Make
owner when its contract is under change.
