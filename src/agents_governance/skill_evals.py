# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Validate provider-neutral skill evaluation resources."""

from __future__ import annotations

import math
import stat
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import yaml
from yaml.nodes import MappingNode

from agents_governance.catalog import SkillRecord
from agents_governance.frontmatter import (
    cast_mapping,
    detect_duplicate_key,
    require_exact_fields,
    string_array,
)
from agents_governance.resources import CatalogResource, catalog_members, source_text

_EVAL_FIELDS = frozenset({"description", "prompt", "version"})
_REQUIRED_EVAL_FIELDS = frozenset({"description", "prompt"})
_DEFAULT_FIELDS = frozenset({
    "behavior_grader",
    "default_suite_version",
    "execution",
    "metric",
    "tasks",
    "version",
    "waza_schema_version",
})
_EXECUTION_FIELDS = frozenset({
    "fail_fast",
    "parallel",
    "retry_attempts",
    "timeout_seconds",
    "trials_per_task",
})
_GRADER_FIELDS = frozenset({"config", "name", "type"})
_INPUT_FIELDS = frozenset({"files", "prompt"})
_INPUT_FILE_FIELDS = frozenset({"path"})
_METRIC_FIELDS = frozenset({"description", "name", "threshold", "weight"})
_EXPECTED_FIELDS = frozenset({"output_contains", "output_not_contains"})
_TASK_FIELDS = frozenset({"description", "expected", "id", "inputs", "name", "tags"})
_VERSION_FIELDS = 2
_MAX_TIMEOUT_SECONDS = 60
_TASK_ROLES = {
    "fail_closed": "tasks/edge-case.yaml",
    "happy_path": "tasks/basic-usage.yaml",
    "non_trigger": "tasks/should-not-trigger.yaml",
}


@dataclass(frozen=True)
class EvalExecutionPolicy:
    """Canonical execution policy for every semantic suite."""

    trials_per_task: int
    timeout_seconds: int
    parallel: bool
    retry_attempts: int
    fail_fast: bool


@dataclass(frozen=True)
class EvalMetricPolicy:
    """Canonical strict metric projected into every Waza suite."""

    name: str
    weight: float
    threshold: float
    description: str


@dataclass(frozen=True)
class EvalBehaviorGraderPolicy:
    """Canonical bounded-execution grader projected into every Waza suite."""

    type: str
    name: str
    max_duration_ms: int


@dataclass(frozen=True)
class EvalPolicy:
    """One immutable owner for shared semantic evaluation policy."""

    version: int
    default_suite_version: str
    waza_schema_version: str
    execution: EvalExecutionPolicy
    metric: EvalMetricPolicy
    behavior_grader: EvalBehaviorGraderPolicy
    tasks: tuple[tuple[str, str], ...]

    @property
    def task_glob(self) -> str:
        """Derive Waza's glob from the canonical task paths."""
        paths = tuple(Path(path) for _, path in self.tasks)
        return (paths[0].parent / f"*{paths[0].suffix}").as_posix()

    @property
    def task_suffix(self) -> str:
        """The file extension shared by all validated tasks."""
        return Path(self.tasks[0][1]).suffix


def _trimmed_text(value: object, context: str) -> str:
    if not isinstance(value, str) or not value or value != value.strip():
        msg = f"{context} must be non-empty trimmed text"
        raise TypeError(msg)
    return value


def _nonempty_text(value: object, context: str) -> str:
    if not isinstance(value, str) or not value.strip():
        msg = f"{context} must be non-empty text"
        raise TypeError(msg)
    return value


def _mapping(
    path: Path, captured: Mapping[Path, CatalogResource] | None = None
) -> dict[str, object]:
    if path.is_symlink() or not path.is_file():
        msg = f"evaluation resource must be a physical file: {path}"
        raise ValueError(msg)
    source = source_text(path, captured)
    # One parse, through LibYAML. The node carries the duplicate-key evidence and
    # the document is constructed from that same node: composing with the
    # pure-Python loader and then calling ``safe_load`` parsed every evaluation
    # file twice with the slowest available parser, which is what made loading
    # the governance bundle take ~15s in every consumer process.
    loader = yaml.CSafeLoader(source)
    try:
        node = loader.get_single_node()
        if not isinstance(node, MappingNode):
            msg = f"evaluation resource must be a mapping: {path}"
            raise TypeError(msg)
        duplicate = detect_duplicate_key(node)
        if duplicate is not None:
            msg = f"{path}: evaluation key is duplicated: {duplicate}"
            raise ValueError(msg)
        loaded = loader.construct_document(node)
    finally:
        loader.dispose()
    return cast_mapping(loaded, str(path))


