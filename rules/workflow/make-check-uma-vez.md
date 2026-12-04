---
description: O hook de commit é a execução única de make check da fatia; check ou suíte completa à mão antes do commit é duplicação
capsule_summary: |
  O hook de commit roda `make check`, e essa é a execução única da fatia. `make check` e
  a suíte completa de testes à mão antes do commit são checagem duplicada e proibida: o
  hook roda o check e o CI roda check e suíte. Entre edições: o verbo rápido de lint
  declarado (`make lints` FLEXT e ai-hub, `make lint` repo agents) e só os testes
  estreitos da mudança. O hook prova o commit só se `git status` não muda depois dele;
  o que ele convergiu vai ao índice e é commitado de novo; falha do hook se corrige na
  causa.
metadata:
  aihub.tags: '["decision:ADR-0042","effective:2026-12-04","route:both"]'
---

# make check roda uma vez, no hook de commit

Delta do [ciclo de entrega](agent-delivery-doctrine.md#o-ciclo-de-entrega)
(`operator-order-2026-12-04-hook-is-the-check`,
`operator-order-2026-12-02-check-once-lints-fast`). O hook de commit roda `make check`:
todo commit, inclusive o de `ai-hub wip save`, roda o check, e essa é a execução única da
fatia. `make check`, `ai-hub wip check` ou a suíte completa de testes à mão antes do
commit são checagem duplicada e proibida: o hook roda o check e o CI roda check e suíte.
Entre edições rode o verbo rápido de lint declarado (`make lints` em FLEXT e ai-hub,
`make lint` no repositório agents) e só os testes estreitos da mudança. Nunca dois checks
nem "até não haver diff"; plano, prompt, skill ou bead que peça outro é corrigido no dono.
A execução do hook prova o commit só se `git status` não mostra mudança depois dela:
edição convergida pelo hook vai ao índice e é commitada de novo. Falha do hook se corrige
na causa. Um gate à mão só diagnostica um vermelho já visto; nunca é prova de fecho. Fork
externo segue o upstream. O procedimento fica em
`skills/project-wide/shell/make-check/SKILL.md`.
