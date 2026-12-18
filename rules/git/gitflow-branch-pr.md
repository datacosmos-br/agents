---
description: Publicação de trabalho — commit, push, pull request, merge e aposentadoria de lane.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-17","route:personal"]'
---

# [R0009] Branch e pull request

Cada repositório declara sua branch de integração; promoção além dela precisa do
operador. O trabalho continua no checkout autorizado, num worktree dedicado quando as
regras de lane do projeto pedirem. Um PR tem uma raiz Git e carrega um passo de trabalho
completo. Quando o operador autoriza agregação, combine branches locais relacionadas num
passo completo, um PR e um CI de integração no head exato por repositório. Trabalho
inacabado vai apenas para uma ref de preservação autorizada. A saída do gerador
canônico, quando sua fonte rastreada mudou, entra inteira no commit, inclusive arquivos
ainda não rastreados; um check local verde não prova a árvore publicada. Uma base movida entra por
merge `--no-ff` pela regra `ai-hub wip` de [comandos
canônicos](../workflow/canonical-commands.md); o ator de integração declarado pelo
projeto aterrissa uma lane no seu head verde exato, no método que sua classe de branch
declara, uma vez que os checks declarados passam e as conversas de review estão
resolvidas, nunca com `--no-verify` ou `[skip ci]`; um merge administrativo é ato do
próprio operador, nunca de um agente. A revisão mesclada é revalidada ([lei](../law.md)
10). Trabalho local, em qualquer repositório ou subprojeto, é descartado só quando cada
contribuição real nele está na forge numa ref de preservação autorizada referenciada
por um item do tracker; um patch ou cópia local não é preservação. Seu dono, ou o ator
que o operador autorizou a adotá-lo, então apaga uma lane, local e remota, uma vez
que uma base recém-buscada mostre que ela não tem nada único. Uma lane aterrissada é
aposentada do mesmo jeito no mesmo ciclo. `ai-hub wip close` nunca entrega trabalho: um
commit "close … without changes" cujo diff próprio desde o merge-base não é vazio viola
FLEXT SOP DONE; o defeito é corrigido adiante no seu dono, sem rollback de estado
compartilhado ([ADR-0052 do
ai-hub](https://github.com/datacosmos-br/ai-hub/blob/dev/docs/adr/0052-wip-terminal-use-case-verbs.md#amendment-2026-12-17--close-never-discards-lane-work)).
Um checkout primário ou compartilhado e uma
branch de integração nunca são aposentados. Preservação e aposentadoria rodam pela
ferramenta de runtime do operador, que um projeto consumidor nunca integra nem documenta
como uso (tracker `operator-order-2026-11-05-preserve-on-forge`).

Um pull request precisa do hook nativo e da evidência de CI no head exato definidos em
[comandos canônicos](../workflow/canonical-commands.md) e da prova no ponto de entrada
real em [lei 9](../law.md). O CI de integração roda o verbo de teste do projeto; um CI que
o omite é defeito no seu dono de CI (`operator-order-2026-11-21-done-no-excuses`). Integre
o passo antes que o mesmo ator abra o próximo
(`operator-order-2026-11-15-pr-is-one-validated-step`). Ao fim de cada fase do plano e
do plano, cada PR verde é mesclado na branch de integração com um merge commit, e um
vermelho é corrigido à frente antes que a próxima fase comece
(`operator-order-2026-11-21-integration-pr-every-phase`).

Toda lane percorre sem interrupção o ciclo completo FLEXT SOP DONE: `save`, revisão
independente (o revisor registra `ai-hub wip approve --bead <id>`), `ship`, `check`, `land`, `close
--bead`, `clean --bead`, ponta de integração no checkout primário e a bead com
Implementado / Verificado / Não verificado; o DONE é o da emenda de 2026-12-13 do
`~/ai-hub/docs/adr/0045-ai-hub-as-glue.md`. A sessão dona de uma lane aquém do DONE não
abre outra; acumular lanes ou PRs abertos é violação: drene-os antes de qualquer
trabalho novo (`operator-order-2026-12-17-sop-done-enforced`). A aplicação é devida pelo
`~/ai-hub`: o AI Hub deve recusar lane nova enquanto houver uma aquém do DONE, e a ordem
`sop-done-sweep` (gcp-c8e, pendente) fecha o que já está DONE; até lá, cada sessão roda
`ai-hub wip close` e `clean` por conta própria. Bloqueio por sobrecarga do host não
para o ciclo: a sessão mede o gargalo e um agente o corrige à frente no dono
(`~/ai-hub`, `~/flext` ou `~/rope`), sobre a ponta dele, adotando e colaborando com as
sessões de lá; um agente abre o PR e o integra, e a sessão retoma o plano. O mesmo
protocolo vale como hotfix de falha do `ai-hub`. Comando que depende de `bd`, `gc` ou
`gh` e não consegue executá-lo termina com aviso ou erro explícito; qualquer outro
desfecho é falha gravíssima
(`operator-order-2026-12-17-overload-and-aihub-hotfix-protocol`). Beads, Dolt e Gas
City só são usados quando disponíveis no ambiente; ausentes, o passo é pulado com aviso
(`operator-order-2026-12-17-optional-beads-dolt-gascity`). Este arquivo é o único dono
das três ordens.
