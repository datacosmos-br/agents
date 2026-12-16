---
name: ssot
description: "Garante uma única autoridade gravável por fato, com o resto como projeção derivada. USE FOR: duas fontes para o mesmo valor, schema ou contrato."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","usage:router"]'
  version: 1.0.0
---

# SSOT

Enforce exactly one writable authority for each necessary fact, policy, schema,
contract, configuration value, or generation contract - the v3.3 form *one owner per
fact*. Every other form is a typed consumer, deterministic projection, disposable
cache, or evidence - never a competing writer or fallback owner.

A canonical calculated default is one owned fact. Declare and validate it once at the
typed owner; consumers omit equal environment variables, settings, parameters,
arguments, fixtures, and projections. Only a current non-derivable external value or a
supported override is explicit.

Consume the current concept set from `yagni` and read the [authority procedure](references/procedure.md). Return one authority map for implementation, `solid`, and `dry`; `search-first`
owns the global route.

Missing ownership, precedence, generator, consumer, or runtime evidence blocks mutation.
File names, docs, tests, caches, and runtime observations do not become owners by
convenience.

Convergence shrinks: the competing owner, its defaults, aliases and projections are
deleted in the same cutover. Two live owners behind a compatibility path are a defect,
not a migration.
