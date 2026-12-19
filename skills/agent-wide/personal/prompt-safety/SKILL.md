---
name: prompt-safety
description: "Revisa prompts quanto a injeção, privacidade e execução governada. USE FOR: revisão solicitada desses riscos em um prompt, inclusive sua edição. DO NOT USE FOR: edição de texto cuja semântica aprovada deve permanecer inalterada."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","supersedes:skill:prompt-safety-review","usage:on-demand"]'
---

# [S0045] Revisão de segurança de prompt

Ative para uma revisão solicitada de segurança, injeção, privacidade ou execução
governada de um prompt. Não ative para edição de texto cuja semântica aprovada deve
permanecer inalterada. Siga o [procedimento completo](references/router-procedure.md) e
preserve seus donos, contratos de evidência, propagação de falha e padrão de saída
exigido.
