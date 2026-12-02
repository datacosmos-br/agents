---
name: opencode-handoff
description: "exportação de sessão, reconstrução de cursor, handoff para codex"
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-09-01","supersedes:skill:opencode-session-handoff","usage:on-demand"]'
---

# Handoff de sessão OpenCode

Ative quando um operador identifica uma sessão OpenCode e pede ao Codex para inspecioná-la,
replanejá-la ou continuá-la. Leia o `handoff procedure` completo (arquivo da skill).
Preserve seu limite de autorização, checagem cruzada de evidência, propagação de falha e
pausa de aprovação.
