---
description: Cenários de uso da lei de erros no serviço e CLI
capsule_summary: |
  Aplique a lei 8 de rules/law.md aos cenários de timeout do provedor,
  dependência ausente, formato não suportado, modelo indisponível,
  tier indisponível e entrada inválida. O resumo relaciona os cenários tratados.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-07","route:both"]'
---

# Cenários de erros conhecidos ou esperados

A [lei 8](../law.md) define tratamento, propagação, registro, preservação da falha
e interrupção de processos.

Os cenários de uso incluem:

- Timeout do provedor.
- Dependência ausente.
- Formato não suportado.
- Modelo indisponível.
- Tier indisponível.
- Entrada inválida.

O resumo de cada cenário tratado informa motivo e estado, incluindo o que permaneceu
saudável e prosseguiu conforme a regra aplicada.
