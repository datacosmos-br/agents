# agents-governance project handlers: the only sanctioned extension surface of
# the generated Makefile (flext-infra make.custom_handler_policy, ADR-0044).
# Public verbs are declared in config/codegen.yaml repository.extra_verbs; each
# has one _custom-<verb> handler here. Lifecycle hooks compose the repository's
# own gates into the generated check: pre-check converges this repository's
# generated inputs outside CI and the commit hook (CI verifies them), post-check
# runs the bundle, documentation, Python-resource, Waza, shell and artifact gates.
# The policy admits no top-level variable, so each handler carries the external
# state roots its tools require as target-specific exports.

pre-check:
	$(if $(filter Y C,$(CI)),,@$(UV_RUN) python tools/sync_beads_activation.py)
	@$(UV_RUN) python tools/codes_gate.py --mode $(if $(filter Y C,$(CI)),check,apply)
	@EVAL_YAML_MODE=$(if $(filter Y C,$(CI)),check,apply) $(UV_RUN) python tools/normalize_eval_yaml.py

# post-check composes the repository's gates once, through the same handlers
# as their public verbs.
post-check:
	+@$(SELF_MAKE) _custom-docs _custom-python-resources _custom-waza _custom-shell _custom-runtime

_custom-waza: export WAZA_STATE_ROOT := $(or $(XDG_CACHE_HOME),$(HOME)/.cache)/agents-governance/waza
_custom-runtime: export ARTIFACT_STATE_ROOT := $(or $(XDG_CACHE_HOME),$(HOME)/.cache)/agents-governance/artifacts
_custom-publish: export ARTIFACT_STATE_ROOT := $(or $(XDG_CACHE_HOME),$(HOME)/.cache)/agents-governance/artifacts

_custom-audit:
	@$(UV_RUN) python tools/audit_bundle.py

_custom-docs: _custom-audit
	@$(UV_RUN) python tools/check_docs_links.py

# Skill Python resources: Ruff and Pyrefly over the bundle inventory.
_custom-python-resources:
	@PYTHON_RESOURCES_OPERATION=check $(UV_RUN) python tools/python_resources_gate.py

_custom-waza:
	@$(UV_RUN) python tools/waza_gate.py

# Every tracked skill script, so a new one is linted without a list edit.
_custom-shell:
	@actionlint .github/workflows/*.yml
	@shellcheck $(sort $(wildcard skills/*/*/scripts/*.sh skills/*/*/*/scripts/*.sh))

_custom-runtime:
	@ARTIFACT_MODE=runtime $(UV_RUN) python tools/artifact_gate.py

_custom-publish:
	@ARTIFACT_MODE=publish $(UV_RUN) python tools/artifact_gate.py

_custom-crg-check:
	@ai-hub sync-crg-workspaces --check

# Approval stages are wrappers: each chains its generated builtin (wrapper
# parity). Both modes record Testmon data with the C tracer. Only incremental
# runs select tests by impact.
_custom-tests: export COVERAGE_CORE := ctrace
_custom-tests-full: export COVERAGE_CORE := ctrace
_custom-tests: export TESTMON_MODE := incremental
_custom-tests-full: export TESTMON_MODE := full

_custom-tests:
	+@$(SELF_MAKE) _builtin-tests

_custom-tests-full:
	+@$(SELF_MAKE) _builtin-tests-full
