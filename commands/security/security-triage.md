---
name: security-triage
description:
  Validate and close scanner findings from project-owned security triage reports.
argument-hint: "<one or more explicit repository roots>"
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","route:agent"]'
---

# [C0024] Security triage

Require `$ARGUMENTS` to name one or more explicit repository roots. Reject an empty,
nonexistent, symlinked, or ambiguous root before scanning. Use each repository's
declared security report and Make scanner owner. Discover its exact command through
`make help`; do not assume a scanner, token, raw tool, or generic command. Resolve an
external-token workflow from the current process environment without printing or
retrieving the credential. When its required token is absent before invocation, record
that workflow as `NOT EXECUTED`, make no green claim, and keep independently observed
findings blocking. Once invoked, a missing or invalid credential remains its raw first
failure.

For each finding, fix the owner source, regenerate derived files, update every consumer,
record the decision and reproducible evidence in the same report, and rerun the exact
scanner. Follow an active project tracker only when its runtime is selected, authorized,
and available. During suspension, create no substitute tracker or ledger and preserve
evidence only in separately authorized Git/PR/CI. Use the newest released scanner.
Closure, false-positive classification and suppression follow
[scanner closure](../../rules/security/scanner-closure.md). Report every command, exit
code, decisive output, affected root, and unresolved blocker.
