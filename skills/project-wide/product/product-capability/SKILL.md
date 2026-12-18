---
name: product-capability
description: "Define a fronteira de capacidade a partir de intenção de produto aprovada. USE FOR: a decisão de produto existe mas a engenharia precisa do contrato de capacidade. DO NOT USE FOR: descoberta de produto sem decisão aprovada, detalhe de implementação já do dono de arquitetura ou pedido só de redação."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","usage:on-demand"]'
---

# [S0096] Product Capability

Activate when approved product intent exists but engineering still needs an explicit
capability boundary. Do not activate for product discovery without an approved decision,
implementation detail already owned by architecture, or a wording-only request.

## Preflight

Read the smallest authoritative set that establishes the actor, visible promise,
authorization boundary, business rules, data ownership, lifecycle, rollout or migration
constraints, non-goals, current consumers, and existing architecture. Classify each
statement as approved product truth, observed implementation, engineering preference, or
unresolved question.

Missing product truth stops the handoff before a capability artifact or implementation
effect. Never promote an inference, default, adjacent feature, or possible future
consumer into approved scope.

## Single contract

Publish the result at the project's declared product-context owner; do not invent a path
or parallel planning stack. Include only:

- capability: actor, surface, and material outcome;
- constraints: fixed rules, invariants, trust and ownership boundaries;
- implementation contract: inputs, outputs, states, transitions, and policy implications
  justified by current evidence;
- non-goals: explicitly excluded behavior;
- open questions: exact owner decisions that block implementation;
- handoff: ready for implementation, architecture review, or product decision.

The contract owns product intent, not schemas, service design, or delivery steps.
Reference those owners instead of copying them. A handoff is implementation-ready only
when every required product decision is resolved; otherwise return the first blocking
question without fallback scope or fabricated policy.
