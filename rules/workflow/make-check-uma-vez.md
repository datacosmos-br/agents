---
description: Onde o hook de commit declarado do projeto roda make check, ele é a execução única da fatia; rodá-lo à mão antes é duplicação
capsule_summary: |
  Onde o hook de commit declarado do projeto já roda `make check`, ele é a execução
  única da fatia: rodar `make check` à mão antes de commitar é checagem duplicada e
  proibida. As linhas de hook e CI de cada projeto seguem valendo pelo contrato dele.
  Entre edições use o verbo rápido de lint declarado; rode a suíte de testes do
  projeto uma vez antes do commit; falha do hook se corrige na causa.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-04","route:both"]'
---

# make check roda uma vez, no hook de commit

Delta do [ciclo de entrega](agent-delivery-doctrine.md#o-ciclo-de-entrega), por ordem do
operador de 04/12/2026 (`operator-order-2026-12-04-hook-is-the-check`): onde o hook de
commit declarado do projeto roda `make check`, essa execução é a única da fatia, e um
`make check` manual antes do commit é duplicação proibida. Projeto cujo hook declara
outro gate segue o próprio contrato. O procedimento fica em
`skills/project-wide/shell/make-check/SKILL.md`.
