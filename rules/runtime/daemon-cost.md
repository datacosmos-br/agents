---
description: Daemons are cheap, bounded and compute shared facts once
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

# Daemons are cheap, bounded and share their work

AI Hub daemons must never weigh on the desktop (`ag-6fih`). This applies to
every daemon, supervisor, watcher, hook and spawner.

## Prohibited practices

- Walking `$HOME` or every worktree on a timer. Wide scans run only on an
  explicit operator verb; cycles read declared roots and the persisted inventory.
- Fixed short polls (< 5 s) without exponential backoff and a deadline.
- One subprocess (`git`, `uv`, `gh`, `bd`, `make`, `crg`) per repository per
  tick when the answer did not change; unbounded pools (`cpu_count`, `len(items)`).
- A cycle that redoes the whole job when its inputs are unchanged.
- A unit without `nice`, `cpu_weight`, `io_weight`, `cpu_quota` and memory
  limits; background units also take `io_scheduling_class: idle` and E-cores.

## Shared work, computed once

- Results that many consumers read (workspace inventory, `git` identity, forge
  facts, CRG graph, model inventory) have one owner that computes them once,
  persists them with an input fingerprint (mtime, HEAD, revision) and serves
  every daemon, hook and session from that record.
- A consumer only reads the record. When the fingerprint changed or the TTL
  expired, the consumer asks the owner to refresh and awaits that result; it
  never recomputes the fact itself. Two daemons computing the same fact is a
  defect at the owner, removed there (law 6).
- Concurrent requests for the same fact wait on the one in flight (single
  flight); they never start a second run.

## Enforcement

Review rejects a unit without the resource keys above and a new loop, scan or
fan-out that does not name its cadence, cap and cache owner. A unit found
without them is a defect fixed at `config/services.yaml`.
