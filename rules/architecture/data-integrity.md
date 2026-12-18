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

Authority: ADR-0046 (operator order, 2026-12-15; tracker `ag-usdv`, which holds
the verbatim wording). Governed repositories apply it to every reconciled record.

## Rule

- Records are **united without duplicating**: one fact keeps one owner; a duplicate
  observation is consolidated with its provenance, never dropped.
- A divergence between sources is evidence to investigate: neither forced to agree
  nor discarded. The resolution names the canonical source **per field**, with the
  evidence that decided it.
- An ambiguity is never resolved by discarding data: the strict refusal stands
  until an authorized rule resolves it.
- No operation destroys an observed fact: no deletion, overwrite or normalization
  merely to make records agree.
- Uniting records is the default disposition; a refusal must state which authorized
  rule it protects and what evidence would resolve it.
