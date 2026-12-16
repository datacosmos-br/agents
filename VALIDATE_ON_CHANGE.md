# Governance repository validation

This guide applies to the `agents-governance` repository. [The law](rules/law.md) and
[canonical commands](rules/workflow/canonical-commands.md) own execution, deadlines,
test selection and phase closure; this guide does not restate them.

## Public surfaces

| Operation                                                                                                       | Root verb         | Evidence supplied                                                                                |
| --------------------------------------------------------------------------------------------------------------- | ----------------- | ------------------------------------------------------------------------------------------------ |
| Catalog and context budget                                                                                      | `make audit`      | Validated public bundle inventory and calculated delivery margin                                 |
| Documentation                                                                                                   | `make docs`       | Catalog validation, ADR identities and relative links                                            |
| Semantic suite structure                                                                                        | `make waza`       | A second generation that changes nothing, token budgets and every suite's specification coverage |
| Complete non-test acceptance (the commit hook's single run, [check once](rules/workflow/make-check-uma-vez.md)) | `make check`      | Documentation, code/resources, structural rules, workflows, duplication and isolated artifacts   |
| Incremental tests                                                                                               | `make tests`      | Native testmon selection or integrity-checked cache-hit accounting                               |
| Complete tests (explicit operator order only)                                                                   | `make tests-full` | Entire applicable suite recorded by Testmon in its own marker scope with `--testmon-noselect`    |

Inspect `make help` before invoking an operation. The verbs are flext-infra
projections ([ADR-0044](docs/adr/ADR-0044-flext-infra-generated-surface.md)); this
repository's own verbs and gates are declared in `config/codegen.yaml` and implemented
in `custom.mk`. `make setup` acquires Mise itself and reuses a valid `.venv`.

Known defects until their owners correct them: `make check` needs the full Git history
(CI checks out `fetch-depth: 0`), and a deprecated `UV_NATIVE_TLS` exported by the
container fails the artifact gate. A local run that works around them is not canonical
evidence; CI is.

Specification coverage and artifact installation validate the package contract.
They do not prove that AI Hub published a provider surface, withdrew its old copy,
or that a native agent loaded it. Those receipts belong to AI Hub's delivery owner.

Record the changed owner and consumers, command, cwd, exit, decisive output and
source revision on the selected available tracker task. When that tracker is
unavailable, preserve receipts only through separately authorized Git/PR/CI and
leave closure open. Integrate the exact candidate through
[branch and pull request](rules/git/gitflow-branch-pr.md); a source receipt never
replaces a merged revision or an installed runtime receipt.
