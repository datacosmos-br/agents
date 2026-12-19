---
name: py-parallel
description: "Escolhe e prova concorrência e paralelismo em Python com medição. USE FOR: mudar concorrência, paralelismo ou throughput em Python."
metadata:
  aihub.tags: '["activation:detected","decision:ADR-0008","detect:marker:pyproject.toml","detect:marker:requirements-dev.txt","detect:marker:requirements.txt","effective:2026-08-29","route:project","subject:python","supersedes:skill:python-parallelization","usage:router"]'
---

# [S0115] Python Parallelization

Read [the selection and proof procedure](references/procedure.md) before changing Python
concurrency, parallelism, or throughput behavior.

This skill owns workload classification, bounded execution, cancellation, cleanup, and
measured speedup. Use `py-dev` for general Python implementation, typing, debugging,
testing, and packaging. Never select async, threads, processes, or vectorization without
repository and workload evidence.
