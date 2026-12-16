# Governance Alignment - Decision Matrix

<!-- TOC START -->

- [Executive Summary](#executive-summary)
- [Cluster A — Catalog agents (→ PR, always fewer lines)](#cluster-a-catalog-agents-pr-always-fewer-lines)
- [Cluster B — Local Claude Copies (→ Catalog or Delete)](#cluster-b-local-claude-copies-catalog-or-delete)
- [Cluster C — Beads](#cluster-c-beads)
- [Coordination Note](#coordination-note)
- [Phase 3 Execution Plan](#phase-3-execution-plan)
- [Phase 4 Validation Gates](#phase-4-validation-gates)
- [Approval State](#approval-state)

<!-- TOC END -->

**Version:** 2 · **Date:** 2026-12-01 **Author:** Marlon Costa
<marlon.costa@datacosmos.com.br> **Lane:** `wip/governance-alignment` (continuation of
epic `ag-5imh`, governance-alignment-2026-12) **Integration:** `dev`

---

## Executive Summary

The phase-1 census is historical, not the current baseline. At source
`c4ebc4f6cad75aac1c38c84d347b4a47c29aaf13`,
[CI 46579584104](https://github.com/datacosmos-br/agents/actions/runs/46579584104/job/142410468331)
ran the native owners: `make audit` reported
**127 skills, 23 commands, 71 agents, 23 rules and 1238 neutral catalog resources**;
Waza verified **127 suites**. The source tree contains **39 numbered ADRs**; the ADR
index is a document, not a fortieth decision.

The earlier host census (128 skills, 40 ADR entries, 64 eval documents, 68 Claude
skills, 9 local agent skills and 952 Beads) used a different scope and is not comparable
to the public bundle. Host-only findings in B–C remain historical observations; this CI
did not remeasure or change that state. The audit helpers write their measured inventory
under the ignored `.reports/governance-audit/` directory. No host dump is a committed
catalog authority.

---

## Cluster A — Catalog `agents` (→ PR, always fewer lines)

| ID     | Finding                                                                                                                                                                                                                                                        | Verdict                                                                | Evidence                                                                                                                                                                                                                                                                                                       | Lines Before       | Lines After                                  |
| ------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------ | -------------------------------------------- |
| **A1** | `sprint-closure` (35 lines plus its 71-line `references/procedure.md`) and `release-closeout` (84 lines) both carried the same closure contract: merged-SHA evidence, no-ff landing, runtime proof, and the four-source Bead evidence rows duplicated in each. | **Merge sprint-closure into release-closeout — landed by this change** | Measured against the integration branch `dev`: `sprint-closure` cites `rules/law.md` items 6 and 10; `release-closeout` cites items 6, 10 and 11. The duplication the merge removes is the Bead evidence contract both defined. Merged contract: `release-closeout` (109) plus `references/procedure.md` (76). | 190 (35 + 71 + 84) | 185 (109 + 76), one skill and one file fewer |
| **A2** | 15 sentences in skills/commands restate a rule verbatim. Each becomes a link to the owning rule.                                                                                                                                                               | **Replace with rule links**                                            | Examples: `release-closeout:51` (git add -A → `rules/git/gitflow-branch-pr.md`), `verification-loop:23-24` (laws 1, 8 → `rules/law.md`), `security-triage.md:29` (scanner closure → `rules/security/scanner-closure.md`).                                                                                      | —                  | —                                            |
| **A3** | Docs that repeat rules: `docs/runbook-runtime.md:128-143` (proxy session safety → `rules/runtime/required-environment.md`), `docs/security/security-triage.md:9` (evidence standard → `rules/security/scanner-closure.md`).                                    | **Convert to rule links**                                              | Both passages restate rule content instead of referencing.                                                                                                                                                                                                                                                     | —                  | —                                            |
| **A4** | ADR-0040's status and index must name the supersession already recorded by its amendment.                                                                                                                                                                      | **Reflect the existing delivery-cycle amendment**                      | The 2026-11-24 amendment supersedes Decision 5 and Consequence 1 through `rules/workflow/agent-delivery-doctrine.md#o-ciclo-de-entrega`; the check runs in the commit hook after the runtime proof and narrow tests (ADR-0040 Amendment 2026-12-04). ADR-0042 separately retires the old public gate verbs.    | —                  | —                                            |

---

## Cluster B — Local Claude Copies (→ Catalog or Delete)

| ID     | Finding                                                                                                                                                                                                                                                                     | Verdict                                                                                                                                                                     | Evidence                                                                                                                                                            |
| ------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **B1** | Local skills in the agent home skills directory without catalog pair: `coordination-protocol`, `runtime-validation`, `session-preflight`, `focus-recovery`, plus ~60 others. `session-preflight` exists as command in catalog (`commands/governance/session-preflight.md`). | **Delete `session-preflight` skill (command is canonical). Import `coordination-protocol`, `runtime-validation`, `focus-recovery` if unique content; delete if duplicate.** | `session-preflight` skill (71 lines) vs command (72 lines) — command is canonical per `rules/workflow/canonical-commands.md`. Other skills need content comparison. |
| **B2** | Local rules in the agent home rules directory without catalog pair: `hooks/hook-python-interpreter.md`, `proxy/ccs-proxy-safety.md`, `workflow/flext-strict.md`.                                                                                                            | **Import into catalog `rules/`**                                                                                                                                            | Change-admission requires operator decision for rule changes. These are project-specific rules not in catalog.                                                      |
| **B3** | Content drift: `pr-sheriff` has extra `scripts/` and an AI Hub header in its local Claude copy; `wip-beads` body differs (extra resources: 3 refs + 3 scripts).                                                                                                             | **Regenerate both from catalog via AI Hub**                                                                                                                                 | Diff shows only AI Hub generated header + resources. Catalog version is source of truth.                                                                            |
| **B4** | An empty `.trash.bak.20261123/` directory remains in the local Claude skills root.                                                                                                                                                                                          | **Delete**                                                                                                                                                                  | Backup artifact, no longer needed.                                                                                                                                  |

---

## Cluster C — Beads

| ID     | Finding                                                                        | Verdict                                               | Evidence                                                            |
| ------ | ------------------------------------------------------------------------------ | ----------------------------------------------------- | ------------------------------------------------------------------- |
| **C1** | Beads `ag-1jrs` (PR #435) and `ag-8hvf` (PRs #199, #200) reported as resolved. | **Close with evidence after verifying at bead level** | Need to confirm PR merge SHAs and runtime proof.                    |
| **C2** | 33 other open beads — none are duplicates.                                     | **Keep open**                                         | Reconciled via `bd reconcile-beads` against git log and merged PRs. |

---

## Coordination Note

Three concurrent sessions running "RAG retrieval documentation alignment" on consumer
projects. This session handles the source (`agents`) only.

---

## Phase 3 Execution Plan

| Cluster | PR                                      | Scope                                                                     | Target Lines Reduction |
| ------- | --------------------------------------- | ------------------------------------------------------------------------- | ---------------------- |
| A       | `governance/catalog-rules-capsule`      | rules + capsule + ADR index                                               | ~35 lines              |
| B       | `governance/catalog-skills-standardize` | skills merge, frontmatter standardization (name, description, owner rule) | ~200+ lines            |
| C       | `governance/catalog-commands`           | commands cleanup                                                          | ~50 lines              |
| D       | `governance/docs-adr-index`             | docs + ADR index                                                          | ~100 lines             |
| E       | `governance/beads-closeout`             | beads (via `bd` only)                                                     | N/A                    |

**Mechanics:** Max 4 parallel worktrees, one reviewer with fresh context per diff.

---

## Phase 4 Validation Gates

- [ ] `make lint` green
- [ ] `make docs` green
- [ ] `make audit` validates the public bundle and reports its inventory
- [ ] Line count < baseline
- [ ] `bd list --status open` reconciled
- [ ] New agent session receives updated capsule + merged skills
- [ ] OpenViking ingest reflects canonical state
- [ ] Epic closed with merge SHAs

---

## Approval State

A1 was approved by the operator and executed in this lane; every other Cluster A–C
verdict still needs an operator decision. Change-admission law applies: only the
operator may modify rules (Cluster A2, A4, B2).
