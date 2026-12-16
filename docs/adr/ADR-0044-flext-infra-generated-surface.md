# ADR-0044 — flext-infra generates this repository's command and toolchain surface

<!-- TOC START -->

- [Context](#context)
- [Decision](#decision)
- [Consequences](#consequences)
- [Offender inventory (2026-12-12)](#offender-inventory-2026-12-12)

<!-- TOC END -->

**Status:** Accepted (operator, 2026-12-12). Amends ADR-0042.
**Scope:** `Makefile`, `.mise.toml`, `mise.lock`, `config/codegen.yaml`,
`.github/workflows/`, `package.json`, `VALIDATE_ON_CHANGE.md`, `README.md`.

## Context

ADR-0042 adopted FLEXT ADR-037 but kept a hand-written `Makefile` and `.mise.toml`. On
2026-12-12 the operator ordered: "Agents tem que usar make check e upg usados e
projetados por flext-infra"; "Essas coisas desalinhadas como waza tem que ser alinhadas
e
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
- The generated setup installs the committed locks with `uv sync --locked` into the
  existing `.venv` and never recreates a valid environment (`uv venv --clear` goes).
- `UV_NATIVE_TLS` is not set by any source here: Claude Code cloud containers export it
  from their proxy profile (`/etc/profile.d/ccr-agent-proxy-ca.sh`). The warning-strict
  artifact gate keeps rejecting the resulting `uv` warning; nothing in this repository
  unsets, translates or filters it. The origin is reported to the platform owner.

## Consequences

The hand-written `Makefile`, `.mise.toml` entries, `go` toolchain and npm `jscpd` are
removed in the same cutover. Until it lands, local runs need the three manual
adjustments above and are not canonical evidence; CI remains the canonical run.
ADR-0042's gate semantics are unchanged; only the ownership of the files moves.

## Offender inventory (2026-12-12)

Operator order: "Esses adrs de agents tem que ser corrigidos e todo o resto como ofensor
aos padrões flext strict". A read-only audit of `origin/dev` at `c8521a10` against the
FLEXT root `AGENTS.md`, its ADRs and the flext-infra `tooling.yaml` found the classes
below. Counts are `git grep` line counts; each class is corrected at its owner in its
own pull request.

Build and tooling, removed by this ADR's cutover:

- No `[tool.ruff]` section (Ruff runs its default preset); hand-written pytest,
  coverage and pyrefly tables; `.jscpd.json` ignores beyond the license-header axiom.
- 23 public verbs instead of the approved common interface; a hard-coded 118 s bound on
  every verb, tests included, repeated in seven CI lines; `test-full` without Testmon;
  convergence up to five passes instead of one pass plus a no-op proof.
- Dependabot writes `uv.lock` and `bun.lock` (only `make upg` writes locks);
  `astral-sh/setup-uv` beside the Mise `uv`; `.python-version` beside `.mise.toml`;
  `ast-grep`, `gitleaks` and `snyk` declared without a consumer; long inline
  `python -c` programs in recipes.

Decisions in force that contradict FLEXT law, each corrected by amendment:

- ADR-0040: the session waits with a queued heavy verb (FLEXT: only the verb queues);
  superseded clauses remain beside three amendments.
- ADR-0042: five convergence passes; the hook-is-the-check amendment predates the
  receipt-per-tree contract (FLEXT ADR-037/038).
- ADR-0015 places the tag grammar in `config/skills.json`, but the closed namespace set
  is a literal `frozenset` in `catalog.py`.
- ADR-0006 and ADR-0024 point at rules that no longer exist; the link gate ignores
  paths in code spans. The index is hand-kept and out of order, with three header
  formats.
- ADR-0043 is written in Portuguese and carries a personal e-mail address.

Python (`src/`, `tools/`, `tests/`):

- 28 `@dataclass` contracts and no Pydantic model; no `c/t/p/m/u` facades although
  `flext-core` is a dependency; 70 `object` annotations; 412 bare `raise` of
  built-in exceptions; 10 broad catches (1 `except Exception`, 9 `except BaseException`)
  instead of `r` railway results.
- 90 module-level functions in `src`, 11 files with several top-level classes; a
  hand-written eager `__init__.py`; `yaml`, `subprocess` and `argparse` imported outside
  facades; 30 direct `os.environ` reads without a typed settings owner; 49 module-level
  literal sets; one `# noqa`.
- Tests import submodule paths, embed code in strings with `sys.path.insert`, and
  hard-code timeouts.

Open for the operator: whether English-only (FLEXT) applies to governance prose here,
which is Portuguese in 41 files including `rules/law.md`; and what happens to superseded
ADRs, which ship in the wheel: ADR-0006 says the superseded source corpus is deleted,
not archived, while the active ADR-0039 (decision 3) says superseded ADRs are not
rewritten.
