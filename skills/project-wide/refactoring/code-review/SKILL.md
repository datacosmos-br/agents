---
name: code-review
description: "Revisa um diff concreto com evidência: correção, regressões e riscos. USE FOR: pedirem revisão de diff, patch, mudança staged ou intervalo de commits. DO NOT USE FOR: implementação de uma correção já revisada, quando o pedido é só implementar."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","supersedes:skill:code-review-expert","usage:on-demand"]'
---

# Revisão de mudanças

Identifique o diff, patch, índice ou intervalo solicitado. Fixe a base e a revisão
quando disponíveis. Para um patch isolado, delimite o veredito às linhas fornecidas.

Siga o [procedimento de revisão](references/procedure.md) em modo de leitura.
Sem alvo, dono ou contexto necessário, solicite a informação que falta e suspenda
apenas o veredito afetado. Não substitua o intervalo nem presuma aprovação.
Separe a revisão de qualquer implementação ou publicação autorizada.

A cada rodada use um revisor novo, sem o plano nem o raciocínio do autor. Forneça
o pedido, o diff e as fontes de revisão aplicáveis, inclusive documentação, decisões,
regras e comentários do PR, mesmo resolvidos. Verifique no código os achados de bots.
Ordene por gravidade. Para cada achado, mostre `arquivo:linha`, severidade e cenário
reproduzível. Descarte hipóteses sem cenário concreto.
