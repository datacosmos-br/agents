# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Service ports and orchestration for internal governance validation commands."""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path
from typing import Literal, Protocol

from flext_core import m, p, r

from agents_governance.gates import (
    artifact_gate,
    audit_bundle,
    check_docs_links,
    codes_gate,
    find_duplicates,
    inventory,
    normalize_eval_yaml,
    python_resources_gate,
    sync_beads_activation,
    waza_gate,
)
from agents_governance.gates.strict_subprocess import CommandError


class EmptyGateRequest(m.FrozenModel):
    """Empty request for parameterless governance gate commands."""


class PythonResourcesRequest(m.FrozenModel):
    """Request for Python skill-resources gate."""

    operation: Literal["check", "fix", "format"] = m.Field(
        default="check",
        description="Operation to run: check, fix, or format.",
    )


class ArtifactGateRequest(m.FrozenModel):
    """Request for distribution artifact gate."""

    mode: Literal["build", "publish", "runtime", "validate"] = m.Field(
        default="runtime",
        description="Artifact gate mode: build, publish, runtime, or validate.",
    )


class EvalNormalizeRequest(m.FrozenModel):
    """Request for eval YAML normalization."""

    mode: Literal["apply", "check"] = m.Field(
        default="apply",
        description="Normalization mode: apply or check.",
    )


class GateRunnerPort(Protocol):
    """Port defining the internal validation gate operations."""

    def audit_bundle(self) -> None:
        """Audit the public GovernanceBundle inventory and capsule budget."""
        ...

    def audit_inventory(self) -> None:
        """Generate the repository and local-artifact inventory."""
        ...

    def audit_duplicates(self) -> None:
        """Analyze duplicate bodies from the current inventory."""
        ...

    def docs_check_links(self) -> int:
        """Validate ADR index bijection and relative links."""
        ...

    def beads_sync_activation(self, root: Path) -> None:
        """Project portable Beads activation metadata."""
        ...

    def evals_normalize(self, mode: Literal["apply", "check"]) -> None:
        """Normalize or verify Waza eval YAML files."""
        ...

    def codes(self, mode: Literal["apply", "check"]) -> None:
        """Converge or verify artifact codes against the codes index."""
        ...

    def gate_python_resources(
        self, operation: Literal["check", "fix", "format"]
    ) -> None:
        """Validate or format Python skill resources."""
        ...

    def gate_waza(self, state_root: Path | None) -> None:
        """Run the Waza semantic-suite verification gate."""
        ...

    def gate_artifact(
        self,
        mode: Literal["build", "publish", "runtime", "validate"],
        state_root: Path | None,
        *,
        profile: bool,
    ) -> None:
        """Build and validate wheel/sdist distribution artifacts."""
        ...


class GovernanceGatePorts:
    """Default adapter delegating to internal gate implementations."""

    @staticmethod
    def audit_bundle() -> None:
        """Audit the public GovernanceBundle inventory and capsule budget."""
        audit_bundle.main()

    @staticmethod
    def audit_inventory() -> None:
        """Generate the repository and local-artifact inventory."""
        inventory.main()

    @staticmethod
    def audit_duplicates() -> None:
        """Analyze duplicate bodies from the current inventory."""
        find_duplicates.main()

    @staticmethod
    def docs_check_links() -> int:
        """Validate ADR index bijection and relative links.

        Returns:
            Exit code (0 on success, non-zero on link defects).

        """
        return check_docs_links.main()

    @staticmethod
    def beads_sync_activation(root: Path) -> None:
        """Project portable Beads activation metadata."""
        sync_beads_activation.project(root)

    @staticmethod
    def evals_normalize(mode: Literal["apply", "check"]) -> None:
        """Normalize or verify Waza eval YAML files."""
        normalize_eval_yaml.run(mode)

    @staticmethod
    def codes(mode: Literal["apply", "check"]) -> None:
        """Converge or verify artifact codes against the codes index."""
        codes_gate.main(["--mode", mode])

    @staticmethod
    def gate_python_resources(
        operation: Literal["check", "fix", "format"],
    ) -> None:
        """Validate or format Python skill resources."""
        python_resources_gate.run(operation)

    @staticmethod
    def gate_waza(state_root: Path | None) -> None:
        """Run the Waza semantic-suite verification gate."""
        waza_gate.run(state_root)

    @staticmethod
    def gate_artifact(
        mode: Literal["build", "publish", "runtime", "validate"],
        state_root: Path | None,
        *,
        profile: bool,
    ) -> None:
        """Build and validate wheel/sdist distribution artifacts."""
        artifact_gate.run(mode, state_root=state_root, profile=profile)


