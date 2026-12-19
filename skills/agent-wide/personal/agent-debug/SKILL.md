---
name: agent-debug
description: "Diagnostica execuções de agente que falham, entram em loop ou derivam da tarefa. USE FOR: agente repetir ferramentas, gastar tokens sem progresso ou perder a sessão."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","supersedes:skill:agent-introspection-debugging","usage:on-demand"]'
---

# [S0012] Depuração por introspecção de agente

Use esta skill quando uma execução de agente falha repetidamente, consome tokens sem
progresso, entra em loop nas mesmas ferramentas ou deriva da tarefa pretendida. Siga o
[procedimento completo](references/router-procedure.md) e preserve seus donos, contratos
de evidência, propagação de falha e padrão de saída exigido.
