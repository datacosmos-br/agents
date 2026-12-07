---
description: Cenários de uso da lei de erros no serviço e CLI
capsule_summary: |
  Cenários da lei 8 de rules/law.md: timeout do provedor, dependência ausente,
  formato não suportado, modelo indisponível, tier indisponível e entrada inválida.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-07","route:both"]'
---

# Cenários de erros conhecidos ou esperados

A [lei 8](../law.md) rege tratamento, propagação, diagnóstico, registro, severidade
e interrupção. O registro usa `u.trace`, `u.debug`, `u.info`, `u.warning`, `u.error`
e `u.fatal`; `u.Cli.logging` não é o dono. Os cenários abaixo ilustram o contexto de
uso; não predefinem gravidade:

- Timeout do provedor.
- Dependência ausente.
- Formato não suportado.
- Modelo indisponível.
- Tier indisponível.
- Entrada inválida.
