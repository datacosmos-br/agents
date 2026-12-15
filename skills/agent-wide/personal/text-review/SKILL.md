---
name: text-review
description: "Corrige ortografia, gramática, pontuação e frases truncadas e enxuga redundâncias sem mudar sentido, tom ou formalidade. USE FOR: revisar um texto antes de enviar ou publicar. DO NOT USE FOR: traduzir, formatar (use text-formatting) ou reescrever o conteúdo (use content-simplification)."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-14","usage:on-demand"]'
---

# Revisão de texto

Corrija e enxugue o texto fornecido sem mudar o que ele diz. O método está em
[procedimento](references/procedure.md).

## Contrato

1. Corrija erros de digitação, gramática, pontuação e frases truncadas.
2. Enxugue frases prolixas e elimine redundâncias.
3. Preserve tom, intenção, formalidade e vocabulário do autor.
4. Não acrescente afirmações nem altere o conteúdo.
5. Ignore detalhes tipográficos (aspas curvas, espaçamento).
6. Se nada precisar de correção, diga isso em uma linha; não reescreva à toa.

Material vazio bloqueia: nomeie o defeito e peça o texto.
