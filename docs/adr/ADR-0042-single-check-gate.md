# ADR-0042 — `make check` is the single gate

<!-- TOC START -->

- [Context](#context)
- [Decision](#decision)
- [Consequences](#consequences)
- [Amendment 2026-12-04](#amendment-2026-12-04)

<!-- TOC END -->

**Status:** Accepted (operator, 2026-11-27); amended by ADR-0044 (2026-12-12).
Supersedes ADR-0041. **Scope:** `Makefile`, `.github/workflows/release.yml`,
`rules/workflow/agent-delivery-doctrine.md`,
`skills/project-wide/shell/make-check/SKILL.md`, `README.md`.

## Context

ADR-0041 kept `gen`, `fix`, `fmt` and `ci` public here as a pre-#2791 repository. On
2026-11-27 the operator ordered: "use o padrão novo de make check, acabe com o gen, fmt,
fix". Measured at `97fcce7b`: the commit hook already ran `make check`, the Makefile had
no `ci` target, and `release.yml` still ran `make ci`.

## Decision

Local agents invoke the gate through `ai-hub run -- make check`. The
[command policy](https://github.com/datacosmos-br/agents/blob/dev/rules/workflow/canonical-commands.md) assigns platform
selection and resource limits to FLEXT Infra. Hook and CI invocations stay
inside their existing execution contexts.

This repository adopts FLEXT ADR-037 (flext-infra #2791):

- Public verbs drop `gen`, `fix`, `fmt` and `ci`; their recipes become private steps.
- Outside CI, `make check` repeats gen → fix → fmt until a pass leaves the tree
    unchanged (at most five passes, failing loudly otherwise), then runs the read-only
    gates. In CI (`GITHUB_ACTIONS=true`, so `CI := Y`) it converges nothing and is
    verify-only.
- `make upg` stays the only lock writer.
- The hook and CI rows per project are stated once in
  `rules/workflow/make-check-uma-vez.md`; only an external fork follows its upstream's
  gate contract.

## Consequences

Instructions that name `make gen`, `make fix`, `make fmt` or `make ci` in our
repositories are stale and are corrected at their owner. Forks keep their upstream
verbs.

## Amendment 2026-12-04

The commit hook's `make check` is the single run of the slice in our projects
(`operator-order-2026-12-04-hook-is-the-check`); no manual `make check` precedes it.
Only an external fork follows its upstream's gate contract.
