---
name: beads-jira
description: "Alinha beads com o Jira Cloud pelo MCP Atlassian, sem bd jira. USE FOR: espelhar trabalho aberto entre beads e Jira ou ler/atualizar issues do COSM206."
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0008","detect:opt-in:beads-jira","effective:2026-12-15","route:agent","subject:beads","subject:mcp","supersedes:skill:beads-jira-integration","usage:router"]'
---

# Beads ↔ Jira pelo MCP Atlassian

`bd jira` e `bd config set jira.*` são exterminados: nenhum token Jira no store
bd, nenhum push/pull pelo CLI do beads. O único canal é o MCP Atlassian
(datacosmos.atlassian.net, cloudId `68114fb2-fce3-4fe8-8478-545d83674ef2`),
projeto COSM206.

## Regras

1. Beads/Dolt é a verdade de execução; Jira é coordenação externa. Correlação só
   por `external_ref` canônico ou identidade demonstrada; título igual não prova
   identidade nem parentesco.
2. Ler antes de escrever: bead (`ai-hub wip bead show` ou `gc bd show`) e issue
   Jira pelo MCP, com paginação completa.
3. Aplicar só diffs elegíveis; comentar no Jira com a evidência (comando, cwd,
   exit, saída decisiva) e fazer read-back.
4. Segunda passada idempotente sem delta antes de declarar alinhado.
5. Hierarquia: feature → Task under Epic; task → Subtask; bug não é espelhado.
6. Proibido: `bd jira sync/status`, `bd config set jira.*`, token Jira em
   env/arquivo/script, editar `external_ref` à mão, duplicar página ou ticket.

## Procedimento

- Localizar o tema em todas as fontes: bead(s), issue(s) Jira, página Notion,
  docs/ADR, código e PRs.
- Atualizar cada fonte no seu dono, desduplicado e relacionado.
- Registrar no bead: fontes lidas, mudanças aplicadas, read-back e pendências.

## Referências

- Índice Notion: "Alinhamento Jira ↔ Beads ↔ Notion ↔ Docs ↔ Código".
- COSM206-767: processo de conciliação.
