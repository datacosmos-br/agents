# Public development surface for the immutable semantic governance bundle.

MISE_EXEC := mise exec --
UV_RUN := $(MISE_EXEC) uv run --no-sync
CACHE_HOME := $(if $(XDG_CACHE_HOME),$(XDG_CACHE_HOME),$(HOME)/.cache)
ARTIFACT_STATE_ROOT := $(CACHE_HOME)/agents-governance/artifacts
WAZA_STATE_ROOT := $(CACHE_HOME)/agents-governance/waza
BUN_CACHE_ROOT := $(CACHE_HOME)/agents-governance/bun
override export BUN_INSTALL_CACHE_DIR := $(BUN_CACHE_ROOT)
override export COVERAGE_CORE := ctrace
override export ARTIFACT_STATE_ROOT := $(ARTIFACT_STATE_ROOT)
# Opt-in artifact-runtime instrumentation; it never selects an operation or scope.
export ARTIFACT_PROFILE
override export WAZA_STATE_ROOT := $(WAZA_STATE_ROOT)
override export UV_PROJECT_ENVIRONMENT := $(CURDIR)/.venv
override export VIRTUAL_ENV := $(CURDIR)/.venv
override export GIT_CEILING_DIRECTORIES := $(abspath $(CURDIR)/..)
override export MISE_CEILING_PATHS := $(abspath $(CURDIR)/..)
override export MISE_GLOBAL_CONFIG_FILE := $(CURDIR)/config/mise-isolation.toml
override export MISE_SYSTEM_CONFIG_FILE := $(CURDIR)/config/mise-isolation.toml
override export MISE_OVERRIDE_CONFIG_FILENAMES := .mise.toml
override export MISE_OVERRIDE_TOOL_VERSIONS_FILENAMES := none
unexport UV_PYTHON UV_PROJECT

.DEFAULT_GOAL := help
PUBLIC_VERBS := help setup upg docs audit check runtime waza crg-check lint static conform mod mod-check shell duplication build test test-full validate-artifacts publish profile-waza profile-waza-report
.PHONY: $(PUBLIC_VERBS)
.DELETE_ON_ERROR:

CHECK_PHASE ?= primary
export CHECK_PHASE
# CI (GITHUB_ACTIONS) verifies only; outside CI `make check` converges gen, fix and fmt first (ADR-0042).
ifeq ($(GITHUB_ACTIONS),true)
override CI := Y
endif
.PHONY: _converge _gen _fix _fmt

ifeq ($(MAKELEVEL),0)
$(PUBLIC_VERBS): _bounded
.PHONY: _bounded
_bounded:
	+@timeout --signal=TERM --kill-after=2s 118s $(MAKE) --no-print-directory $(or $(MAKECMDGOALS),help) \
		|| { rc=$$?; [ $$rc -ne 124 ] || echo "ERRO make $(or $(MAKECMDGOALS),help): excedeu o limite de 118 s" >&2; exit $$rc; }
else

define BANNER
	@if [ -z "$$NO_COLOR" ]; then printf '\033[1;36m▶\033[0m %s\n' "$(1)"; else printf '▶ %s\n' "$(1)"; fi
	@if [ "$$ARTIFACT_PROFILE" = "1" ]; then printf 'COMMAND stage %s utc=' "$(1)"; date -u '+%Y-%m-%dT%H:%M:%SZ'; fi
endef

define RUN_TESTMON
	@TESTMON_MODE=$(1) $(UV_RUN) python tools/testmon_gate.py
endef

help: ## show the complete selector-free development surface
	@awk 'BEGIN{FS=":.*## "} /^## /{sub(/^## */,""); print ""; print} /^[a-z][a-z_-]*:.*## /{printf "  %-14s %s\n",$$1,$$2}' $(MAKEFILE_LIST)

