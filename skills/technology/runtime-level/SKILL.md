---
name: runtime-level
description: "Alinha todo o tooling ao piso de runtime e usa recursos modernos da linguagem. USE FOR: projeto interno mudar versão mínima ou typing preciso."
license: MIT
metadata:
  aihub.tags: '["activation:detected","decision:ADR-0008","detect:selected-tag:internal","effective:2026-09-04","route:project","subject:language","supersedes:skill:runtime-language-level","usage:router"]'
---

# [S0117] Runtime language level

Activate only for an internal project. Resolve the minimum runtime from the canonical
manifest, then compare every compiler, formatter, linter, type checker, editor, build,
and CI target with it. Use precise contracts and native language features available at
that floor; remove compatibility syntax and branches for older undeclared runtimes.

Do not hardcode a universal version. Route to the detected language skill for
language-specific syntax and gates. FLEXT resolves to Python 3.13 and Pydantic 2.
Conflicting or missing runtime ownership stops before code changes.

Never activate for `third_party_fork`; its upstream owns language level and typing
style.
