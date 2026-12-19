---
description: Registros são unidos sem duplicar e nenhuma operação destrói um fato observado; divergência se resolve por campo com evidência, sem forçar e sem descartar
capsule_summary: |
  Um fato tem um dono; observação duplicada é consolidada com proveniência, nunca
  descartada. Divergência entre fontes é investigada e resolvida por campo,
  nomeando a fonte canônica com evidência. Ambiguidade nunca se resolve
  descartando dado: a recusa estrita permanece até regra autorizada.
metadata:
  aihub.tags: '["decision:ADR-0046","effective:2026-12-15","route:both"]'
---

# [R0004] Reality and facts are never destroyed

Autoridade: ADR-0046 (ordem do operador em `ag-usdv`). Todo repositório governado
aplica esta regra a registros reconciliados.

## Regra

- Registros são **unidos sem duplicar**: um fato mantém um dono; observação
  duplicada é consolidada com proveniência, nunca descartada.
- Divergência entre fontes é evidência a investigar: nem forçada a concordar,
  nem descartada. A resolução nomeia a fonte canônica **por campo**, com a
  evidência que decidiu.
- Ambiguidade nunca se resolve descartando dado: a recusa estrita permanece até
  que uma regra autorizada a resolva.
- Nenhuma operação destrói um fato observado: sem remoção, sobrescrita ou
  normalização apenas para fazer registros concordarem.
- Unir registros é a disposição padrão; uma recusa deve indicar qual regra
  autorizada protege e qual evidência a resolveria.
