---
name: dry
description: "Remove duplicação semântica dando um dono a cada fato, medindo a redução de código. USE FOR: código, regra ou dado repetido."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","usage:router"]'
  version: 2.0.0
---

# [S0084] DRY

Each fact, rule and behavior has one owner; every copy is deleted and its consumers call
the owner (`rules/law.md` laws 2 and 3) - the v3.3 form *one owner per fact*. Less code
is the goal, and it is measured with jscpd: report the lines and the clones it finds,
before and after, on the same scope and configuration. The campaign baseline and the
per-clone decision (extract a helper, adopt the canonical FLEXT pattern, or keep it as
LEGITIMATE with a written reason) belong to `$dry-refactoring`.

- Duplication is shared meaning or repeated work, not similar text: read both copies
  before merging them.
- A clone of a generated declaration surface, a module header or a license block is
  adjudicated once: extract to the owner, adopt the FLEXT pattern, or record
  LEGITIMATE with its reason (license and module headers only). A generated surface is
  decided at its generator, never by editing the projection. An unadjudicated measured
  clone is an open defect, never a silent pass.
- Merge into the existing owner, never into a new utility bag, registry, framework or
  generated copy.
- A repeated value equal to its owner's default is a copy; consumers keep only real
  overrides.
- The refactor shrinks: a merge that grows the code, adds a layer or leaves both paths
  alive is rejected and re-decided.
