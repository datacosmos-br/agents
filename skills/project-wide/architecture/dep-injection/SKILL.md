---
name: dep-injection
description: "Usa injeção de dependência com ports tipados e composition roots explícitos. USE FOR: criar ou ligar dependências entre componentes."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","supersedes:skill:dependency-injection","usage:router"]'
---

# [S0083] Dependency Injection

Applies to every change in an internal project; a third-party fork keeps its upstream
style (`rules/architecture/checkout-topology.md`). The outcome is `rules/law.md` law 4.

- A dependency arrives by constructor or parameter, typed as the smallest port its
  consumer calls; an existing project protocol is reused first.
- The implementation is chosen once, at the API, CLI, worker or daemon composition root.
- No dependency is found through a string key, ambient context, shared mutable
  container, import-time wiring, auto-registration or hidden fallback provider.
- The CLI/API surface is an outer adapter: its handler receives the service's ports
  from the composition root, and a surface user never imports the implementation
  (`rules/architecture/cli-api-boundary.md`).
- Pure values and stateless functions need no container or port.
