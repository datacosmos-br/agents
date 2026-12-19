---
name: py-dev
description: "Desenvolve pacotes Python com a versão, dono de dependências e comandos do projeto. USE FOR: mudar código Python."
metadata:
  aihub.tags: '["activation:detected","decision:ADR-0008","detect:marker:pyproject.toml","detect:marker:requirements-dev.txt","detect:marker:requirements.txt","effective:2026-08-29","extends:solid","route:project","subject:python","supersedes:skill:python-development","usage:router"]'
---

# [S0114] Python Development

Apply the active project's Python version, dependency owner, public contracts, and
canonical commands.

For responsibility, abstraction, or dependency-direction changes, apply `$solid` first
and keep only the Python-specific delta here.

Read the [single owner procedure](references/procedure.md) for implementation,
debugging, testing, packaging, and native-gate evidence.

When the project declares `pydantic` or `pydantic-settings`, compose
`$pydantic-development`: it owns the model MRO presets, `p`/`r` contracts, conversions,
validation and serialization law, and the removal catalog.

Read [pytest conventions](references/testing.md) when writing or reviewing pytest tests;
their order of proof and test-layer selection stay with `$tdd-workflow`.

Use the distinct `py-parallel` skill for async, thread, process, vectorization, or
throughput changes. Do not impose a tool, framework, or style threshold that the project
has not selected. Runtime behavior and project-owned configuration are authoritative;
generated files remain outputs.
