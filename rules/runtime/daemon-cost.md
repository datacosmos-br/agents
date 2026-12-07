---
description: Daemons baratos, limitados e que calculam fatos compartilhados uma vez
capsule_summary: |
  Nenhum daemon pesa no desktop: sem varredura de HOME ou worktrees em ciclo,
  sem poll curto sem backoff, sem trabalho refeito quando nada mudou, toda unit
  com teto de CPU, IO e memória. Fatos compartilhados têm um dono que calcula
  uma vez e todos leem o registro. Toda execução de agente, sessão ou subagente roda com
  teto de 2 vCPU e 8 GB (`systemd-run --user --scope -p CPUQuota=200% -p MemoryMax=8G`)
  e paralelismo nunca acima de 4; mais só pedindo ao operador com o motivo
  (`operator-order-2026-12-05-load-cap`).
metadata:
  # Why (aligned on lane wip/ag-6fih, ai-hub deploy unblock): this rule is
  # host-scoped — it names host tools (bd/gh/crg/make) — so it must stay on the
  # agent home, never projected into projects. route:both made the governance
  # scope gate refuse it ("host vocabulary: bd") and abort every `make deploy`,
  # which left the ai-hub daemons on a stale runtime.
  aihub.tags: '["decision:ADR-0038","effective:2026-12-04","route:personal"]'
---

# Daemons são baratos, limitados e compartilham o trabalho

Daemons do AI Hub não devem pesar no desktop (`ag-6fih`). Vale para todo daemon,
supervisor, watcher, hook e spawner.

## Práticas proibidas

- Varredura de `$HOME` ou de toda worktree em timer. Varreduras amplas rodam
  apenas por verbo explícito do operador; ciclos leem raízes declaradas e o
  inventário persistido.
- Polls curtos fixos (< 5 s) sem backoff exponencial e deadline.
- Um subprocesso (`git`, `uv`, `gh`, `bd`, `make`, `crg`) por repositório por
  tick quando a resposta não mudou; pools não limitados (`cpu_count`,
  `len(items)`).
- Ciclo que refaz o trabalho inteiro quando suas entradas não mudaram.
- Unit sem `nice`, `cpu_weight`, `io_weight`, `cpu_quota` e limites de memória;
  units de segundo plano também usam `io_scheduling_class: idle` e E-cores.

## Trabalho compartilhado, calculado uma vez

- Resultados que muitos consumidores leem (inventário de workspaces, identidade
  `git`, fatos do forge, grafo CRG, inventário de modelos) têm um dono que
  calcula uma vez, persiste com fingerprint de entrada (mtime, HEAD, revisão) e
  serve todo daemon, hook e sessão a partir desse registro.
- Um consumidor apenas lê o registro. Quando o fingerprint mudou ou o TTL
  expirou, o consumidor pede ao dono para atualizar e aguarda esse resultado;
  nunca recalcula o fato sozinho. Dois daemons calculando o mesmo fato é defeito
  no dono, removido lá (lei 6).
- Requisições concorrentes do mesmo fato aguardam a única em voo (single
  flight); nunca iniciam uma segunda execução.

## Execução

A revisão rejeita unit sem as chaves de recurso acima e um novo loop, varredura
ou fan-out que não nomeie sua cadência, teto e dono do cache. Uma unit encontrada
sem elas é defeito corrigido em `config/services.yaml`.
