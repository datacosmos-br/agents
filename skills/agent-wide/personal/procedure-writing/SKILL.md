---
name: procedure-writing
description: "Transforma rotina ou descrição de processo em SOP ou POP com objetivo, pré-requisitos, etapas numeradas e exceções, sem inventar etapas. USE FOR: documentar rotina recorrente como procedimento repetível."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-17","usage:on-demand"]'
---

# [S0044] Redação de procedimento

Escreva o SOP ou POP a partir da rotina descrita. O método está em
[procedimento](references/procedure.md).

## Contrato

1. Estrutura: Objetivo, Pré-requisitos, Etapas numeradas (responsável e ferramenta quando
   informados) e Exceções.
2. Preserve objetivo e fluxo; não acrescente etapas nem complique a rotina.
3. Sinalize ambiguidades e variações não resolvidas; responsável, pré-requisito ou exceção
   ausente fica `[TODO]`, nunca inventado.
4. A minuta não prova aprovação nem substitui o procedimento oficial; havendo oficial,
   indique origem e revisão consultada.

Descrição vazia bloqueia: nomeie o defeito e peça a rotina.
