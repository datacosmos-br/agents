---
description: Toda sessão de agente lê o contexto no início, grava o durável ao descobrir e atualiza o cursor antes de compactar ou fechar
capsule_summary: |
  Toda sessão, manual ou coordenada pelo Gas City, executa o ciclo de contexto:
  no início leia o OpenViking, a bead, o plano/handoff em disco e AGENTS.md/docs/ADR
  do projeto; ao descobrir ou decidir algo durável grave a evidência na bead, a
  memória no OpenViking e o doc/ADR no mesmo PR; antes de compactar, trocar de lane,
  fazer handoff ou fechar atualize o cursor do plano com o próximo comando exato e
  publique o checkpoint no OpenViking. Com o Notion conectado, cada tema tocado tem
  uma única página canônica na Datacosmos HQ, revalidada contra as fontes, com a
  origem de cada dado (skill notion-ssot); fato encerrado não volta como pergunta;
  o Notion cita código, doc e PR, nunca bead, e o repositório nunca aponta para o
  Notion. Fechar sem esse ciclo deixa o trabalho como não registrado.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-17","route:both"]'
---

# Ciclo de contexto da sessão

Delta da [lei](../law.md): uma sessão mantém três superfícies concordando sobre o
mesmo trabalho — o tracker (bead), a memória (OpenViking) e o cursor em disco
(plano/handoff) —, e o Notion espelha cada tema para leitura humana, em fluxo
manual ou coordenado pelo Gas City. As skills de
processo são escolhidas por [roteamento de skills](skill-routing.md); este é o
ciclo que abre e fecha toda sessão.

## Ler antes de agir

No início, na retomada, na troca de lane e na revisão de plano, recupere o
contexto do projeto antes de qualquer efeito: busca e memória do OpenViking
(`openviking_search`/`openviking_find`) do tema e do checkpoint, a bead canônica
do trabalho, o plano/handoff mais novo em disco com o cursor que ele nomeia, e
`AGENTS.md`, docs e ADRs do repositório. Com o Notion conectado, leia também a
página canônica do tema. Fato já registrado é relido, não
rederivado. Tracker suspenso ou ausente segue
[rastreabilidade de Beads](beads-traceability.md): nada de store substituto.

## Gravar ao descobrir

Cada descoberta, decisão, recusa ou bloqueio durável é gravado no dono
correspondente enquanto acontece:

- **bead** (dono do estado de execução): evidência decisiva — comando, cwd, exit,
  saída, recibo ou SHA integrado — e o bloqueio com dono nomeado;
- **OpenViking** (dono da memória de longo prazo): `remember` para decisões,
  bloqueios, recusas e estado de handoff; `write` para o registro da sessão;
- **docs/ADR** (dono da verdade escrita do projeto): no mesmo PR da mudança que
  descreve;
- **cursor em disco**: o plano/handoff vivo, atualizado a cada passo;
- **Notion** (leitura humana, quando conectado, em sessão, automação ou skill):
  uma página canônica por tema na Datacosmos HQ, revalidada contra as fontes e
  com duplicatas fundidas nela (`operator-order-2026-12-17-notion-ssot`);
  procedimento na skill `notion-ssot`. Referências seguem uma só
  direção: código e docs do repositório nunca apontam para o Notion; a bead pode
  apontar; o Notion aponta para código, doc e PR, nunca para bead.

Nada é declarado feito sem essa prova; uma recusa canônica é registrada com o
comando e o motivo, nunca forçada.

## Atualizar nas fronteiras

Antes de compactação, handoff, troca de lane ou DONE, persista o estado completo
no cursor: objetivo, estado medido, itens concluídos com SHA, bloqueios com dono
e o próximo comando exato; publique o checkpoint no OpenViking e a próxima bead
e, com o Notion conectado, atualize a página canônica do tema.
Um trabalho integrado atualiza o documento de fechamento do projeto na ponta.
Adote trabalho concorrente para a frente (lei 11): nunca reverta o registro de
outro ator.

## Fecho

A próxima sessão retoma apenas pelos registros: bead, memória e handoff
concordam, sem lane, branch, PR ou decisão não registrada.
