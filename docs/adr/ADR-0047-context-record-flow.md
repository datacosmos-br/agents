# ADR-0047 — Toda sessão lê, grava e atualiza o contexto do projeto

<!-- TOC START -->

- [Contexto](#contexto)
- [Decisão](#decisao)
- [Consequências](#consequencias)

<!-- TOC END -->

**Status:** Accepted, 2026-12-16.
**Escopo:** toda sessão de agente, manual ou Gas City, e as superfícies de contexto
do catálogo (OpenViking, beads, docs, ADR, skills, AGENTS.md, regras).
**Beads:** `ag-l1u8`.

## Contexto

Em 2026-12-16 o operador pediu (verbatim):

> preciso tb que voce já efetive para que todas as sessoes de agentes sempre use esses
> fluxos de ler o contexto, gravar, atualizar, tanto para os fluxos manuais e a parte do
> gascity

A leitura de contexto já era exigida em pedaços: `session-preflight` abre a sessão,
`beads-traceability` recupera memória no início, `focus-recovery` salva cursor em disco.
Faltava uma regra única que fechasse o ciclo e dissesse onde cada gravação vive.

## Decisão

1. Ler, gravar e atualizar são um fluxo único de toda sessão: na abertura lê-se o
   contexto do projeto no dono ativo; ao descobrir ou decidir algo durável grava-se no
   mesmo turno; antes do fecho reconcilia-se o registrado com o real.
2. Cada gravação vive no dono da superfície: memória durável no OpenViking, execução e
   evidência na bead, comportamento em doc/ADR no mesmo PR, governança em
   skill/AGENTS.md/regra.
3. Sem tracker selecionado nada inventa um store; a gravação usa as superfícies
   disponíveis. Sessão Gas City cumpre o mesmo ciclo na sua bead e no mail.

## Consequências

- `rules/workflow/context-record.md` é a regra; `session-preflight`, `focus-recovery`,
  `gc-work` e `gc-agents` apontam para ela.
- O fecho de uma sessão é provado relendo as superfícies gravadas; handoff e checkpoint
  ficam no OpenViking.
