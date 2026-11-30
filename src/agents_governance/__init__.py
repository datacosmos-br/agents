"""Provider-neutral governance records for AI Hub consumers."""

from .agent_profiles import AgentProfile
from .bundle import BUNDLE_SCHEMA_VERSION, GovernanceBundle
from .capsule import CAPSULE_MARKER, OPCODE_MARKER, Capsule, render_capsule
from .catalog import SkillCategory, SkillRecord
from .commands import CommandRoute, CommandSpec
from .governance_config import GovernanceConfig
from .law_surface import LawSurface
from .provenance import published_sha
from .provenance import version as _distribution_version
from .resources import CatalogResource, catalog_resources
from .rules import RuleActivation, RuleDistribution, RuleSpec
from .skill_evals import (
    EvalBehaviorGraderPolicy,
    EvalExecutionPolicy,
    EvalMetricPolicy,
    EvalPolicy,
)
from .skill_metadata import InterfaceMetadata, SkillMetadata, ToolDependency

__version__ = _distribution_version()
__published_sha__ = published_sha()

__all__ = (
    "BUNDLE_SCHEMA_VERSION",
    "CAPSULE_MARKER",
    "OPCODE_MARKER",
    "AgentProfile",
    "Capsule",
    "CatalogResource",
    "CommandRoute",
    "CommandSpec",
    "EvalBehaviorGraderPolicy",
    "EvalExecutionPolicy",
    "EvalMetricPolicy",
    "EvalPolicy",
    "GovernanceBundle",
    "GovernanceConfig",
    "InterfaceMetadata",
    "LawSurface",
    "RuleActivation",
    "RuleDistribution",
    "RuleSpec",
    "SkillCategory",
    "SkillMetadata",
    "SkillRecord",
    "ToolDependency",
    "__published_sha__",
    "__version__",
    "catalog_resources",
    "published_sha",
    "render_capsule",
)