## environment provisioning
setup: ## create the declared repository runtime environment and its commit hook
	$(call BANNER,setup · locked mise install + frozen bun install + uv venv + locked sync + commit hook)
	@MISE_LOCKED=true mise install --yes
	@MISE_LOCKED=true $(MISE_EXEC) bun install --frozen-lockfile --ignore-scripts
	@MISE_LOCKED=true $(MISE_EXEC) uv venv --python python --clear
	@MISE_LOCKED=true $(MISE_EXEC) uv sync --all-groups --locked
	@git config core.hooksPath .githooks

upg: ## resolve newest declared tools and dependencies into committed locks
	$(call BANNER,upg · mise lock + bun lock + uv lock)
	@MISE_LOCKED=false mise lock --upgrade --bump
	@MISE_LOCKED=false $(MISE_EXEC) bun update --latest --ignore-scripts
	@MISE_LOCKED=false $(MISE_EXEC) uv lock --upgrade --refresh

## generation + mutation (private; `make check` runs them outside CI)
# _converge repeats gen, fix, fmt until the working tree, hashed as a git tree
# through a throwaway index, stops changing (ADR-0042, FLEXT ADR-037); a tree
# still moving after CHECK_CONVERGE_MAX_PASSES passes fails. Same shape as the
# flext-infra template's _builtin_converge_all.
override CHECK_CONVERGE_MAX_PASSES := 5
_converge:
	@tree() { idx="$$(mktemp -u)"; GIT_INDEX_FILE="$$idx" git add -A && GIT_INDEX_FILE="$$idx" git write-tree; rc=$$?; rm -f "$$idx"; return $$rc; }; \
	before="$$(tree)" || exit 1; pass=0; \
	while :; do \
		pass=$$((pass + 1)); \
		if [ "$$pass" -gt $(CHECK_CONVERGE_MAX_PASSES) ]; then printf '%s\n' "check: gen -> fix -> fmt did not reach a fixed point in $(CHECK_CONVERGE_MAX_PASSES) passes" >&2; exit 1; fi; \
		$(MAKE) _gen && $(MAKE) _fix && $(MAKE) _fmt || exit 1; \
		after="$$(tree)" || exit 1; \
		if [ "$$after" = "$$before" ]; then printf '%s\n' "INFO: check: gen -> fix -> fmt fixed point after $$pass pass(es)"; break; fi; \
		before="$$after"; \
	done

_gen:
	$(call BANNER,gen · Beads activation)
	@$(UV_RUN) python tools/sync_beads_activation.py

## development gates
check: ## converge gen, fix, fmt outside CI, then run the non-test gates; CRG acceptance uses make crg-check
	$(if $(filter Y,$(CI)),,+@$(MAKE) _converge)
	$(call BANNER,check · complete non-test gate composition)
	+@$(MAKE) --jobs=2 runtime docs static mod-check conform waza

docs: ## validate documentation through the public bundle contract
	@$(MAKE) audit
	@$(UV_RUN) python tools/check_docs_links.py

audit: ## print the complete public semantic inventory
	$(call BANNER,audit · GovernanceBundle.load)
	@$(UV_RUN) python -c 'from agents_governance import GovernanceBundle, catalog_resources; bundle = GovernanceBundle.load(); resources = catalog_resources(bundle); d = bundle.delivery; print(f"{len(bundle.skills)} skills, {len(bundle.commands)} commands, {len(bundle.agents)} agents, {len(bundle.rules)} rules"); print(f"{len(resources)} authenticated neutral catalog resources"); print(f"capsule {d.total_chars} chars (prelude {d.prelude_chars} + rules {d.rule_summary_chars} + skills {d.skill_index_chars}), headroom {d.headroom_chars}/{d.contract.capsule_budget_chars - d.contract.restore_list_reserve_chars}")'

waza: ## validate provider-neutral skill suites with Waza
	$(call BANNER,waza · provider-neutral suites + deterministic spec proof)
	@$(UV_RUN) python tools/waza_gate.py

crg-check: ## verify CRG policy convergence across governed workspaces (ai-hub sync-crg-workspaces --check)
	$(call BANNER,crg-check · CRG policy drift gate (ag-nq7q))
	@ai-hub sync-crg-workspaces --check
	@printf '%s\n' 'CRG workspace policies and watch configuration verified.'

