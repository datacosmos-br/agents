---
name: backend-patterns
description: "Orienta fronteiras de backend: ciclo de request, persistência, transações, mensageria e cache. USE FOR: mudar uma fronteira arquitetural de backend. DO NOT USE FOR: correção local de implementação sem decisão arquitetural."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","usage:on-demand"]'
---

# Backend Patterns

Activate for backend ownership, request lifecycles, persistence, transactions,
messaging, caching, or background processing. Read the [complete procedure](references/procedure.md)
before changing a boundary. A local implementation fix with no architectural decision
does not activate.

The owned cycle is request → service → persistence, with transactions, idempotency and
messaging only where the selected owner declares them. Dependencies point inward: the
domain imports no adapter. A duplicated query, schema or default is consolidated at its
owner, never copied between layers, and the refactor shrinks.
