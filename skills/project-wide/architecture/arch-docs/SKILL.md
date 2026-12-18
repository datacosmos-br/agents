---
name: arch-docs
description: "Documenta estrutura, ownership, fluxo de dados e decisões de arquitetura com evidência. USE FOR: escrever ADR, glossário de linguagem do domínio ou documentação de arquitetura do sistema. DO NOT USE FOR: planos, status de rollout e rastreio de tarefas."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","supersedes:skill:architecture-documentation","usage:on-demand"]'
---

# [S0080] Architecture Documentation

Read [the evidence procedure](references/procedure.md) before documenting system structure,
ownership, data flow, runtime topology, or an architectural decision.

Use maintained code, configuration, schemas, and runtime observations as the source of
truth. Invoke `doc-criteria` for project-owned document and ADR templates instead of
duplicating them here. Never fabricate a component, copy an owned contract into a second
authority, or present a proposal as current architecture.
