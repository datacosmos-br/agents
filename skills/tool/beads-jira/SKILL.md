---
name: beads-jira
description: "Alinha beads com Jira e Notion por MCP direto (sem bd jira). USE FOR: correlacionar bead com issue Jira, conciliar tema/épico e documentar no Notion. DO NOT USE FOR: configurar credenciais jira no bd, sync automático bd jira ou transição de tickets alheios sem instrução por item."
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0008","detect:opt-in:beads-jira","effective:2026-12-14","route:agent","subject:beads","subject:jira","usage:router"]'
---

# Beads ↔ Jira ↔ Notion alignment

Ative quando o trabalho de beads precisa aparecer/conciliar no Jira ou Notion. O
alinhamento é **direto por MCP** (Jira e Notion), com um dono por superfície:

| Superfície | Papel | Dono |
| --- | --- | --- |
| Código + PRs | verdade do que foi entregue | GitHub / repositórios |
| Beads | verdade de execução | `gc bd` (Gas City) |
| Jira | coordenação externa/negócio | projeto (ex. COSM206), via MCP |
| Notion | documentação durável e discussão | páginas do workspace, via MCP |

Leia o [procedimento completo](references/procedure.md) antes da primeira conciliação.

## Regra exterminada (2026-12-14)

`bd config set jira.*` e `bd jira sync` **não existem mais** como rota: o operador as
exterminou ("extermine isso ... SEM CHANCE"). Nunca configure token/URL/projeto no bd e
nunca rode sync automático. O alinhamento é feito por MCP com revisão.

## Conciliação em uma frase

Ao pegar um bead/tema/épico/discussão: localize tudo sobre ele em todas as fontes,
atualize tudo junto, **desduplique por identidade/tema (nunca por título)**, relacione,
feche o que foi resolvido e atualize o resto - nunca crie item paralelo para algo que já
tem dono.

## Convenção de leitura da hierarquia

| Beads | Jira |
| --- | --- |
| feature (macro épico) | Task sob Epic |
| task (filha de feature) | Subtask sob Task |
| bug | normalmente não espelhado |

É uma convenção de leitura, não automação.

## Padrões proibidos

- `bd config set jira.*`, `bd jira sync`, token Jira em settings/env do bd.
- Item paralelo para defeito/tema que já tem dono; lista mantida à mão.
- Transicionar, fechar ou reescrever ticket de outra equipe sem instrução por item -
  concilie por comentário/relacionamento, não por mutação silenciosa.
