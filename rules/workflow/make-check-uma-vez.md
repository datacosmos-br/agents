---
description: O hook de commit é o único make check da fatia; rodar make check à mão antes de commitar é checagem duplicada
capsule_summary: |
  O hook de commit já roda `make check`: ele é a execução única da fatia. Rodar
  `make check` à mão antes de commitar ou salvar é checagem duplicada e proibida.
  Entre edições use o verbo rápido de lint declarado pelo projeto; rode a suíte de
  testes do projeto uma vez antes do commit; falha do hook se corrige na causa.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-04","route:both"]'
---

# make check roda uma vez, no hook de commit

Ordem do operador de 04/12/2026 (`operator-order-2026-12-04-hook-is-the-check`), que
completa a de 02/12/2026 (`make check` uma vez por fatia).

- O hook de commit roda `make check`; essa é a execução única da fatia. `make check`
  manual antes de commitar ou salvar é duplicação e é proibido.
- A execução do hook só prova o candidato quando tudo está staged.
- Entre edições, o verbo rápido de lint declarado pelo projeto.
- O hook pode não rodar a suíte: rode os testes do projeto uma vez antes do commit.
- Falha do hook: corrija a causa e commite de novo; isso é nova execução, não repetição.

O procedimento fica em `skills/project-wide/shell/make-check/SKILL.md`.
