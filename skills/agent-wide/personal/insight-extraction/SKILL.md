---
name: insight-extraction
description: "Extrai padrões, implicações e conclusões não óbvias estritamente sustentadas pelo material, cada uma com sua evidência e seus limites. USE FOR: analisar notas, relatórios, PRs, handoffs, retros ou conversas em busca do que o material realmente indica."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-17","usage:on-demand"]'
---

# [S0034] Extração de insights

Extraia o que o material indica sem ir além dele. O método está em
[procedimento](references/procedure.md).

## Contrato

1. Delimite o escopo exato: seleção, seção ou documento; nunca misture escopos.
2. Entregue só padrões, implicações e conclusões não óbvias que o conteúdo sustenta.
3. Cada insight traz o trecho de evidência; separe observação de interpretação.
4. Declare limites: associação não é causa e sinal fraco não vira tendência.
5. Não use conhecimento externo nem repita o que já está dito; o original fica
   inalterado.
6. Se nada for sustentado, diga isso em uma linha.

Material vazio ou escopo ambíguo bloqueia: nomeie o defeito e peça o recorte.
