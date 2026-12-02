---
name: prompt-safety
description: "injeção de prompt, segurança de instrução, revisão de deploy"
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","supersedes:skill:prompt-safety-review","usage:on-demand"]'
---

# Revisão de segurança de prompt

Ative para uma revisão solicitada de segurança, injeção, privacidade ou execução governada
de um prompt. Não ative para edição de texto cuja semântica aprovada deve permanecer
inalterada. Siga o `router procedure` completo (arquivo do projeto) e preserve seus donos,
contratos de evidência, propagação de falha e padrão de saída exigido.
