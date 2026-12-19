---
name: runtime-heal
description: "Recupera um serviço de runtime até prontidão provada, corrigindo o dono da falha. USE FOR: serviço falhar, não subir ou a release instalada não estiver servindo."
license: MIT
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0030","detect:opt-in:runtime-heal","effective:2026-10-28","route:project","subject:deployment","usage:on-demand"]'
---

# [S0067] Runtime heal

Recover a failed runtime service to proven readiness: diagnose at the failing
layer, cure the owner the traceback names, and close only with command
evidence that the service is serving — activation alone is never readiness.

Read [procedure](references/procedure.md) before any effect. The procedure owns the
ordered checklist (states, contracts, evidence commands, traps): service unit
triage, snapshot/publication contracts, compare-and-swap publication,
development-versus-production activation contracts, credential-projection
guard interplay, and idempotent-install proof. Every step ends in a captured
command; a step without captured output did not happen.

Configuration changes go through the existing publisher: each effect is complete or
absent (`rules/law.md` items 5 and 8), proven by the publisher read-back and on the
running service, never by source edits; `make check` is the repository gate, not the
effect proof. Provider eligibility stays in consumer policy.

A failure is cured at the owner the traceback names — never suppressed,
retried, bypassed, or normalized; an inherited environment marker is never
evidence of process context (ADR-0030). Compose with `deploy-lifecycle` when
the cure lands through a release, and with `$deploy-lifecycle` acceptance
before declaring the fleet healthy.