class GovernanceGatesService:
    """Service orchestrating repository governance gates over injected ports."""

    def __init__(self, *, ports: GateRunnerPort, repository_root: Path) -> None:
        """Bind the gate runner port and repository root."""
        self._ports = ports
        self._root = repository_root

    @staticmethod
    def _run_gate(fn: Callable[[], int | None], *, label: str) -> p.Result[str]:
        try:
            exit_code = fn()
        except (
            ValueError,
            TypeError,
            FileNotFoundError,
            ChildProcessError,
            CommandError,
            TimeoutError,
            RuntimeError,
            OSError,
        ) as exc:
            return r[str].fail(f"{label} failed: {exc}", exception=exc)
        if exit_code is not None and exit_code != 0:
            return r[str].fail(f"{label} failed with exit code {exit_code}")
        return r[str].ok(f"{label} passed")

    def audit_bundle(self, _req: EmptyGateRequest) -> p.Result[str]:
        """Run the governance bundle inventory audit.

        Returns:
            Result message on completion.

        """
        return self._run_gate(self._ports.audit_bundle, label="audit bundle")

    def audit_inventory(self, _req: EmptyGateRequest) -> p.Result[str]:
        """Run the repository and local-artifact inventory.

        Returns:
            Result message on completion.

        """
        return self._run_gate(self._ports.audit_inventory, label="audit inventory")

    def audit_duplicates(self, _req: EmptyGateRequest) -> p.Result[str]:
        """Run duplicate-body analysis over the current inventory.

        Returns:
            Result message on completion.

        """
        return self._run_gate(self._ports.audit_duplicates, label="audit duplicates")

    def docs_check_links(self, _req: EmptyGateRequest) -> p.Result[str]:
        """Run ADR bijection and relative-link validation.

        Returns:
            Result message on completion.

        """
        return self._run_gate(self._ports.docs_check_links, label="docs check-links")

    def beads_sync_activation(self, _req: EmptyGateRequest) -> p.Result[str]:
        """Project portable Beads activation metadata.

        Returns:
            Result message on completion.

        """
        return self._run_gate(
            lambda: self._ports.beads_sync_activation(self._root),
            label="beads sync-activation",
        )

    def evals_normalize(self, req: EvalNormalizeRequest) -> p.Result[str]:
        """Normalize or verify Waza eval YAML files.

        Returns:
            Result message on completion.

        """
        return self._run_gate(
            lambda: self._ports.evals_normalize(req.mode),
            label=f"evals normalize ({req.mode})",
        )

    def codes_check(self, _req: EmptyGateRequest) -> p.Result[str]:
        """Verify artifact codes against the codes index.

        Returns:
            Result message on completion.

        """
        return self._run_gate(lambda: self._ports.codes("check"), label="codes check")

    def codes_apply(self, _req: EmptyGateRequest) -> p.Result[str]:
        """Converge artifact codes and regenerate the codes index.

        Returns:
            Result message on completion.

        """
        return self._run_gate(lambda: self._ports.codes("apply"), label="codes apply")

    def gate_python_resources(self, req: PythonResourcesRequest) -> p.Result[str]:
        """Validate or format Python skill resources.

        Returns:
            Result message on completion.

        """
        return self._run_gate(
            lambda: self._ports.gate_python_resources(req.operation),
            label=f"gate python-resources ({req.operation})",
        )

    def gate_waza(self, _req: EmptyGateRequest) -> p.Result[str]:
        """Run the Waza semantic-suite verification gate.

        Returns:
            Result message on completion.

        """
        raw = os.environ.get("WAZA_STATE_ROOT")
        state_root = Path(raw) if raw else None
        return self._run_gate(
            lambda: self._ports.gate_waza(state_root),
            label="gate waza",
        )

    def gate_artifact(self, req: ArtifactGateRequest) -> p.Result[str]:
        """Build and validate wheel/sdist distribution artifacts.

        Returns:
            Result message on completion.

        """
        raw = os.environ.get("ARTIFACT_STATE_ROOT")
        state_root = Path(raw) if raw else None
        profile = os.environ.get("ARTIFACT_PROFILE") == "1"
        return self._run_gate(
            lambda: self._ports.gate_artifact(req.mode, state_root, profile=profile),
            label=f"gate artifact ({req.mode})",
        )
