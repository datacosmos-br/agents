---
name: pydantic-development
description: "Modela com Pydantic v2: validação, serialização e contratos de facade FLEXT. USE FOR: projeto declarar pydantic ou pydantic-settings e a tarefa tocar modelos ou revisar os invariantes de um modelo."
metadata:
  aihub.tags: '["activation:detected","decision:ADR-0039","detect:dependency:python:pydantic","detect:dependency:python:pydantic-settings","detect:marker:pyproject.toml","effective:2026-09-08","extends:py-dev","route:project","subject:python","usage:router"]'
---

# [S0116] Pydantic Development

Apply when the active project declares `pydantic` or `pydantic-settings` as a
dependency. Composes `$py-dev` (and through it `$solid`); keep only the
Pydantic-specific delta here.

Read the [pydantic procedure](references/procedure.md). It owns the complete reference:

- Version authority: the project's declared dependency floor, never a global assumption;
  capabilities are chosen at that floor.
- Static/runtime typing diagnosis: the procedure's evidence matrix compares
  public facade identity, field synthesis, configuration inheritance and resolved
  analyzer environments before any false-positive classification.
- Facade-only access in FLEXT members (`m`/`t`/`p`/`u`/`r`/`e`); flext-core is the sole
  owner of Pydantic imports.
- Obligatory model MRO declaration through `m.*` presets; read-only vs mutable vs strict
  preset selection; identity models with id, UTC timestamps, and optimistic-lock
  version.
- Obligatory structural protocol declaration in `p` and railway outcomes in `r`
  (`p.Result[ModelT]`); the single authorized validation-error conversion point.
- Canonical conversions for dict, TypedDict, dataclass, and JSON payloads — parsed once,
  at the boundary.
- Validation and serialization practice at the current Pydantic floor (constraints,
  validator modes and ordering, validation context, polymorphic serialization,
  `exclude_if`).
- Maximal use of Pydantic so consumers do not repeat admission under the same contract
  and trust state: minimal
  models composed by inheritance and composition, reusable `t` aliases, closed domains
  as `c` StrEnums, protocol-typed fields through `InstanceOf`, discriminated unions,
  library payloads validated at their adapter, objects reused directly, and changed
  trust boundaries validated by their native owner without dump/reparse workarounds.
- `model_rebuild` is not a declaration repair. Follow the complete-import diagnosis
  before changing namespaces or runtime class layout; a supported local class keeps
  its runtime identity and closure. Model/service protocol projection follows the
  accepted branch-matched ADR-018 and must be qualified through its existing owner.
- Invariant review of a model: each invariant sits in the type (illegal states
  unrepresentable), at the single admission point, or is removed; none lives only in
  documentation or in caller code.
- The complete capability inventory, upstream performance guidance, internals, and the
  removal list that the native codemod rules and `make mod` migrations enforce — every claim
  attributed to versioned upstream research. A citation is not proof of the selected
  dependency floor, implemented rule coverage or installed runtime behavior.

Pydantic's own documentation is the external reference for behavior; this procedure is
the project law for how that behavior may be used. Runtime behavior and project-owned
configuration stay authoritative; generated files remain outputs.
