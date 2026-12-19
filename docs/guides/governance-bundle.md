# Using the governance bundle

<!-- TOC START -->

- [Public API](#public-api)
- [Local development](#local-development)
- [Plan reconciliation](#plan-reconciliation)

<!-- TOC END -->

`agents-governance` is the provider-neutral semantic authority consumed by AI Hub. The
repository owns canonical rules, skills, commands, agent profiles, their typed metadata,
approval lineage, and one semantic evaluation suite per skill. AI Hub owns project
discovery, provider adaptation, hooks, generated instructions, transactional deployment,
runtime reconciliation, and global distribution.

## Public API

```python
from agents_governance import GovernanceBundle, catalog_resources

bundle = GovernanceBundle.load()
resources = catalog_resources(bundle)
```

The returned frozen snapshot exposes `root`, `schema_version`, `distribution_version`,
`config`, `eval_policy`, `skills`, `skill_metadata`, `commands`, `agents`, `rules`, and
`law`. Loading is read-only and fails on the first catalog, evaluation-resource,
approval, ownership, metadata, profile, command, rule, or strict-prelude defect.

The central-catalog data boundary is `catalog_resources(bundle)`, returning a
path-sorted tuple of frozen `CatalogResource(relative_path, content, mode, sha256)`
records. Paths are portable relative physical-file identities, content is bytes,
mode is the publication permission bits, and SHA-256 addresses those exact bytes.
Construction rejects mutable content, noncanonical paths, negative/non-integer modes
or bits outside native permissions, and digests that do not match the immutable bytes.
Loading captures the enrolled inputs before semantic validation; the capsule and
catalog use those same inputs. Later source edits or additions affect only a new
load. Publication permissions are validated when the catalog API is requested;
loading does not construct and discard a publication. Physical-file checks remain
mandatory.
The Hatch build hook enrolls the catalog in the wheel and sdist. Configuration
and enrollment data are SDK inputs. Only the files selected by the public API
belong to the central publication.

As specified by [ADR-0022](../adr/ADR-0022-home-global-materialized-projection.md), AI
Hub must consume these records to publish the neutral central catalog. In particular,
the central `AGENTS.md` consists of `bundle.law.prelude` and
`render_capsule(bundle).text`, never the checkout's repository-local scope block or AI
Hub's own instructions. Legacy `UNIVERSAL_CORE.md` is not enrolled by this contract. AI
Hub retains transaction, destination, activation and withdrawal ownership. `make audit`
loads the public bundle and captures this catalog through the same public API;
`make runtime` compares that inventory, its content digests and modes in each installed
wheel and sdist against the public source API, separately from skill resources. This
source contract is not an installed-artifact or live-publication receipt;
source/installed byte, mode and digest equality must be measured separately. Native AI
Hub adoption of this API is not established by this SDK source change.

There is deliberately no provider projector, provider adapter, hook generator,
home-directory writer, cleanup command, live model runner, security runner,
compatibility alias, or second bundle loading path in this package. Every
executable and module is meant to live in one of four buckets (`docs/`, `src/`,
`tests/`, or build/release artifacts `dist/`), and internal repository validation
runs through `python -m agents_governance <command> <subcommand>` (`audit`, `docs`,
`beads`, `evals`, `gate`) per [ADR-0008 Amendment 2026-12-17](../adr/ADR-0008-governance-bundle-as-public-facade.md#amendment-2026-12-17--internal-validation-cli-and-4-bucket-repository-layout).

See [Fleet agents (`docs/agents/`)](../agents/README.md) for native discovery,
required configuration, and best practices across all 10 fleet agents.

## Local development

| Operation                                     | Root verb         | Evidence supplied                                                                              |
| --------------------------------------------- | ----------------- | ---------------------------------------------------------------------------------------------- |
| Catalog and context budget                    | `make audit`      | Validated public bundle inventory and calculated delivery margin                               |
| Documentation                                 | `make docs`       | Catalog validation, ADR bijection and relative links                                           |
| Semantic suite structure                      | `make waza`       | Deterministic projection, token budgets and every suite's spec coverage                        |
| Complete non-test acceptance                  | `make check`      | Documentation, code/resources, structural rules, workflows, duplication and isolated artifacts |
| Incremental tests                             | `make tests`      | Native Testmon selection or integrity-checked cache-hit accounting                             |
| Complete tests (explicit operator order only) | `make tests-full` | Entire applicable suite with `--testmon-noselect`                                              |

Run `make setup` to provision Mise and install the committed locks. Use the
installed AI Hub for agent work once the environment is ready.

```bash
ai-hub run -- make help
ai-hub run -- make lints
ai-hub run -- make audit
ai-hub run -- make docs
ai-hub run -- make tests TESTS=tests/test_governance_bundle.py
```

The project declares its operations in `config/codegen.yaml` and implements them
in `custom.mk`. FLEXT Infra owns the generated Makefile, toolchain and workflows
([ADR-0044](../adr/ADR-0044-flext-infra-generated-surface.md)). Only
`ai-hub run -- make upg` changes dependency locks. The agent entry point preserves
the checkout, arguments and terminal. The runner warns if kernel limits are
unavailable. Bootstrap, internal recipes, commit hooks and CI stay native.

Outside CI, `ai-hub run -- make check` converges the generated files and portable
Beads metadata. AI Hub binds the checkout to its existing Beads database and owns
provider activation. Keep local Dolt data out of Git.

The test verbs' Testmon contract is declared in
[`rules/workflow/canonical-commands.md`](https://github.com/datacosmos-br/agents/blob/dev/rules/workflow/canonical-commands.md).
CI runs the rows declared in
[`rules/workflow/make-check-uma-vez.md`](https://github.com/datacosmos-br/agents/blob/dev/rules/workflow/make-check-uma-vez.md).
The Waza gate proves the projected suite schema, every skill/evaluation reference, the
exact spec threshold, and token ceilings; model execution belongs to a selected AI Hub
runtime and is not claimed by this package.

`make check` and `make tests` validate the immutable package without requiring the
host's AI Hub runtime. Under
[ADR-0010](../adr/ADR-0010-optional-host-runtime-boundary.md), host CRG convergence is a
separate, mandatory installed-integration acceptance step: run
`ai-hub run -- make crg-check` alongside the package gates on the selected host. That
explicit verb requires the public `ai-hub` command and propagates any missing command or
policy failure. Remote package CI proves the package; it never claims host CRG
convergence.

Release sdists and wheels contain every resource required by `GovernanceBundle.load()`:
configuration, skills, semantic skill evals, rules, commands, agents, the strict prelude
owner, and documents referenced by the governance map. Each artifact is validated
without a source checkout and performs no writes when loaded.

Skill resources expose their format, SHA-256 and configured publication mode through
`GovernanceBundle`. `make runtime` attests the exact resource inventory, bytes and
physical modes after installing both artifacts. It also exercises the public catalog
API and compares its paths, bytes, modes and digests with the source snapshot.
`make check` type-checks every Python resource selected from that inventory, with SDK
dependencies owned by the development dependency group.

`ARTIFACT_PROFILE=1 ai-hub run -- make check` (or `ai-hub run -- make runtime`) adds
cProfile captures under `ARTIFACT_STATE_ROOT` without changing any gate, artifact,
dependency, deadline or validation scope; a missing capture is missing evidence.

For continuation, use `plan-handoff` and `focus-recovery`: retain links to the
current owner/source revision, refs, measured gates, freshness and next action in the
existing authorized plan or PR, not a second status ledger. Claude and Poolside
resources are pure private parsers; ZCode's parser likewise reads only stdin. The caller
must authenticate and select the source before piping it to the parser. Discovery and
transactional publication remain consumer responsibilities.

## Plan reconciliation

Project and provider publication runs only through AI Hub. This package has no
project-tree generation verb; its native gates validate the read-only bundle and
packaged resources without replacing a local `.agents` tree.

The `/reconcile-plans` command selects the
[plan-reconciliation procedure](https://github.com/datacosmos-br/agents/blob/dev/skills/tool/plan-reconciliation/references/procedure.md).
It composes the existing documentation, architecture, tracker-revalidation, and
interruption owners. Collection adapters and projection destinations remain consumer
configuration; AI Hub alone distributes the complete skill resources.

Reconciliation transfers valid pending work to Beads and maintained documentation before
retiring one fully accounted plan at a time; it does not implement historical proposals.
The
[tracker rule](https://github.com/datacosmos-br/agents/blob/dev/rules/workflow/beads-traceability.md)
makes `TODO.md` AI Hub's generated view of open issues, never an input. This governance
contract does not claim that the automation is implemented or activated; real runtime
and delivery receipts remain with AI Hub.
