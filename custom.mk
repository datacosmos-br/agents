# agents-governance project handlers: the only sanctioned extension surface of
# the generated Makefile (flext-infra make.custom_handler_policy, ADR-0044).
# Public verbs are declared in config/codegen.yaml repository.extra_verbs; each
# has one _custom-<verb> handler here. Lifecycle hooks compose the repository's
# own gates into the generated check: pre-check converges this repository's
# generated inputs outside CI and the commit hook (CI verifies them), post-check
# runs the bundle, documentation, Waza, shell and artifact gates.
# The policy admits no top-level variable, so each handler carries the external
# state roots its tools require as target-specific exports.

pre-check:
	$(if $(filter Y C,$(CI)),,@$(UV_RUN) python tools/sync_beads_activation.py)
	@EVAL_YAML_MODE=$(if $(filter Y C,$(CI)),check,apply) $(UV_RUN) python tools/normalize_eval_yaml.py

post-check _custom-waza: export WAZA_STATE_ROOT := $(or $(XDG_CACHE_HOME),$(HOME)/.cache)/agents-governance/waza
post-check _custom-runtime _custom-publish: export ARTIFACT_STATE_ROOT := $(or $(XDG_CACHE_HOME),$(HOME)/.cache)/agents-governance/artifacts

post-check:
	@$(UV_RUN) python tools/audit_bundle.py
	@$(UV_RUN) python tools/check_docs_links.py
	@$(UV_RUN) python tools/waza_gate.py
	@actionlint .github/workflows/*.yml
	@shellcheck skills/tool/wip-beads/scripts/reconcile-inventory.sh skills/tool/wip-beads/scripts/wip-beads.sh
	@ARTIFACT_MODE=runtime $(UV_RUN) python tools/artifact_gate.py

_custom-audit:
	@$(UV_RUN) python tools/audit_bundle.py

_custom-docs:
	@$(UV_RUN) python tools/audit_bundle.py
	@$(UV_RUN) python tools/check_docs_links.py

_custom-waza:
	@$(UV_RUN) python tools/waza_gate.py

_custom-shell:
	@actionlint .github/workflows/*.yml
	@shellcheck skills/tool/wip-beads/scripts/reconcile-inventory.sh skills/tool/wip-beads/scripts/wip-beads.sh

_custom-runtime:
	@ARTIFACT_MODE=runtime $(UV_RUN) python tools/artifact_gate.py

_custom-publish:
	@ARTIFACT_MODE=publish $(UV_RUN) python tools/artifact_gate.py

_custom-crg-check:
	@ai-hub sync-crg-workspaces --check

# The repository's tests run only through its Testmon gate (tests/conftest.py
# rejects any other pytest entry). Testmon's coverage core is the C tracer.
_custom-tests _custom-tests-full: export COVERAGE_CORE := ctrace

_custom-tests:
	@TESTMON_MODE=incremental $(UV_RUN) python tools/testmon_gate.py

_custom-tests-full:
	@TESTMON_MODE=full $(UV_RUN) python tools/testmon_gate.py
