---
name: code-review
description: "Revisa um diff concreto com evidência: correção, regressões e riscos. USE FOR: pedirem revisão de diff, patch, mudança staged ou intervalo de commits. DO NOT USE FOR: implementação de uma correção já revisada, quando o pedido é só implementar."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","supersedes:skill:code-review-expert","usage:on-demand"]'
---

# [S0098] Revisão de mudanças

Identifique o diff, patch, índice ou intervalo solicitado. Fixe a base e a revisão
quando disponíveis. Para um patch isolado, delimite o veredito às linhas fornecidas.

Siga o [procedimento de revisão](references/procedure.md) em modo de leitura.
Sem alvo, dono ou contexto necessário, solicite a informação que falta e suspenda
apenas o veredito afetado. Não substitua o intervalo nem presuma aprovação.
Separe a revisão de qualquer implementação ou publicação autorizada.

A cada rodada use um novo revisor independente, em contexto novo. Forneça o pedido, o
diff, a documentação, as decisões e as regras aplicáveis. Em PRs, inclua o histórico
completo de revisão, com respostas do autor e comentários já resolvidos. Não envie
orientação prévia sobre o plano ou raciocínio do autor. Valide no código todo achado, de
bot ou de revisor, antes de agir sobre ele.
Ordene por gravidade. Para cada achado, mostre `arquivo:linha`, severidade e cenário
reproduzível. Descarte hipóteses sem cenário concreto.

Confira também o eixo de conformidade com o bead, a spec e os ADRs, em lista separada da
dos defeitos (ver o procedimento).
