---
name: clean-architecture
description: "Mantém dependências apontando para dentro, com ports e adapters. USE FOR: mudança atravessar camadas ou criar dependência entre domínio e infraestrutura."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","usage:router"]'
---

# [S0082] Clean Architecture

Applies to every change in an internal project; a third-party fork follows its upstream
(`rules/architecture/checkout-topology.md`). Ports and inward dependencies follow
`rules/law.md` laws 4 and 5.

- Domain and application code import no API, CLI, database, network, filesystem,
  framework or generated adapter code.
- A typed port belongs to its consumer; an outer adapter implements it and parses
  external input once, and the composition root at the executable edge wires both.
- No empty layer, generic repository or interface without a current consumer.
- A boundary change rewires every consumer, deletes the old construction path and is
  proven by the real entry point and the import direction.
- CLI and API are outer adapters; inner layers never import them, and one surface
  command is one complete use case, not an internal step
  (`rules/architecture/cli-api-boundary.md`).
