---
name: beads-jira
description: "Alinha beads com o Jira Cloud pelo MCP Atlassian, sem bd jira. USE FOR: espelhar trabalho aberto entre beads e Jira ou ler/atualizar issues do Jira. DO NOT USE FOR: configurar credenciais Jira no bd, rodar bd jira sync/pull/push ou chamar REST direto sem o MCP."
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0008","detect:opt-in:beads-jira","effective:2026-12-15","route:agent","subject:beads","subject:mcp","supersedes:skill:beads-jira-integration","usage:router"]'
---

# [S0123] Beads ↔ Jira pelo MCP Atlassian

`bd jira` e `bd config set jira.*` são exterminados: nenhum token Jira no store
bd, nenhum push/pull pelo CLI do beads. O único canal é o MCP Atlassian no site
verificado do pedido (datacosmos.atlassian.net no contexto atual), com o
projeto Jira que o próprio pedido nomear (COSM206 no contexto atual).

## Regras

1. Beads/Dolt é a verdade de execução; Jira é coordenação externa. Correlação só
   por `external_ref` canônico - a URL `<site>/browse/<KEY>`, por exemplo
   `https://datacosmos.atlassian.net/browse/COSM206-123` - ou identidade
   demonstrada; título igual não prova identidade nem parentesco. Chave nua ou
   `jira-<KEY>` não é reconhecida pela CLI e seria sobrescrita por um push futuro.
2. Ler antes de escrever: bead (`bd show <bead>`) e issue Jira pelo MCP, com
   paginação completa.
3. Caminho único de escrita da identidade: após o read-back verificado da issue,
   `bd update <bead> --external-ref <site>/browse/<KEY>`. Edição direta do campo
   no store ou à mão é proibida.
4. Aplicar só diffs elegíveis; comentar no Jira com a evidência (comando, cwd,
   exit, saída decisiva) e fazer read-back.
5. MCP indisponível: registrar a alinhamento como NOT EXECUTED e propagar a
   primeira exceção; sem retry, sem fallback, sem pular autenticação e sem
   degradar para outro canal.
6. Segunda passada idempotente sem delta antes de declarar alinhado.
7. Hierarquia: feature → Task under Epic; task → Subtask; bug não é espelhado.
8. Proibido: `bd jira sync/status`, `bd config set jira.*`, token Jira em
   env/arquivo/script, duplicar página ou ticket.

## Procedimento

- Localizar o tema em todas as fontes: bead(s), issue(s) Jira, página Notion,
  docs/ADR, código e PRs.
- Atualizar cada fonte no seu dono, desduplicado e relacionado.
- Registrar no bead: fontes lidas, mudanças aplicadas, read-back e pendências;
  o bead pode citar a página do tema no Notion, e esta skill não aponta para ela.

## Recuperação (órfãos e duplicatas)

1. Espelhou a issue mas o `bd update --external-ref` falhou: auditar com JQL
   `project = <PROJECT> AND created >= "<data>"` (sem `parent IS EMPTY`: a
   issue criada pode ter pai).
2. Reler o bead e todas as issues criadas; provar qual é a canônica e qual é a
   duplicata antes de tocar em qualquer uma.
3. Transicionar só a duplicata provada para Done com o comentário
   `duplicate from sync <data>; canonical mirror is <KEY>`.
4. Reler os dois lados (bead e issue) antes de retomar; nunca re-empurrar sem
   read-back, porque `external_ref` é a única chave de dedup.

## Referências

- COSM206-767: processo de conciliação.
