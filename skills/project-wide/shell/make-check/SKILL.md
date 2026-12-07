---
name: make-check
description: "Seleciona e roda a validação nativa do repositório pelos verbos do Make raiz. Use quando precisar validar uma mudança."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","usage:router"]'
---

# Make check

Activate when selecting or running a repository's validation; an ordinary writing request
starts no provisioning.

Read the repository instructions and root Makefile, then run its declared verbs directly,
never an underlying tool in their place. `rules/workflow/canonical-commands.md` owns the
verbs, deadlines, profiling, locks and test selection.

- Follow the project's declared hook and CI rows and the delivery cycle in
  `rules/workflow/agent-delivery-doctrine.md`. Use `make setup` to install the
  committed locks and `make upg` to update them.
- Context contract (ADR-0042 agents; FLEXT ADR-038):
  - agents (non-FLEXT): hook = `make check`; CI = `make setup` + `make check` + `make test`.
  - FLEXT projects: hook and CI = `make setup` + `make check` + `make tests` (same rows).
  - Local convergence and coverage are defined by each project's accepted gate contract.
- O hook de commit já é o `make check` da fatia (operador, 04/12/2026,
  `operator-order-2026-12-04-hook-is-the-check`). todo commit dispara o hook;
  rodar `make check` à mão antes de salvar, commitar ou `wip check` antes do save é checagem
  duplicada e proibida. Entre edições use o verbo de lint rápido declarado do projeto; o hook só vale como prova de fecho com tudo staged (valida a árvore de trabalho; edição não staged fica fora do commit); falha do hook se corrige na causa e
  salva de novo.
- Record each run's command, directory, exit and decisive output for its scope.
  Compare native timing receipts for the same workload and verify behavior and coverage.

Check `$crg` consumers before declaring code dead. On a confirmed integration-tip red,
the finder fixes it this cycle via `rules/git/gitflow-branch-pr.md`. Record the full SHA
on the selected tracker when available, or in the PR otherwise.
