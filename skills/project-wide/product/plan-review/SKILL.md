---
name: plan-review
description: "Revisa um plano de implementação de forma adversarial antes do código. USE FOR: pedirem revisão ou promoção de um plano concreto."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","supersedes:skill:implementation-plan-review","usage:on-demand"]'
---

# [S0095] Implementation Plan Review

Activate to review or promote a concrete implementation plan before coding. Do not
activate for source-code review, product discovery without approved intent, or
implementation of a plan whose review is not requested.

Read the [decision-completeness procedure](references/procedure.md). Ground the review in current
repository owners and pinned dependencies, preserve supported choices, and ask only for
decisions that cannot be derived.

Return an evidence-backed verdict and a complete replacement plan. Review is read-only
unless the operator separately authorizes changes to its destination.
