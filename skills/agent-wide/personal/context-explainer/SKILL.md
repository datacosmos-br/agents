---
name: context-explainer
description: "Torna um texto compreensível a quem não tem contexto prévio, explicando siglas, jargão e pressupostos e apontando lacunas sem inventar detalhes. USE FOR: preparar material para alguém novo no time, projeto ou cliente."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-14","usage:on-demand"]'
---

# [S0023] Explicação com contexto

Reescreva o material para que uma pessoa recém-chegada acompanhe tudo sem perguntar,
esclarecendo em vez de recriar. O método está em [procedimento](references/procedure.md).

## Contrato

1. Preserve estrutura, intenção e conteúdo: esclareça, não reescreva do zero.
2. Explique siglas, jargão interno e nomes de código na primeira aparição.
3. Acrescente contexto breve para pessoas, times, ferramentas e decisões antigas que
   alguém novo não conheceria.
4. Torne explícitas etapas e suposições implícitas.
5. Não acrescente informação que não possa ser inferida do conteúdo: aponte a lacuna.
6. Mantenha o idioma original.

Material vazio ou sem contexto suficiente bloqueia: nomeie o defeito e peça o texto.
