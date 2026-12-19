# AUTO-GENERATED FILE — Regenerate with: make check
"""Agents Governance package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_core import d, e, h, r, s, x

    from agents_governance._git import checked_git, read_git
    from agents_governance._process import run_process
    from agents_governance.agent_profiles import AgentProfile, audit_agent_profiles
    from agents_governance.approvals import (
        APPROVAL_NAMESPACES,
        ApprovedArtifact,
        approval_tags,
        audit_precedence,
        core_tags,
        resolve_approval_tags,
        resolve_reference,
        supersedes_identity,
        validate_decision_tag,
        validate_effective_tag,
        validate_supersedes_tag,
    )
    from agents_governance.bundle import BUNDLE_SCHEMA_VERSION, GovernanceBundle
    from agents_governance.capsule import (
        CAPSULE_MARKER,
        OPCODE_MARKER,
        Capsule,
        render_capsule,
    )
    from agents_governance.catalog import (
        NON_PORTABLE_PROJECT_REFERENCE,
        Catalog,
        SkillCategory,
        SkillRecord,
    )
    from agents_governance.catalog_paths import CATALOG_PATHS, CATALOG_PREFIX
    from agents_governance.cli_api_boundary import (
        AstGrepPort,
        BoundaryConfig,
        BoundaryFinding,
        RawMatch,
        RuleScope,
        SubprocessAstGrep,
        scan,
    )
    from agents_governance.commands import (
        CommandRoute,
        CommandSpec,
        audit_command_specs,
    )
    from agents_governance.constants import AgentsGovernanceConstants, c
    from agents_governance.delivery import (
        DeliveryContract,
        DeliverySnapshot,
        audit_delivery,
    )
    from agents_governance.frontmatter import (
        cast_mapping,
        detect_duplicate_key,
        parse_frontmatter,
        require_exact_fields,
        string_array,
    )
    from agents_governance.governance_config import (
        CoordinationPolicy,
        GatePolicy,
        GovernanceConfig,
        audit_governance_config,
        load_governance_config,
    )
    from agents_governance.law_surface import PRELUDE_END, PRELUDE_START, LawSurface
    from agents_governance.markdown_references import (
        local_reference_targets,
        resolve_physical_reference,
    )
    from agents_governance.models import AgentsGovernanceModels, m
    from agents_governance.protocols import AgentsGovernanceProtocols, p
    from agents_governance.provenance import (
        __version__,
        published_sha,
        source_root,
        version,
    )
    from agents_governance.resources import (
        CatalogResource,
        catalog_resources,
        resource_root,
    )
    from agents_governance.rules import (
        RuleActivation,
        RuleDistribution,
        RuleSpec,
        audit_rule_specs,
        prompt_defense_body,
    )
    from agents_governance.skill_evals import (
        EvalBehaviorGraderPolicy,
        EvalExecutionPolicy,
        EvalMetricPolicy,
        EvalPolicy,
        audit_skill_evals,
    )
    from agents_governance.skill_metadata import (
        InterfaceMetadata,
        SkillMetadata,
        ToolDependency,
        validate,
    )
    from agents_governance.typings import AgentsGovernanceTypes, t
    from agents_governance.utilities import AgentsGovernanceUtilities, u


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "APPROVAL_NAMESPACES": ".approvals",
    "BUNDLE_SCHEMA_VERSION": ".bundle",
    "CAPSULE_MARKER": ".capsule",
    "CATALOG_PATHS": ".catalog_paths",
    "CATALOG_PREFIX": ".catalog_paths",
    "NON_PORTABLE_PROJECT_REFERENCE": ".catalog",
    "OPCODE_MARKER": ".capsule",
    "PRELUDE_END": ".law_surface",
    "PRELUDE_START": ".law_surface",
    "AgentProfile": ".agent_profiles",
    "AgentsGovernanceConstants": ".constants",
    "AgentsGovernanceModels": ".models",
    "AgentsGovernanceProtocols": ".protocols",
    "AgentsGovernanceTypes": ".typings",
    "AgentsGovernanceUtilities": ".utilities",
    "ApprovedArtifact": ".approvals",
    "AstGrepPort": ".cli_api_boundary",
    "BoundaryConfig": ".cli_api_boundary",
    "BoundaryFinding": ".cli_api_boundary",
    "Capsule": ".capsule",
    "Catalog": ".catalog",
    "CatalogResource": ".resources",
    "CommandRoute": ".commands",
    "CommandSpec": ".commands",
    "CoordinationPolicy": ".governance_config",
    "DeliveryContract": ".delivery",
    "DeliverySnapshot": ".delivery",
    "EvalBehaviorGraderPolicy": ".skill_evals",
    "EvalExecutionPolicy": ".skill_evals",
    "EvalMetricPolicy": ".skill_evals",
    "EvalPolicy": ".skill_evals",
    "GatePolicy": ".governance_config",
    "GovernanceBundle": ".bundle",
    "GovernanceConfig": ".governance_config",
    "InterfaceMetadata": ".skill_metadata",
    "LawSurface": ".law_surface",
    "RawMatch": ".cli_api_boundary",
    "RuleActivation": ".rules",
    "RuleDistribution": ".rules",
    "RuleScope": ".cli_api_boundary",
    "RuleSpec": ".rules",
    "SkillCategory": ".catalog",
    "SkillMetadata": ".skill_metadata",
    "SkillRecord": ".catalog",
    "SubprocessAstGrep": ".cli_api_boundary",
    "ToolDependency": ".skill_metadata",
    "__version__": ".provenance",
    "approval_tags": ".approvals",
    "audit_agent_profiles": ".agent_profiles",
    "audit_command_specs": ".commands",
    "audit_delivery": ".delivery",
    "audit_governance_config": ".governance_config",
    "audit_precedence": ".approvals",
    "audit_rule_specs": ".rules",
    "audit_skill_evals": ".skill_evals",
    "c": ".constants",
    "cast_mapping": ".frontmatter",
    "catalog_resources": ".resources",
    "checked_git": "._git",
    "core_tags": ".approvals",
    "d": "flext_core",
    "detect_duplicate_key": ".frontmatter",
    "e": "flext_core",
    "h": "flext_core",
    "load_governance_config": ".governance_config",
    "local_reference_targets": ".markdown_references",
    "m": ".models",
    "p": ".protocols",
    "parse_frontmatter": ".frontmatter",
    "prompt_defense_body": ".rules",
    "published_sha": ".provenance",
    "r": "flext_core",
    "read_git": "._git",
    "render_capsule": ".capsule",
    "require_exact_fields": ".frontmatter",
    "resolve_approval_tags": ".approvals",
    "resolve_physical_reference": ".markdown_references",
    "resolve_reference": ".approvals",
    "resource_root": ".resources",
    "run_process": "._process",
    "s": "flext_core",
    "scan": ".cli_api_boundary",
    "source_root": ".provenance",
    "string_array": ".frontmatter",
    "supersedes_identity": ".approvals",
    "t": ".typings",
    "u": ".utilities",
    "validate": ".skill_metadata",
    "validate_decision_tag": ".approvals",
    "validate_effective_tag": ".approvals",
    "validate_supersedes_tag": ".approvals",
    "version": ".provenance",
    "x": "flext_core",
}
__all__ = (
    "APPROVAL_NAMESPACES",
    "BUNDLE_SCHEMA_VERSION",
    "CAPSULE_MARKER",
    "CATALOG_PATHS",
    "CATALOG_PREFIX",
    "NON_PORTABLE_PROJECT_REFERENCE",
    "OPCODE_MARKER",
    "PRELUDE_END",
    "PRELUDE_START",
    "AgentProfile",
    "AgentsGovernanceConstants",
    "AgentsGovernanceModels",
    "AgentsGovernanceProtocols",
    "AgentsGovernanceTypes",
    "AgentsGovernanceUtilities",
    "ApprovedArtifact",
    "AstGrepPort",
    "BoundaryConfig",
    "BoundaryFinding",
    "Capsule",
    "Catalog",
    "CatalogResource",
    "CommandRoute",
    "CommandSpec",
    "CoordinationPolicy",
    "DeliveryContract",
    "DeliverySnapshot",
    "EvalBehaviorGraderPolicy",
    "EvalExecutionPolicy",
    "EvalMetricPolicy",
    "EvalPolicy",
    "GatePolicy",
    "GovernanceBundle",
    "GovernanceConfig",
    "InterfaceMetadata",
    "LawSurface",
    "RawMatch",
    "RuleActivation",
    "RuleDistribution",
    "RuleScope",
    "RuleSpec",
    "SkillCategory",
    "SkillMetadata",
    "SkillRecord",
    "SubprocessAstGrep",
    "ToolDependency",
    "__version__",
    "approval_tags",
    "audit_agent_profiles",
    "audit_command_specs",
    "audit_delivery",
    "audit_governance_config",
    "audit_precedence",
    "audit_rule_specs",
    "audit_skill_evals",
    "c",
    "cast_mapping",
    "catalog_resources",
    "checked_git",
    "core_tags",
    "d",
    "detect_duplicate_key",
    "e",
    "h",
    "load_governance_config",
    "local_reference_targets",
    "m",
    "p",
    "parse_frontmatter",
    "prompt_defense_body",
    "published_sha",
    "r",
    "read_git",
    "render_capsule",
    "require_exact_fields",
    "resolve_approval_tags",
    "resolve_physical_reference",
    "resolve_reference",
    "resource_root",
    "run_process",
    "s",
    "scan",
    "source_root",
    "string_array",
    "supersedes_identity",
    "t",
    "u",
    "validate",
    "validate_decision_tag",
    "validate_effective_tag",
    "validate_supersedes_tag",
    "version",
    "x",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
