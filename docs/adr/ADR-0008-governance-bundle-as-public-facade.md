# ADR-0008 — GovernanceBundle is the read-only semantic boundary

<!-- TOC START -->

- [Context](#context)
- [Decision](#decision)
- [Consequences](#consequences)
- [Amendment 2026-11-27 — development generation runs inside make check](#amendment-2026-11-27-development-generation-runs-inside-make-check)
- [Amendment 2026-12-17 — internal validation CLI and 4-bucket repository layout](#amendment-2026-12-17-internal-validation-cli-and-4-bucket-repository-layout)

<!-- TOC END -->

- **Status:** Amended by ADR-0038; amended 2026-12-17
- **Date:** 2026-09-03
- **Scope:** Package ownership, public API, validation, and delivery boundary; the
  test-verb contract is `rules/workflow/canonical-commands.md`, source cutovers follow
  law 6 of `rules/law.md`
- **Supersedes:** The provider-projection, runtime CLI, and composed-delivery decisions
  formerly recorded by ADR-0003, ADR-0004, and ADR-0005

## Context

This repository owns reusable governance meaning. AI Hub owns discovery of managed
projects, project classification, provider capabilities, generated instructions, hooks,
daemons, deployment, reconciliation, and global runtime distribution. Keeping either
responsibility on both sides created two owners and let runtime projection, home writes,
cleanup, backup, and compatibility paths drift independently from deployment reality.

## Decision

The `agents-governance` distribution exposes one immutable public snapshot:

```python
from agents_governance import GovernanceBundle

bundle = GovernanceBundle.load()
```

`GovernanceBundle.load(root=None)` is read-only. The frozen result contains exactly
these public fields: `root`, `schema_version`, `distribution_version`, `config`,
`skills`, `skill_metadata`, `commands`, `agents`, `rules`, and `law`. Loading validates
the complete semantic catalog, approval lineage, ownership map, metadata,
provider-neutral skill evaluation resources, and strict law surface before returning.
The same resources are packaged in both wheel and source distribution, so installation
does not rely on this checkout.

This distribution has no executable, provider renderer, projector, publisher, hook or
daemon implementation, project discovery, home-directory operation,
sync/clean/backup/archive command, live model/scanner runner, compatibility alias, or
second load path. AI Hub consumes the public bundle and alone owns all adaptation and
effects. Provider-generated files identify that owner and the exact regeneration
command; they never become canonical input.

**Amendment — 2026-09-14:** removed the residual project-tree writer, its exclusive
workspace configuration, and the `gen`/`propagate` development routes. AI Hub already
consumes `GovernanceBundle`, not that local mirror. Existing projected trees are not
deleted by this source cutover; their owned retirement belongs to AI Hub. Complete skill
references, scripts, and evaluation resources remain part of the read-only package and
its distribution contract.

**Amendment — 2026-10-29 (development-local generation):** the later `ag-la3h`
selection and commits `19e64c01` and `8226eafc` retain `make check` for development
outputs inside this repository checkout. The renderer in `tools/` is excluded
from the distribution and proves its generated hooks, plugin and instruction
pointers reach a deterministic fixed point. This narrows the earlier removal of
the development route; it does not restore a package projector, HOME writer,
installed runtime publisher or another delivery authority. AI Hub alone adapts
and publishes installed consumer surfaces from the public bundle. Repository
generation never establishes installed native-agent delivery.

**Amendment — 2026-12-01 (operator decision, ag-5imh):** revokes the 2026-10-29
development-local generation. `tools/governance_projection.py`,
`tools/sync_governance.py` and their test are deleted; `make check` writes no provider
hook, plugin or instruction pointer into any checkout. Their ignored residue blocked
`ai-hub wip` lane retirement; its removal belongs to the FLEXT Infra projection.

**Amendment — 2026-09-14 (resource contract):** each skill exposes its complete typed
resource inventory, with format, executable policy, configured mode and SHA-256.
`config/skills.json` owns that policy. `make runtime` compares installed sdist and wheel
resources against source bytes and declared modes through the public bundle. Development
gates include the executable Python resources and provision their SDKs without making
those SDKs package runtime dependencies. Claude and Poolside parser resources accept
authenticated private envelopes on stdin and emit complete structured evidence on
stdout; they neither discover physical sources nor publish files. AI Hub's adapter owns
authentication, association, private persistence and publication. Parser readiness does
not claim that downstream automatic collection is implemented.

**Amendment — 2026-09-14 (continuation context):** `strategic-compact` and
`plan-handoff` retain minimal owner/source revision, current refs, gate evidence,
freshness and next-action references on the existing authorized surface. They do not
create a second execution ledger or treat historical sessions as current authority; only
stale or unproven dependencies require renewed discovery.

The development surface is the standard Make vocabulary. Mutating correction targets
perform their declared operation directly. No selector is accepted.

**Amendment — 2026-09-14:** the operator removed Make application controls, including
the former dry-run override. Root verbs now have one execution contract without an
acknowledgement or replacement flag. Reconciliation is tracked by `flext-ro6mj.1`.

**Amendment — 2026-10-01** (tracker memory
`operator-ruling-2026-10-01-testmon-make-test-only`): the test verbs, their testmon
contract, where each runs, and the prohibition of any other pytest path are declared
only in `rules/workflow/canonical-commands.md` (section "Test verbs").

Runtime/public-contract proof precedes tests. Tests verify observable public behavior
and never define it; they use public roots, typed fixtures, and the applicable
flext-tests `tm/c/t/p/m/u` and conftest owners, with no mocks, private imports,
duplicated configuration, or hardcoded inventory totals.

FLEXT-managed projects preserve the strict dependency direction
`settings -> config -> c -> t -> p -> m -> u -> base -> services -> api -> cli`. They
keep one top-level class per module, move family members under `_<module>/` beginning
with `base.py`, and compose the public facade through an explicit diamond MRO.
flext-infra owns its validator, gates, and codegen; flext-core owns the reusable runtime
primitives.

## Consequences

- A consumer imports the distribution and receives one completely validated semantic
  snapshot or the first causal failure.
- Delivery can evolve in AI Hub without making provider details part of the semantic
  package contract.
- A source cutover rewires every consumer and removes superseded source, tests,
  fixtures, documentation and repository-owned generated projections in the same
  change, following `rules/law.md` item 6.
- Model-dependent evaluation and runtime validation remain AI Hub work; Waza here
  validates only the packaged provider-neutral skill resources.

## Amendment 2026-11-27 — development generation runs inside `make check`

Per the operator order of 2026-11-27 and FLEXT ADR-037, the `make check` route retained
above for development-local outputs is retired; that generation is now the first stage
of `make check`, which then validates. The facade boundary is unchanged. Since the
2026-12-01 amendment that generation is Beads activation only; it emits no provider
output.

## Amendment 2026-12-17 — internal validation CLI and 4-bucket repository layout

Per operator decision (2026-12-17), every executable and module in this repository lives
strictly in one of four buckets: `docs/`, `src/`, `tests/`, or build/release
artifacts (`dist/`). Standalone scripts in `tools/` and `docs/audit/*.py` are migrated
into `src/agents_governance/` behind a declarative FLEXT CLI entry point
(`python -m agents_governance <command> <subcommand>`, following `rules/architecture/cli-api-boundary.md`
and ADR-0048).

This internal CLI owns only repository-local bundle validation, documentation checks,
Waza/Python-resource/artifact gates, Beads activation metadata projection, and audit
inventory. It never writes to provider homes (`~/.agents`, `~/.claude`, `~/.codex`, etc.),
never adapts provider formats, and never replaces AI Hub's runtime ownership. This
amends the Decision sentence that this distribution has no executable: the package now
ships the internal validation CLI (`python -m agents_governance`), and still ships no
provider projector, hook generator or publication command.