def _physical_tree(directory: Path) -> None:
    if directory.is_symlink() or not directory.is_dir():
        msg = f"evaluation suite must be a physical directory: {directory}"
        raise ValueError(msg)
    for path in catalog_members(directory):
        metadata = path.lstat()
        if stat.S_ISLNK(metadata.st_mode):
            msg = f"evaluation resource must be physical: {path}"
            raise ValueError(msg)
        if not stat.S_ISDIR(metadata.st_mode) and not stat.S_ISREG(metadata.st_mode):
            msg = f"unsupported evaluation resource type: {path}"
            raise ValueError(msg)


def _task_files(
    suite: Path, declared: tuple[tuple[str, str], ...]
) -> tuple[tuple[Path, str], ...]:
    task_root = suite / "tasks"
    if task_root.is_symlink() or not task_root.is_dir():
        msg = f"evaluation task root must be physical: {task_root}"
        raise ValueError(msg)
    task_files = tuple(sorted(task_root.iterdir()))
    expected = {Path(relative).name for _, relative in declared}
    if {path.name for path in task_files} != expected:
        msg = f"{task_root}: tasks must be exactly {sorted(expected)}"
        raise ValueError(msg)
    for path in task_files:
        if path.is_symlink() or not path.is_file() or path.suffix != ".yaml":
            msg = f"evaluation tasks support only physical YAML: {path}"
            raise ValueError(msg)
    return tuple((suite / relative, role) for role, relative in declared)


def _audit_inputs(path: Path, value: object, role: str, fixtures: set[Path]) -> str:
    inputs = cast_mapping(value, f"{path}: inputs")
    fields = frozenset(inputs)
    if "prompt" not in fields or not fields <= _INPUT_FIELDS:
        msg = f"{path}: inputs supports only prompt and optional files"
        raise ValueError(msg)
    prompt = _nonempty_text(inputs["prompt"], f"{path}: inputs.prompt")
    raw_files = inputs.get("files")
    if raw_files is None:
        if role == "happy_path":
            msg = f"{path}: happy_path requires inputs.files"
            raise ValueError(msg)
        return prompt
    if not isinstance(raw_files, list) or not raw_files:
        msg = f"{path}: inputs.files must be a non-empty array"
        raise TypeError(msg)
    fixture_root = path.parent.parent / "fixtures"
    for index, raw_file in enumerate(raw_files):
        context = f"{path}: inputs.files[{index}]"
        record = cast_mapping(raw_file, context)
        require_exact_fields(record, _INPUT_FILE_FIELDS, context)
        relative = Path(_trimmed_text(record["path"], f"{context}.path"))
        if relative.is_absolute():
            msg = f"{context}.path must be relative to fixtures"
            raise ValueError(msg)
        resolved = (fixture_root / relative).resolve(strict=True)
        owner = fixture_root.resolve(strict=True)
        if (
            not resolved.is_relative_to(owner)
            or resolved.is_symlink()
            or not resolved.is_file()
        ):
            msg = f"{context}.path must resolve to a physical fixture"
            raise ValueError(msg)
        fixtures.add(resolved)
    return prompt


def _audit_expected(path: Path, value: object, role: str) -> None:
    expected = cast_mapping(value, f"{path}: expected")
    fields = frozenset(expected)
    if not fields or not fields <= _EXPECTED_FIELDS:
        msg = f"{path}: expected contains unsupported or no assertions"
        raise ValueError(msg)
    if role in {"happy_path", "fail_closed"} and "output_contains" not in fields:
        msg = f"{path}: {role} requires output_contains"
        raise ValueError(msg)
    if role in {"fail_closed", "non_trigger"} and "output_not_contains" not in fields:
        msg = f"{path}: {role} requires output_not_contains"
        raise ValueError(msg)
    for field in sorted(fields):
        string_array(expected[field], f"{path}: expected.{field}")


@dataclass
class _SeenTasks:
    identifiers: set[str]
    prompts: set[str]


def _audit_task(
    path: Path,
    role: str,
    seen: _SeenTasks,
    fixtures: set[Path],
    captured: Mapping[Path, CatalogResource] | None = None,
) -> None:
    task = _mapping(path, captured)
    require_exact_fields(task, _TASK_FIELDS, str(path))
    identifier = _trimmed_text(task["id"], f"{path}: id")
    if identifier in seen.identifiers:
        msg = f"evaluation task id is duplicated: {identifier}"
        raise ValueError(msg)
    seen.identifiers.add(identifier)
    for field in ("name", "description"):
        _trimmed_text(task[field], f"{path}: {field}")
    string_array(task["tags"], f"{path}: tags")
    prompt = _audit_inputs(path, task["inputs"], role, fixtures)
    if prompt in seen.prompts:
        msg = f"{path}: evaluation prompt is duplicated"
        raise ValueError(msg)
    seen.prompts.add(prompt)
    _audit_expected(path, task["expected"], role)