lint: ## fast external lint and formatting check
	$(call BANNER,lint · ruff check + ruff format --check)
	@$(UV_RUN) ruff check src tests tools
	@$(UV_RUN) ruff format --check src tests tools

static: ## lint, formatting, and whole-program Python type analysis (local only)
	@$(MAKE) lint
	$(call BANNER,static · pyrefly)
	@PYTHON_RESOURCES_OPERATION=check $(UV_RUN) python tools/python_resources_gate.py

profile-waza: ## profile the Waza coordinator; child code is not instrumented
	@mkdir -p .reports/profiles
	@$(UV_RUN) python -m cProfile -o .reports/profiles/waza.pstats tools/waza_gate.py

profile-waza-report: ## read coordinator costs and child waits, not child call profiles
	$(call BANNER,profile-waza-report · parent Python only; child work appears as waits)
	@$(UV_RUN) python -c 'import pstats; pstats.Stats(".reports/profiles/waza.pstats").sort_stats("cumtime").print_stats(30)'

conform: ## validate workflow and zero-duplication conformance
	@$(MAKE) shell
	@$(MAKE) duplication
	@git diff --check

_fmt:
	$(call BANNER,fmt · ruff format)
	@$(UV_RUN) ruff format src tests tools
	@PYTHON_RESOURCES_OPERATION=format $(UV_RUN) python tools/python_resources_gate.py

_fix:
	$(call BANNER,fix · ruff)
	@$(UV_RUN) ruff check --fix src tests tools
	@PYTHON_RESOURCES_OPERATION=fix $(UV_RUN) python tools/python_resources_gate.py
	@TESTMON_MODE=repair $(UV_RUN) python tools/testmon_gate.py

mod-check: ## reject unnormalized evaluation YAML
	$(call BANNER,mod-check · evaluation YAML normalization)
	@EVAL_YAML_MODE=check $(UV_RUN) python tools/normalize_eval_yaml.py

mod: ## normalize evaluation YAML and audit the bundle
	$(call BANNER,mod · evaluation YAML normalization)
	@$(UV_RUN) python tools/normalize_eval_yaml.py
	@$(MAKE) mod-check
	@$(MAKE) audit

shell: ## validate shell scripts and GitHub workflows
	$(call BANNER,shell · actionlint + shellcheck)
	@$(MISE_EXEC) actionlint .github/workflows/*.yml
	@$(MISE_EXEC) shellcheck .githooks/pre-commit skills/tool/wip-beads/scripts/reconcile-inventory.sh skills/tool/wip-beads/scripts/wip-beads.sh

duplication: ## enforce zero strict duplication in canonical source and evaluations
	$(call BANNER,duplication · jscpd)
	@$(MISE_EXEC) bun x --no-install jscpd src tests tools evals --config $(CURDIR)/.jscpd.json --exit-code 1

build: ## build source and wheel artifacts
	$(call BANNER,build · sdist + wheel)
	@ARTIFACT_MODE=build $(UV_RUN) python tools/artifact_gate.py

validate-artifacts: ## validate the exact sdist and wheel in isolation
	$(call BANNER,validate-artifacts · installed public bundle from sdist + wheel)
	@ARTIFACT_MODE=validate $(UV_RUN) python tools/artifact_gate.py

runtime: ## build, install, and load the public wheel
	$(call BANNER,runtime · atomic build + isolated sdist/wheel proof)
	@ARTIFACT_MODE=runtime $(UV_RUN) python tools/artifact_gate.py

test: ## run affected tests through the testmon database at its tool default
	$(call BANNER,test · pytest-testmon affected selection)
	$(call RUN_TESTMON,incremental)

test-full: ## run the complete local suite without the testmon plugin or database
	$(call BANNER,test-full · pytest without testmon)
	$(call RUN_TESTMON,full)

## release publication
publish: ## publish the validated tag artifacts
	$(call BANNER,publish · immutable GitHub release)
	@ARTIFACT_MODE=publish $(UV_RUN) python tools/artifact_gate.py

endif
