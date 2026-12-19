---
description: Toda sessão de agente lê o contexto no início, grava o durável ao descobrir e atualiza o cursor antes de compactar ou fechar
capsule_summary: |
  Toda sessão, manual ou coordenada pelo Gas City, executa o ciclo de contexto:
  no início leia o OpenViking, a bead, o plano/handoff em disco e AGENTS.md/docs/ADR
  do projeto; ao descobrir ou decidir algo durável grave a evidência na bead, a
  memória no OpenViking e o doc/ADR no mesmo PR; antes de compactar, trocar de lane,
  fazer handoff ou fechar atualize o cursor do plano com o próximo comando exato e
  publique o checkpoint no OpenViking. Com o Notion disponível, cada tema tem uma
  única referência na Datacosmos HQ, com links às origens: é lida antes de agir e
  atualizada ao descobrir; fato fechado não volta como pergunta e todo [TODO] é
  revalidado contra todas as fontes. Ponteiros têm direção: código-fonte nunca
  aponta para o Notion; a bead pode apontar para o Notion; o Notion aponta para o
  código, nunca para a bead (`operator-order-2026-12-17-notion-hq-ssot`).
  Fechar sem esse ciclo deixa o trabalho como não registrado.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-16","route:both"]'
---

# [R0027] Ciclo de contexto da sessão

Delta da [lei](../law.md): uma sessão mantém três superfícies concordando sobre o
mesmo trabalho — o tracker (bead), a memória (OpenViking) e o cursor em disco
(plano/handoff) — em fluxo manual ou coordenado pelo Gas City. As skills de
processo são escolhidas por [roteamento de skills](skill-routing.md); este é o
ciclo que abre e fecha toda sessão.

## Ler antes de agir

No início, na retomada, na troca de lane e na revisão de plano, recupere o
contexto do projeto antes de qualquer efeito: busca e memória do OpenViking
(`openviking_search`/`openviking_find`) do tema e do checkpoint, a bead canônica
do trabalho, o plano/handoff mais novo em disco com o cursor que ele nomeia, e
`AGENTS.md`, docs e ADRs do repositório. Com o Notion disponível, leia também a
referência única do tema na Datacosmos HQ e as posições mais novas que ela cita; a
Home é deprecated e nunca é lida, escrita ou usada. Fato já registrado é
relido, não rederivado, e fato fechado não volta como pergunta nem pedido de
confirmação. Na análise de conteúdo, o ponto atual pesa mais: ao cruzar fontes do mesmo
assunto, a mais nova decide; a mais antiga só desempata o que a nova não responde, e a
superada não é consultada. Recência não vence autoridade: operador e lei acima de
qualquer documento. Tracker suspenso ou ausente segue
[rastreabilidade de Beads](beads-traceability.md): nada de store substituto.

## Donos por lugar

Código → repositório na branch de integração; trabalho → Beads; memória →
OpenViking; documentação do tema → Notion HQ (um tema = uma página); documentação do
projeto → repositório (docs/ADR); demanda → Jira; arquitetura publicada → Confluence;
decisão → ADR no repositório dono. Um fato
vive só no seu dono; a correlação entre lugares é padronizada e coesa. Agentes
podem modificar Notion, Jira e Confluence; a direção dos ponteiros é a única
restrição.

## Gravar ao descobrir

Cada descoberta, decisão, recusa ou bloqueio durável é gravado no dono
correspondente enquanto acontece:

- **bead** (dono do estado de execução): evidência decisiva — comando, cwd, exit,
  saída, recibo ou SHA integrado — e o bloqueio com dono nomeado;
- **OpenViking** (dono da memória de longo prazo): `remember` para decisões,
  bloqueios, recusas e estado de handoff; `write` para o registro da sessão;
- **docs/ADR** (dono da verdade escrita do projeto): no mesmo PR da mudança que
  descreve;
- **referência do tema no Notion HQ** (dona do estado narrativo do tema, com o
  Notion disponível): posição atual com links às origens — ADR, PR, commit,
  e-mail, Jira —, nunca à bead; atualize a referência existente em vez de criar
  outra, e um [TODO] só fica depois de procurado em todas as fontes, dizendo onde
  se procurou. Código-fonte, docs, ADRs, regras e skills do repositório não
  apontam para o Notion; quem liga os dois lados é a bead, que pode citar a
  referência. Jira e Confluence nunca citam Notion nem bead; mantêm o fato técnico
  e a origem de código. As regras da HQ valem para toda sessão, automação e skill, com as
  adaptações de cada uma; procedimento na skill `notion-ssot`;
- **cursor em disco**: o plano/handoff vivo, atualizado a cada passo.

Nada é declarado feito sem essa prova; uma recusa canônica é registrada com o
comando e o motivo, nunca forçada.

## Atualizar nas fronteiras

Antes de compactação, handoff, troca de lane ou DONE, persista o estado completo
no cursor: objetivo, estado medido, itens concluídos com SHA, bloqueios com dono
e o próximo comando exato; publique o checkpoint no OpenViking e a próxima bead.
Um trabalho integrado atualiza o documento de fechamento do projeto na ponta.
Adote trabalho concorrente para a frente (lei 11): nunca reverta o registro de
outro ator. Registro superado é fechado no tracker, marcado "superado por" e
arquivado no doc; no acervo local, o útil é consolidado no vigente do tema em
trabalho, validado contra ele, e só então o superado é removido com marca de
supressão, um a um - idade não decide sozinha.

## Fecho

A próxima sessão retoma apenas pelos registros: bead, memória e handoff
concordam, sem lane, branch, PR ou decisão não registrada.
