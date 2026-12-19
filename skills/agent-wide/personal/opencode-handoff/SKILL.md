---
name: opencode-handoff
description: "Exporta e reconstrói uma sessão OpenCode para o Codex inspecionar ou continuar. USE FOR: identificar uma sessão OpenCode e pedir handoff, replanejamento ou continuação."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-09-01","supersedes:skill:opencode-session-handoff","usage:on-demand"]'
---

# [S0040] Handoff de sessão OpenCode

Ative quando um operador identifica uma sessão OpenCode e pede ao Codex para
inspecioná-la, replanejá-la ou continuá-la. Leia o
[procedimento de transição](references/handoff-procedure.md). Preserve seu limite de
autorização, checagem cruzada de evidência, propagação de falha e pausa de aprovação.