def _suite_version(value: object, context: str) -> str:
    version = _trimmed_text(value, context)
    parts = version.split(".")
    if (
        len(parts) != _VERSION_FIELDS
        or not all(part.isdigit() for part in parts)
        or int(parts[0]) < 1
    ):
        msg = f"{context} must be a positive major.minor value"
        raise ValueError(msg)
    return version


def _execution_timeout(path: Path, defaults: Mapping[str, object]) -> int:
    execution = cast_mapping(defaults["execution"], f"{path}: execution")
    require_exact_fields(execution, _EXECUTION_FIELDS, f"{path}: execution")
    if execution["trials_per_task"] != 1:
        msg = f"{path}: trials_per_task must equal 1"
        raise ValueError(msg)
    timeout_seconds = execution["timeout_seconds"]
    if (
        type(timeout_seconds) is not int
        or not 0 < timeout_seconds <= _MAX_TIMEOUT_SECONDS
    ):
        msg = f"{path}: timeout_seconds must be in 1..{_MAX_TIMEOUT_SECONDS}"
        raise ValueError(msg)
    if execution["retry_attempts"] != 0:
        msg = f"{path}: retry_attempts must equal 0"
        raise ValueError(msg)
    if execution["parallel"] is not False or execution["fail_fast"] is not True:
        msg = f"{path}: execution must be serial and fail fast"
        raise ValueError(msg)
    return timeout_seconds


