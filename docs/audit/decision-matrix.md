# Governance Alignment - Decision Matrix

**Date:** 2026-11-30
**Lane:** `wip/ag-5imh.3` (epic `ag-5imh`, governance-alignment-2026-12)
**Integration:** `dev`

---

## Executive Summary

Inventory measured: **23 rules, 128 skills, 23 commands, 54 docs, 40 ADRs, 2 agents, 64 evals, 68 local Claude skills, 9 local agent skills, 952 beads**

---

## Cluster A — Catalog `agents` (→ PR, always fewer lines)

| ID | Finding | Verdict | Evidence | Lines Before | Lines After |
|----|---------|---------|----------|--------------|-------------|
| **A1** | `sprint-closure` (40 lines) and `release-closeout` (77 lines) both cover closure with same merge-SHA evidence, repeat same prohibitions (`git add -A`, direct push, kill other lane process). `governance-audit` and `skill-governance` kept separate (weak overlap). | **Merge sprint-closure into release-closeout — landed by this change** | Both skills reference `rules/law.md` items 6, 10, 11; both require no-ff merge + runtime proof; `release-closeout` already deferred closure criteria to `sprint-closure`. Contract now lives in `release-closeout` plus its `references/procedure.md` resource. | 188 (40 + 71 + 77) | 185 (109 + 76), one skill fewer |
| **A2** | 15 sentences in skills/commands restate a rule verbatim. Each becomes a link to the owning rule. | **Replace with rule links** | Examples: `release-closeout:51` (git add -A → `rules/git/gitflow-branch-pr.md`), `verification-loop:23-24` (laws 1, 8 → `rules/law.md`), `security-triage.md:29` (scanner closure → `rules/workflow/scanner-closure.md`). | — | — |
| **A3** | Docs that repeat rules: `docs/runbook-runtime.md:128-143` (proxy session safety → `rules/runtime/required-environment.md`), `docs/security/security-triage.md:9` (evidence standard → `rules/workflow/scanner-closure.md`). | **Convert to rule links** | Both passages restate rule content instead of referencing. | — | — |
| **A4** | ADR-0040 header says "Accepted" but Decision 5 states "superseded by ADR-0042". Index (`docs/adr/README.md`) says only "Accepted". | **Annotate index: "partially superseded by ADR-0042"** | ADR-0040 line 3: `Status: Accepted (decision 5 superseded by ADR-0042)`. README.md lacks this notation. | — | — |

---

## Cluster B — Local Claude Copies (→ Catalog or Delete)

| ID | Finding | Verdict | Evidence |
|----|---------|---------|----------|
| **B1** | Local skills in the agent home skills directory without catalog pair: `coordination-protocol`, `runtime-validation`, `session-preflight`, `focus-recovery`, plus ~60 others. `session-preflight` exists as command in catalog (`commands/governance/session-preflight.md`). | **Delete `session-preflight` skill (command is canonical). Import `coordination-protocol`, `runtime-validation`, `focus-recovery` if unique content; delete if duplicate.** | `session-preflight` skill (71 lines) vs command (72 lines) — command is canonical per `rules/workflow/canonical-commands.md`. Other skills need content comparison. |
| **B2** | Local rules in the agent home rules directory without catalog pair: `hooks/hook-python-interpreter.md`, `proxy/ccs-proxy-safety.md`, `workflow/flext-strict.md`. | **Import into catalog `rules/`** | Change-admission requires operator decision for rule changes. These are project-specific rules not in catalog. |
| **B3** | Content drift: `pr-sheriff` has extra `scripts/` and an AI Hub header in its local Claude copy; `wip-beads` body differs (extra resources: 3 refs + 3 scripts). | **Regenerate both from catalog via AI Hub** | Diff shows only AI Hub generated header + resources. Catalog version is source of truth. |
| **B4** | An empty `.trash.bak.20261123/` directory remains in the local Claude skills root. | **Delete** | Backup artifact, no longer needed. |

---

## Cluster C — Beads

| ID | Finding | Verdict | Evidence |
|----|---------|---------|----------|
| **C1** | Beads `ag-1jrs` (PR #435) and `ag-8hvf` (PRs #199, #200) reported as resolved. | **Close with evidence after verifying at bead level** | Need to confirm PR merge SHAs and runtime proof. |
| **C2** | 33 other open beads — none are duplicates. | **Keep open** | Reconciled via `bd reconcile-beads` against git log and merged PRs. |

---

## Coordination Note

Three concurrent sessions running "RAG retrieval documentation alignment" on consumer projects. This session handles the source (`agents`) only.

---

## Phase 3 Execution Plan

| Cluster | PR | Scope | Target Lines Reduction |
|---------|-----|-------|------------------------|
| A | `governance/catalog-rules-capsule` | rules + capsule + ADR index | ~35 lines |
| B | `governance/catalog-skills-standardize` | skills merge, frontmatter standardization (name, description, owner rule) | ~200+ lines |
| C | `governance/catalog-commands` | commands cleanup | ~50 lines |
| D | `governance/docs-adr-index` | docs + ADR index | ~100 lines |
| E | `governance/beads-closeout` | beads (via `bd` only) | N/A |

**Mechanics:** Max 4 parallel worktrees, one reviewer with fresh context per diff.

---

## Phase 4 Validation Gates

- [ ] `make lint` green
- [ ] `make docs` green
- [ ] `make audit` zero duplicates
- [ ] Line count < baseline
- [ ] `bd list --status open` reconciled
- [ ] New agent session receives updated capsule + merged skills
- [ ] OpenViking ingest reflects canonical state
- [ ] Epic closed with merge SHAs

---

## Approval State

A1 was approved by the operator and executed in this lane; every other Cluster A–C verdict
still needs an operator decision. Change-admission law applies: only the operator may
modify rules (Cluster A2, A4, B2).
