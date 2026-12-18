---
description: Hook de commit é a execução única de make check; check à mão é duplicação
capsule_summary: |
  Execute cada comando local uma vez pelo executor canônico da aplicação gestora
  (`<aplicação> run -- COMANDO [ARG...]`).
  O hook de commit roda `make check`. Ciclo global: termine o trabalho, deixe o lint declarado
  verde, rode `make check` para convergir as projeções e corrija o resto sem desfazer a
  geração (`operator-order-2026-12-05-lints-then-check-projection`). Repetir check como
  prova e a suíte completa à mão antes do commit seguem proibidos; a verificação da lane
  roda o lint e lê o PR, nunca `make check`. Entre edições: o verbo rápido
  de lint declarado (`make lints` em FLEXT e onde adotado, agents incluído) e só os testes
  estreitos da mudança (`make tests` em FLEXT e onde adotado, agents incluído). O hook
  prova o commit só se o estado do checkout não muda depois dele. O que ele convergiu vai ao
  índice e é commitado de novo; falha do hook se corrige na causa. Gate à mão só
  diagnostica um vermelho já visto. Fork externo segue o upstream.
metadata:
  aihub.tags: '["decision:ADR-0042","effective:2026-12-04","route:both"]'
---

# [R0030] make check roda uma vez, no hook de commit

Delta do [ciclo de entrega](agent-delivery-doctrine.md#o-ciclo-de-entrega)
(`operator-order-2026-12-04-hook-is-the-check`,
`operator-order-2026-12-02-check-once-lints-fast`). O hook de commit roda `make check`:
todo commit, inclusive o produzido pelo verbo de lane, roda o check, e essa é a execução
única da fatia.

Ordem de 05/12 (`operator-order-2026-12-05-lints-then-check-projection`), em toda
sessão, projeto e agente: com o trabalho terminado e o lint declarado verde,
`make check` roda para convergir as projeções; o que sobrar se corrige sem desfazer a
geração. Fora desse ciclo, `make check` repetido como prova é duplicado e proibido. A
verificação da lane roda o lint declarado e lê o PR, nunca `make check`. A suíte
completa à mão (`make tests-full`) antes do commit também é, salvo a ordem explícita de
[comandos canônicos](canonical-commands.md).

Linhas declaradas (dono único; ADR-0042 registra a decisão): hook = `make check`; CI =
`make setup` + `make check` + o verbo de teste declarado: `make tests` em FLEXT
(ADR-038) e onde adotado, agents incluído (ADR-0044); `make test` nos demais repos Make
com a forma singular.

Entre edições use o executor de [comandos canônicos](canonical-commands.md) para o lint
rápido declarado (`make lints` em FLEXT e onde adotado, agents incluído) e só os testes
estreitos da mudança. Use `make tests` em FLEXT e onde adotado (seleção incremental Testmon, seletor
manual de arquivo proibido), `make test` nos demais repos Make com a forma singular.
Nunca check à mão nem "até não haver diff"; plano, prompt, skill ou bead que peça outro
é corrigido no dono.

A execução do hook prova o commit só se o estado do checkout permanece inalterado
(índice, arquivos rastreados e não rastreados) após a execução.
Edição convergida pelo hook vai ao índice e é commitada de novo. Falha do hook se
corrige na causa. Um gate à mão só diagnostica um vermelho já visto; nunca é prova de
fecho. Fork externo segue o upstream. O procedimento fica em
`skills/project-wide/shell/make-check/SKILL.md`.
