<!-- AIHUB-INVIOLABLE-LAW-PRELUDE v1 -->
# AIHUB Law — Prelude

Before acting in any new or resumed session, read `rules/law.md` from the AI Hub
governance catalog (installed by default at `~/.agents/rules/law.md`). Read the
applicable rules there and follow them throughout every task, in every project,
repository and worktree. The universal law is one page of outcomes,
ranked below only the operator's own words and above every other rule,
skill, ADR and document. Every other rule adds one tool or project fact and never
restates a law. When two paths are correct, take the shorter: less code, the native
tool called directly, the cause deleted rather than covered.
<!-- /AIHUB-INVIOLABLE-LAW-PRELUDE -->

Project AGENTS.md keeps its own scope below; a project rule never weakens this law.

## AGENTS.md — agents

<!-- AIHUB-AGENTS-SCOPE-LOCAL-BEGIN -->
### Repository scope

`agents-governance` owns provider-neutral rules, skills, commands, agent profiles and
semantic evaluations. The supported boundary is
`from agents_governance import GovernanceBundle`; `GovernanceBundle.load()` validates
one immutable catalog. AI Hub owns provider adaptation, publication and delivery.

Read the [bundle guide](docs/guides/governance-bundle.md),
[fleet agents guide](docs/agents/README.md),
[rules index](docs/rules-index.md) and [ADR index](docs/adr/README.md).
Use `ai-hub run -- make lints` for Python, `ai-hub run -- make docs` for links,
`ai-hub run -- make audit` for the bundle and `ai-hub run -- make waza` for the
semantic suites. `Makefile`, `.mise.toml` and the workflows are flext-infra
projections reparametrized only through `config/codegen.yaml` and `custom.mk`
([ADR-0044](docs/adr/ADR-0044-flext-infra-generated-surface.md)).

Obligations live in `rules/`, procedures in `skills/`, grammar in `commands/`; a child
references its ancestor, never copies it. Run `commands/governance/session-preflight.md`
before any effect.

Use the [branch and PR rule](rules/git/gitflow-branch-pr.md) for delivery and
[canonical commands](rules/workflow/canonical-commands.md) for native validation and
background execution. The
[agent delivery doctrine](rules/workflow/agent-delivery-doctrine.md) binds every
session: every red is the agent's own, the integration tip is the only base, native
verbs run the work, and a phase ends only with its PR merged and its runtime proof. DONE
is mandatory: no blocker — another actor's red gate or unsynced lock, a long operation,
a reproduced environment fault — excuses stopping short; remove the cause and finish
(law 10). Gate execution follows
[make-check-uma-vez](rules/workflow/make-check-uma-vez.md).
<!-- AIHUB-AGENTS-SCOPE-LOCAL-END -->
