---
name: code-review
description: "Revisa um diff concreto com evidência: correção, regressões e riscos. USE FOR: pedirem revisão de diff, patch, mudança staged ou intervalo de commits. DO NOT USE FOR: implementação de uma correção já revisada, quando o pedido é só implementar."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","supersedes:skill:code-review-expert","usage:on-demand"]'
---

# Code Review Expert

Activate for an evidence-backed review of a concrete diff, patch, staged change, or
commit range. Do not activate when the user requests only implementation of an already
reviewed correction.

Read the `review procedure` (skill file). Review is read-only unless the user separately
authorizes implementation. Missing review targets, owners, or required context stop
before a verdict; never invent findings, approve by default, or substitute another
range.

A revisão roda em contexto limpo: recebe só a especificação e o diff, nunca o plano ou o
raciocínio de quem fez a mudança. Cada achado traz `file:line`, severidade e o cenário
concreto de falha, ordenados do mais grave; um achado sem cenário reproduzível é descartado.
Achado de bot é verificado no código antes de agir. Cada nova rodada usa um revisor novo.
