---
name: code-review
description: "Revisa um diff concreto com evidência: correção, regressões e riscos. USE FOR: pedirem revisão de diff, patch, mudança staged ou intervalo de commits. DO NOT USE FOR: implementação de uma correção já revisada, quando o pedido é só implementar."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","supersedes:skill:code-review-expert","usage:on-demand"]'
---

# Code Review Expert

Activate for an evidence-backed review of a concrete diff, patch, staged change, or
commit range. Do not activate when the user requests only implementation of an already
reviewed correction.

Read the `review procedure` (skill file). Review is read-only unless the user separately
authorizes implementation. Missing review targets, owners, or required context stop
before a verdict; never invent findings, approve by default, or substitute another
range.

Review runs in a fresh context: the reviewer receives only the specification and the
diff, never the author's plan or reasoning. Every finding carries `file:line`, severity
and a concrete failure scenario, most severe first; a finding without a reproducible
scenario is dropped. Verify a bot's finding in the code before acting on it. Each new
round uses a new reviewer.