def _metric_description(path: Path, defaults: Mapping[str, object]) -> str:
    metric = cast_mapping(defaults["metric"], f"{path}: metric")
    require_exact_fields(metric, _METRIC_FIELDS, f"{path}: metric")
    if metric["name"] != "behavior_quality":
        msg = f"{path}: metric must equal behavior_quality"
        raise ValueError(msg)
    for field in ("weight", "threshold"):
        value = metric[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            msg = f"{path}: metric {field} must be numeric"
            raise TypeError(msg)
        if not math.isclose(value, 1.0, rel_tol=0.0, abs_tol=0.0):
            msg = f"{path}: metric weight and threshold must equal 1.0"
            raise ValueError(msg)
    return _trimmed_text(metric["description"], f"{path}: metric.description")


def _audit_defaults(
    path: Path, captured: Mapping[Path, CatalogResource] | None = None
) -> EvalPolicy:
    defaults = _mapping(path, captured)
    require_exact_fields(defaults, _DEFAULT_FIELDS, str(path))
    if defaults["version"] != 1:
        msg = f"{path}: version must equal 1"
        raise ValueError(msg)
    default_version = _suite_version(
        defaults["default_suite_version"], f"{path}: default_suite_version"
    )
    waza_schema_version = _trimmed_text(
        defaults["waza_schema_version"], f"{path}: waza_schema_version"
    )
    if waza_schema_version != "1.2":
        msg = f"{path}: waza_schema_version must equal 1.2"
        raise ValueError(msg)
    timeout_seconds = _execution_timeout(path, defaults)
    metric_description = _metric_description(path, defaults)
    behavior = cast_mapping(defaults["behavior_grader"], f"{path}: behavior_grader")
    require_exact_fields(behavior, _GRADER_FIELDS, f"{path}: behavior_grader")
    if behavior["type"] != "behavior" or behavior["name"] != "bounded_execution":
        msg = f"{path}: behavior_grader must be bounded_execution"
        raise ValueError(msg)
    behavior_config = cast_mapping(
        behavior["config"], f"{path}: behavior_grader.config"
    )
    require_exact_fields(
        behavior_config,
        frozenset({"max_duration_ms"}),
        f"{path}: behavior_grader.config",
    )
    duration = behavior_config["max_duration_ms"]
    if type(duration) is not int or duration <= 0 or duration >= timeout_seconds * 1000:
        msg = f"{path}: max_duration_ms must be positive and below timeout"
        raise ValueError(msg)
    tasks = cast_mapping(defaults["tasks"], f"{path}: tasks")
    require_exact_fields(tasks, frozenset(_TASK_ROLES), f"{path}: tasks")
    parsed_tasks = tuple(
        (role, _trimmed_text(tasks[role], f"{path}: tasks.{role}"))
        for role in sorted(_TASK_ROLES)
    )
    if dict(parsed_tasks) != _TASK_ROLES:
        msg = f"{path}: task role paths are not canonical"
        raise ValueError(msg)
    paths = tuple(Path(relative) for _, relative in parsed_tasks)
    if (
        len({item.parent for item in paths}) != 1
        or len({item.suffix for item in paths}) != 1
    ):
        msg = f"{path}: task paths require one directory and suffix"
        raise ValueError(msg)
    return EvalPolicy(
        version=1,
        default_suite_version=default_version,
        waza_schema_version=waza_schema_version,
        execution=EvalExecutionPolicy(
            trials_per_task=1,
            timeout_seconds=timeout_seconds,
            parallel=False,
            retry_attempts=0,
            fail_fast=True,
        ),
        metric=EvalMetricPolicy(
            name="behavior_quality",
            weight=1.0,
            threshold=1.0,
            description=metric_description,
        ),
        behavior_grader=EvalBehaviorGraderPolicy(
            type="behavior",
            name="bounded_execution",
            max_duration_ms=duration,
        ),
        tasks=parsed_tasks,
    )


def _audit_suite(
    suite: Path,
    seen: _SeenTasks,
    policy: EvalPolicy,
    captured: Mapping[Path, CatalogResource] | None = None,
) -> None:
    _physical_tree(suite)
    children = {path.name for path in suite.iterdir()}
    if not {"suite.yaml", "tasks"} <= children or not children <= {
        "fixtures",
        "suite.yaml",
        "tasks",
    }:
        msg = f"{suite}: unsupported or missing suite resources"
        raise ValueError(msg)
    source = suite / "suite.yaml"
    evaluation = _mapping(source, captured)
    fields = frozenset(evaluation)
    if not fields >= _REQUIRED_EVAL_FIELDS or not fields <= _EVAL_FIELDS:
        msg = f"{source}: fields must be description, prompt, and optional version"
        raise ValueError(msg)
    _trimmed_text(evaluation["description"], f"{source}: description")
    _nonempty_text(evaluation["prompt"], f"{source}: prompt")
    version = _suite_version(
        evaluation.get("version", policy.default_suite_version), f"{source}: version"
    )
    if "version" in evaluation and version == policy.default_suite_version:
        msg = f"{source}: default version must be omitted"
        raise ValueError(msg)
    fixtures: set[Path] = set()
    for task, role in _task_files(suite, policy.tasks):
        _audit_task(task, role, seen, fixtures, captured)
    fixture_root = suite / "fixtures"
    physical_fixtures = (
        {
            path.resolve(strict=True)
            for path in catalog_members(fixture_root)
            if path.is_file()
        }
        if fixture_root.exists()
        else set()
    )
    if fixtures != physical_fixtures:
        msg = f"{suite}: fixtures must exactly equal referenced files"
        raise ValueError(msg)


def audit_skill_evals(
    root: Path,
    skills: tuple[SkillRecord, ...],
    *,
    captured: Mapping[Path, CatalogResource] | None = None,
) -> EvalPolicy:
    """Require one complete physical semantic evaluation suite per skill.

    Task and policy parsers propagate ``TypeError`` for mistyped values.

    Returns:
        The evaluation policy shared by the validated suites.

    Raises:
        ValueError: A policy, suite, task or fixture violates its contract.

    """
    repository = root.resolve(strict=True)
    policy = _audit_defaults(repository / "config" / "evals.json", captured)
    eval_root = repository / "evals"
    if eval_root.is_symlink() or not eval_root.is_dir():
        msg = f"skill evaluation root must be physical: {eval_root}"
        raise ValueError(msg)
    entries = tuple(sorted(eval_root.iterdir(), key=lambda path: path.name))
    if any(path.is_symlink() or not path.is_dir() for path in entries):
        msg = f"skill evaluation root supports only physical directories: {eval_root}"
        raise ValueError(msg)
    skill_names = {skill.name for skill in skills}
    suites = tuple(
        path
        for path in entries
        if path.name in skill_names
        or any(
            member.is_symlink() or not member.is_dir()
            for member in catalog_members(path)
        )
    )
    suite_names = {path.name for path in suites}
    if suite_names != skill_names:
        msg = (
            "skill evaluation suites must exactly equal the skill inventory"
            f": missing={sorted(skill_names - suite_names)}, "
            f"orphaned={sorted(suite_names - skill_names)}"
        )
        raise ValueError(msg)
    seen = _SeenTasks(set(), set())
    for suite in suites:
        _audit_suite(suite, seen, policy, captured)
    return policy


__all__ = (
    "EvalBehaviorGraderPolicy",
    "EvalExecutionPolicy",
    "EvalMetricPolicy",
    "EvalPolicy",
    "audit_skill_evals",
)
