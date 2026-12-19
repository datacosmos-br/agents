# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Declarative FLEXT CLI composition root for internal governance validation."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from flext_cli import cli, m, p

from agents_governance.composition import compose_gates_service
from agents_governance.services.gates import (
    ArtifactGateRequest,
    EmptyGateRequest,
    EvalNormalizeRequest,
    GateRunnerPort,
    PythonResourcesRequest,
)


def _format_message(value: str) -> str:
    return value


def create_cli_app(
    *,
    ports: GateRunnerPort | None = None,
    repository_root: Path | None = None,
) -> p.Cli.Application:
    """Build the declarative FLEXT CLI application from the composition root.

    Returns:
        Configured CLI application.

    """
    service = compose_gates_service(ports=ports, repository_root=repository_root)
    app = cli.create_app_with_common_params(
        name="agents-governance",
        help_text="Internal validation and audit CLI for agents-governance.",
    )

    audit_group = cli.create_group(
        name="audit",
        help_text="Bundle, inventory, and duplicate audits.",
    )
    cli.register_result_routes(
        audit_group,
        (
            cli.result_route(
                metadata=m.Cli.CommandMetadata(
                    name="bundle",
                    help_text="Load GovernanceBundle and print inventory.",
                ),
                model_cls=EmptyGateRequest,
                handler=service.audit_bundle,
                success_formatter=_format_message,
            ),
            cli.result_route(
                metadata=m.Cli.CommandMetadata(
                    name="inventory",
                    help_text="Inventory repository and local artifacts.",
                ),
                model_cls=EmptyGateRequest,
                handler=service.audit_inventory,
                success_formatter=_format_message,
            ),
            cli.result_route(
                metadata=m.Cli.CommandMetadata(
                    name="duplicates",
                    help_text="Analyze duplicate bodies from the current inventory.",
                ),
                model_cls=EmptyGateRequest,
                handler=service.audit_duplicates,
                success_formatter=_format_message,
            ),
        ),
    )
    cli.add_group(app, group=audit_group, name="audit")

    docs_group = cli.create_group(
        name="docs",
        help_text="Documentation validation commands.",
    )
    cli.register_result_routes(
        docs_group,
        (
            cli.result_route(
                metadata=m.Cli.CommandMetadata(
                    name="check-links",
                    help_text="Validate ADR index bijection and relative links.",
                ),
                model_cls=EmptyGateRequest,
                handler=service.docs_check_links,
                success_formatter=_format_message,
            ),
        ),
    )
    cli.add_group(app, group=docs_group, name="docs")

    beads_group = cli.create_group(
        name="beads",
        help_text="Portable Beads activation commands.",
    )
    cli.register_result_routes(
        beads_group,
        (
            cli.result_route(
                metadata=m.Cli.CommandMetadata(
                    name="sync-activation",
                    help_text="Project portable Beads activation metadata.",
                ),
                model_cls=EmptyGateRequest,
                handler=service.beads_sync_activation,
                success_formatter=_format_message,
            ),
        ),
    )
    cli.add_group(app, group=beads_group, name="beads")

    evals_group = cli.create_group(
        name="evals",
        help_text="Waza evaluation suite commands.",
    )
    cli.register_result_routes(
        evals_group,
        (
            cli.result_route(
                metadata=m.Cli.CommandMetadata(
                    name="normalize",
                    help_text="Normalize or check Waza eval YAML files.",
                ),
                model_cls=EvalNormalizeRequest,
                handler=service.evals_normalize,
                success_formatter=_format_message,
            ),
        ),
    )
    cli.add_group(app, group=evals_group, name="evals")

    codes_group = cli.create_group(
        name="codes",
        help_text="Artifact code index commands.",
    )
    cli.register_result_routes(
        codes_group,
        (
            cli.result_route(
                metadata=m.Cli.CommandMetadata(
                    name="check",
                    help_text="Verify artifact codes against the codes index.",
                ),
                model_cls=EmptyGateRequest,
                handler=service.codes_check,
                success_formatter=_format_message,
            ),
            cli.result_route(
                metadata=m.Cli.CommandMetadata(
                    name="apply",
                    help_text="Converge artifact codes and regenerate the index.",
                ),
                model_cls=EmptyGateRequest,
                handler=service.codes_apply,
                success_formatter=_format_message,
            ),
        ),
    )
    cli.add_group(app, group=codes_group, name="codes")

    gate_group = cli.create_group(
        name="gate",
        help_text="Repository quality and artifact gates.",
    )
    cli.register_result_routes(
        gate_group,
        (
            cli.result_route(
                metadata=m.Cli.CommandMetadata(
                    name="python-resources",
                    help_text="Validate or format Python skill resources.",
                ),
                model_cls=PythonResourcesRequest,
                handler=service.gate_python_resources,
                success_formatter=_format_message,
            ),
            cli.result_route(
                metadata=m.Cli.CommandMetadata(
                    name="waza",
                    help_text="Run Waza semantic-suite verification.",
                ),
                model_cls=EmptyGateRequest,
                handler=service.gate_waza,
                success_formatter=_format_message,
            ),
            cli.result_route(
                metadata=m.Cli.CommandMetadata(
                    name="artifact",
                    help_text="Build and validate wheel and sdist artifacts.",
                ),
                model_cls=ArtifactGateRequest,
                handler=service.gate_artifact,
                success_formatter=_format_message,
            ),
        ),
    )
    cli.add_group(app, group=gate_group, name="gate")

    return app


def run_cli(
    args: Sequence[str] | None = None,
    *,
    ports: GateRunnerPort | None = None,
    repository_root: Path | None = None,
) -> int:
    """Execute the agents-governance CLI and finalize the result.

    Returns:
        Process exit code.

    """
    app = create_cli_app(ports=ports, repository_root=repository_root)
    result = cli.execute_app(
        app,
        prog_name="agents-governance",
        args=list(args) if args is not None else None,
    )
    return cli.finalize_result(result)
