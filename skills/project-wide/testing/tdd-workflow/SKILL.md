---
name: tdd-workflow
description: "Prova comportamento observável no runtime real e depois fixa regressão. USE FOR: implementar ou corrigir comportamento observável."
metadata:
  aihub.tags: '["decision:ADR-0031","effective:2026-10-23","usage:on-demand"]'
---

# [S0108] Behavioral Regression Workflow

Activate when implementing or correcting observable behavior that needs real-runtime
proof and subsequent regression validation. Read the
[complete procedure](references/procedure.md) and compose the documentation-first and
runtime-first rule owners before effects. Implement and prove the actual behavior before
changing tests; this procedure has no test-first branch. Do not add tests for a
prose-only or configuration-preserving edit with no behavior boundary.

A regression for a non-trivial fix proves it pins the fix through the $verification-loop
negative gate.
