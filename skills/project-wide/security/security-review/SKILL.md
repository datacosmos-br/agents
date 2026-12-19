---
name: security-review
description: "Revisa credenciais, autenticação, entrada não confiável, dependências e superfícies de ataque. USE FOR: a mudança tocar segurança, busca de URL influenciada, execução de agente com entrada não confiável ou houver saída de scanner. DO NOT USE FOR: pentest, exploração ou acesso não autorizado."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","usage:on-demand"]'
---

# [S0104] Security Review

Activate for credentials, authentication, authorization, untrusted input, dependencies,
containers, persistence, network boundaries, or scanner output. Follow the complete
[procedure](references/router-procedure.md) and preserve its owners, evidence contracts,
failure propagation, and required output standard. For server-side fetches of influenced
URLs, check-then-use races and code that turns model or tool output into actions, add
the patterns in [outbound and agent execution](references/outbound-and-agents.md).
