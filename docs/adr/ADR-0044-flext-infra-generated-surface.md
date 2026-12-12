# ADR-0044 — flext-infra generates this repository's command and toolchain surface

**Status:** Accepted (operator, 2026-12-12). Amends ADR-0042.
**Scope:** `Makefile`, `.mise.toml`, `mise.lock`, `config/codegen.yaml`,
`.github/workflows/`, `package.json`, `VALIDATE_ON_CHANGE.md`, `README.md`.

## Context

ADR-0042 adopted FLEXT ADR-037 but kept a hand-written `Makefile` and `.mise.toml`. On
2026-12-12 the operator ordered: "Agents tem que usar make check e upg usados e
projetados por flext-infra"; "Essas coisas desalinhadas como waza tem que ser alinhadas e
tudo vir de uma mesma fonte e config ssot"; "todos os comandos tem que funcionar pela
forma canônica direta sem ajustes manuais"; and "Snyk e outras [ferramentas] tem que ser
instaladas como opcionais [e] usadas se seus segredos estiverem disponíveis via env
vars".

Measured at `c8521a10` in a fresh cloud session (shallow clone, no host Mise):

- `make setup` fails at once: `mise: not found`. The recipe calls a host `mise` and has
  no acquisition step. CI hides it with `jdx/mise-action`.
- `make check` fails in the `supersedes` resource gate on a shallow clone: the
  superseded path "does not resolve through Git history". CI hides it with
  `fetch-depth: 0`.
- `uv build` inside the artifact gate warns because the container exports the
  deprecated `UV_NATIVE_TLS`; the warning-strict gate fails.
- With those three adjusted by hand, `make setup` took 83 s of its 118 s bound, mostly
  compiling `waza` from Go source (`go:github.com/microsoft/waza/cmd/waza`, plus a Go
  toolchain used for nothing else). FLEXT and AI Hub install the prebuilt
  `github:microsoft/waza` from the flext-infra toolchain SSOT in about 3 s.
- `setup` runs `uv venv --clear` before `uv sync --locked`, recreating `.venv` on every
  run.
- `snyk` is declared with no consumer; `jscpd` comes from npm while the SSOT already
  provides `github:kucherenko/jscpd`.

AI Hub already consumes the flext-infra generator: its `.mise.toml` and `Makefile` are
projections of `Infra.codegen.toolchain` and its own `config/codegen.yaml` additions.

## Decision

- flext-infra generates `Makefile`, `.mise.toml` and the workflows here, as for AI Hub
  ("Make tem que ser projetado por flext-infra e ser corrigido de lá e agentes pode
  reparametrizar por config overrides", operator, 2026-12-12). `make check` and
  `make upg` are the projected verbs. This repository changes them only through config
  overrides in `config/codegen.yaml`: its own operations (`docs`, `audit`, `waza`,
  `shell`, `duplication`, `runtime`, `test`, ...) are declared there as
  `Infra.codegen.repository.extra_verbs` and its gates as `project_check_gates`. A
  defect in a generated recipe is fixed in the flext-infra template or schema, never
  here; no hand-written recipe file survives.
- One toolchain SSOT: the flext-infra base `Infra.codegen.toolchain.tools`, plus only
  the additions this repository needs in `config/codegen.yaml`. No hand-written tool
  entry, no second source for a tool the base declares (`waza`, `jscpd`), no tool
  without a consumer.
- A tool that needs a secret is optional: installed and run only when its credential
  variable is present; otherwise its gate reports `NOT EXECUTED` and blocks nothing. The
  schema for this belongs to the flext-infra toolchain owner (FLEXT ADR-038).
- The canonical verbs work directly on a fresh checkout. The generated setup acquires
  Mise itself; CI runs the same verbs without pre-provisioning steps. The history the
  `supersedes` gate needs is stated and provided by its owner, never by a manual fetch.

## Consequences

The hand-written `Makefile`, `.mise.toml` entries, `go` toolchain and npm `jscpd` are
removed in the same cutover. Until it lands, local runs need the three manual
adjustments above and are not canonical evidence; CI remains the canonical run.
ADR-0042's gate semantics are unchanged; only the ownership of the files moves.
