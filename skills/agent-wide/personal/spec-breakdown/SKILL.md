---
name: spec-breakdown
description: "Decompõe uma especificação em tarefas distintas, ordenadas por dependência, cada uma ligada ao requisito de origem e mapeada a beads (uma bead por tarefa, epic pai, dependências), sem criar nada. USE FOR: transformar spec ou PRD em backlog executável."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-17","usage:on-demand"]'
---

# [S0048] Detalhamento de especificação

Quebre a especificação em tarefas rastreáveis. O método está em
[procedimento](references/procedure.md).

## Contrato

1. Cada tarefa é uma fatia vertical verificável sozinha, com resultado claro, aceite e
   requisito de origem; ordem por dependência e arestas de bloqueio explícitas. Exceção:
   refatoração ampla mecânica segue expandir, migrar em lotes e contrair, como no
   [procedimento](references/procedure.md).
2. Mapeie para beads: uma bead por tarefa, epic pai, dependências explícitas; aceite,
   responsável e prazo ausentes ficam `[TODO]`.
3. Registre versão da spec, dependências, riscos e pontos abertos; sinalize tarefas que
   exigem design ou decisão.
4. Ação proposta não é requisito aprovado; não acrescente escopo.
5. Decompor não cria nada: a criação passa por `ai-hub wip open`, só com ordem do
   operador.
6. Entrada sem PRD (notas brutas) segue para `prd-from-notes` antes de decompor.

Spec vazia ou ambígua bloqueia: nomeie o defeito e peça o documento.
