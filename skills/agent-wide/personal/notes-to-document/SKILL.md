---
name: notes-to-document
description: "Transforma anotações brutas em documento estruturado (documento, brief, memorando), expandindo abreviações sem inventar e marcando lacunas como [TODO: ...]. USE FOR: converter notas de reunião, rascunhos, handoffs ou bullets soltos em texto utilizável."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-17","usage:on-demand"]'
---

# [S0039] Anotações em documento

Converta notas soltas em documento sem acrescentar fatos. O método está em
[procedimento](references/procedure.md).

## Contrato

1. Identifique o tipo de saída (documento, brief, memorando) e o público; sem isso, uma
   pergunta.
2. Estruture com títulos e ordem lógica; preserve fatos, nomes, números, datas, links e
   código das notas.
3. Expanda abreviações em frases completas só quando o sentido está sustentado nas
   notas.
4. Lacuna vira `[TODO: ...]`; nunca preencha com suposição.
5. Separe fato, proposta e decisão; não promova proposta a decisão.
6. Feche com lista curta de perguntas em aberto. Entregue o documento onde o operador
   pediu, sem cópia paralela do original.

Notas vazias ou ilegíveis bloqueiam: nomeie o defeito e peça o material.
