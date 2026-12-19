---
name: rest-api-design
description: "Desenha APIs REST: recursos, métodos, status, paginação, versionamento e erros. USE FOR: criar ou mudar um contrato de API REST."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","usage:on-demand"]'
---

# [S0097] REST API Design

Activate for REST resource naming, HTTP methods, status codes, pagination, versioning,
idempotency, and error contracts. Read the
[complete procedure](references/procedure.md). GraphQL, RPC, event schemas, and internal
function APIs require their own contract and do not activate this bundle merely because
they cross a boundary.
