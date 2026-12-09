"""Emit strict test accounting for the canonical root test verbs."""

# Copyright 2026 Datacosmos.

from __future__ import annotations

import cProfile
import hashlib
import json
import os
import pstats
import stat
import sys
import tempfile
from collections.abc import Generator, Sequence
from dataclasses import dataclass, field
from io import StringIO
from pathlib import Path
from time import monotonic, process_time
from types import MethodType
from typing import TYPE_CHECKING, Protocol, cast

import pytest

if TYPE_CHECKING:
    from coverage import Coverage


class TestmonSettings(Protocol):
    """Settings surfaced by the active pytest-testmon plugin."""

    collect: bool
    select: bool
    tmnet: bool


class TestmonPytestConfig(Protocol):
    """Typed pytest extension installed by pytest-testmon."""

    testmon_config: TestmonSettings


class TestmonSelectPlugin(Protocol):
    """Selection evidence surfaced by pytest-testmon."""

    deselected_tests: list[str]


class WarningMessage(Protocol):
    """Warning record supplied by pytest's public hook."""

    message: Warning
    category: type[Warning]
    filename: str
    lineno: int


_PROFILE_TEST = (
    "tests/test_governance_bundle.py::"
    "test_skill_description_activation_is_enforced_by_public_loading"
)

_TESTMON_PLUGINS = ("TestmonCollect", "TestmonSelect")
_RUNTIME_MODULES = (
    "testmon.pytest_testmon",
    "testmon.testmon_core",
    "coverage.control",
    "coverage.collector",
    "coverage.tracer",
    "coverage.pytracer",
)


def _runtime_module(name: str) -> dict[str, str]:
    identity = {"module": name}
    module = sys.modules.get(name)
    if module is None:
        return {**identity, "state": "not_loaded"}
    filename: object = vars(module).get("__file__")
    if not isinstance(filename, str):
        return {**identity, "state": "no_file"}
    identity["path"] = filename
    path = Path(filename)
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        try:
            if not stat.S_ISREG(os.fstat(descriptor).st_mode):
                return {**identity, "state": "not_regular"}
            with os.fdopen(descriptor, "rb", closefd=False) as content:
                digest = hashlib.file_digest(content, "sha256").hexdigest()
        finally:
            os.close(descriptor)
    except OSError as error:
        identity.update(state="read_error", error=type(error).__name__)
    else:
        identity.update(state="regular", sha256=digest)
    return identity


def account_testmon_deselection(names: Sequence[str], placeholders: int) -> set[str]:
    """Return testmon's deselected names, proving they cover every placeholder.

    testmon emits one anonymous placeholder per collected item whose node id is in
    ``deselected_tests``, so more placeholders than names means lost accounting.
    """

    if placeholders > len(names):
        raise RuntimeError(
            f"testmon deselected {placeholders} items but named only {len(names)}"
        )
    return set(names)


@dataclass
class TestmonAuditPlugin:
    """Observe pytest/testmon without changing execution semantics.

    ``incremental`` (``make test``) requires active testmon collection and
    selection; ``full`` (``make test-full``) requires its plugin to be absent.
    """

    config: pytest.Config
    mode: str
    report: Path
    collected: set[str] = field(default_factory=set)
    executed: set[str] = field(default_factory=set)
    deselected: set[str] = field(default_factory=set)
    placeholders: int = 0
    warnings: int = 0
    skips: int = 0
    xfails: int = 0
    environment: str | None = None
    exec_id: int | None = None
    progress: Path | None = None
    _ordinals: dict[str, int] = field(default_factory=dict, init=False)
    _started: float = field(default_factory=monotonic, init=False)
    _cpu_started: float = field(default_factory=process_time, init=False)
    _runtime_reported: bool = field(default=False, init=False)
    _profile_attempted: bool = field(default=False, init=False)

    def validate(self) -> None:
        """Check plugin absence in full mode; inspect its fields only incrementally."""

        active = self.mode == "incremental"
        if active:
            tm_conf = cast(TestmonPytestConfig, self.config).testmon_config
            if not tm_conf.collect or not tm_conf.select or tm_conf.tmnet:
                raise pytest.UsageError(
                    f"testmon state is not canonical for {self.mode}: "
                    f"collect={tm_conf.collect} select={tm_conf.select} "
                    f"tmnet={tm_conf.tmnet}"
                )
        for plugin in _TESTMON_PLUGINS:
            if self.config.pluginmanager.hasplugin(plugin) is not active:
                raise pytest.UsageError(
                    f"testmon plugin {plugin} presence is not canonical for {self.mode}"
                )
        if active:
            if not hasattr(self.config, "testmon_data"):
                raise TypeError("testmon data is absent from the active pytest config")
            data: object = self.config.testmon_data
            if not hasattr(data, "exec_id") or not hasattr(data, "environment"):
                raise TypeError("testmon data does not expose its active environment")
            execution_id: object = data.exec_id
            environment: object = data.environment
            if type(execution_id) is not int or execution_id <= 0:
                raise TypeError("testmon exec_id must be a positive environment id")
            if type(environment) is not str or not environment:
                raise TypeError("testmon environment must be non-empty text")
            self.exec_id = execution_id
            self.environment = environment

    def _progress(
        self, event: str, nodeid: str | None = None, **fields: str | float
    ) -> None:
        if self.progress is None:
            return
        document: dict[str, object] = {
            "partial": True,
            "event": event,
            "elapsed_s": monotonic() - self._started,
            "process_cpu_s": process_time() - self._cpu_started,
            **fields,
        }
        if nodeid is not None:
            document.update(
                ordinal=self._ordinals[nodeid], test=nodeid.split("[", 1)[0]
            )
        with self.progress.open("a", encoding="utf-8") as output:
            json.dump(document, output, sort_keys=True)
            output.write("\n")

    def pytest_collection_finish(self, session: pytest.Session) -> None:
        self.collected = {item.nodeid for item in session.items}
        if self.progress is not None:
            self._ordinals = {
                item.nodeid: ordinal for ordinal, item in enumerate(session.items, 1)
            }
            self._progress(
                "selection",
                selected=len(session.items),
                deselected_items=len(self.deselected),
                placeholders=self.placeholders,
            )

    def _runtime(self) -> None:
        module = sys.modules.get("coverage")
        coverage_class: object = (
            None if module is None else vars(module).get("Coverage")
        )
        current = (
            cast("type[Coverage]", coverage_class).current()
            if coverage_class is not None
            else None
        )
        trace = sys.gettrace()
        trace_type = (
            type(trace.__self__) if isinstance(trace, MethodType) else type(trace)
        )
        self._progress(
            "coverage",
            coverage_current_present="true" if current is not None else "false",
            configured_core=(
                str(current.get_option("run:core"))
                if current is not None
                else "unavailable:no_current"
            ),
            configured_timid=(
                str(current.get_option("run:timid"))
                if current is not None
                else "unavailable:no_current"
            ),
            active_trace_type=(
                f"{trace_type.__module__}.{trace_type.__qualname__}"
                if trace is not None
                else "None"
            ),
        )
        for name in _RUNTIME_MODULES:
            self._progress("runtime_module", **_runtime_module(name))

    def pytest_runtest_logstart(self, nodeid: str) -> None:
        self._progress("start", nodeid)
        if self.progress is not None and not self._runtime_reported:
            self._runtime_reported = True
            self._runtime()

    @pytest.hookimpl(wrapper=True)
    def pytest_runtest_call(self, item: pytest.Item) -> Generator[None, object, object]:
        if (
            self.progress is None
            or self._profile_attempted
            or not isinstance(item, pytest.Function)
            or item.nodeid.split("[", 1)[0] != _PROFILE_TEST
            or not cast(tuple[str, bool], item.funcargs["skill_description_case"])[1]
        ):
            return (yield)
        self._profile_attempted = True
        if sys.monitoring.get_tool(sys.monitoring.PROFILER_ID) is not None:
            self._progress(
                "call_profile", item.nodeid, state="unavailable:profiler_in_use"
            )
            return (yield)
        profile = cProfile.Profile()
        profile.enable()
        try:
            return (yield)
        finally:
            primary = sys.exception()
            try:
                profile.disable()
                with StringIO() as summary:
                    stats = pstats.Stats(profile, stream=summary).sort_stats("cumtime")
                    summary.write("General: top 30 by cumulative time\n")
                    stats.print_stats(30)
                    summary.write("agents_governance: all matching functions\n")
                    stats.print_stats("agents_governance")
                    self._progress(
                        "call_profile",
                        item.nodeid,
                        state="captured",
                        table=summary.getvalue(),
                    )
            except BaseException as diagnostic_failure:
                if primary is None:
                    raise
                primary.add_note(
                    "test call profile capture failed: "
                    f"{type(diagnostic_failure).__name__}"
                )

    def pytest_deselected(self, items: Sequence[object]) -> None:
        for item in items:
            if isinstance(item, pytest.Item):
                self.deselected.add(item.nodeid)
            elif self.mode == "incremental":
                self.placeholders += 1
            else:
                raise TypeError(f"deselected entry is not a pytest item: {item!r}")

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        if report.when == "call":
            self.executed.add(report.nodeid)
        if report.skipped:
            self.skips += 1
        if hasattr(report, "wasxfail"):
            self.xfails += 1
        self._progress(
            "phase",
            report.nodeid,
            when=report.when,
            outcome=report.outcome,
            duration=report.duration,
        )

    def pytest_warning_recorded(
        self,
        warning_message: WarningMessage,
        when: str,
        nodeid: str,
        location: tuple[str, int, str] | None,
    ) -> None:
        del warning_message, when, nodeid, location
        self.warnings += 1

    @pytest.hookimpl(trylast=True)
    def pytest_sessionfinish(self) -> None:
        deselected = set(self.deselected)
        if self.mode == "incremental":
            plugin = self.config.pluginmanager.get_plugin("TestmonSelect")
            if plugin is None or not hasattr(plugin, "deselected_tests"):
                raise TypeError("TestmonSelect plugin has an unexpected type")
            deselected.update(
                account_testmon_deselection(
                    cast(TestmonSelectPlugin, plugin).deselected_tests,
                    self.placeholders,
                )
            )
        document = {
            "collected": sorted(self.collected),
            "executed": sorted(self.executed),
            "deselected": sorted(deselected),
            "warnings": self.warnings,
            "skips": self.skips,
            "xfails": self.xfails,
            "environment": self.environment,
            "exec_id": self.exec_id,
        }
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            prefix=".testmon-audit-",
            dir=self.report.parent,
            delete=False,
        ) as staged:
            json.dump(document, staged, sort_keys=True)
            staged.write("\n")
            staged.flush()
            os.fsync(staged.fileno())
            staged_path = Path(staged.name)
        staged_path.replace(self.report)


@pytest.hookimpl(trylast=True)
def pytest_configure(config: pytest.Config) -> None:
    """Wire one audit instance at pytest's executable composition edge."""

    mode = os.environ.get("TESTMON_MODE")
    if mode not in {"full", "incremental"}:
        raise ValueError("TESTMON_MODE must equal full or incremental")
    configured = os.environ.get("TESTMON_AUDIT_PATH")
    if configured is None:
        raise ValueError("TESTMON_AUDIT_PATH is required")
    report = Path(configured)
    if not report.is_absolute() or report.exists() or report.is_symlink():
        raise ValueError("TESTMON_AUDIT_PATH must be a new absolute path")
    plugin = TestmonAuditPlugin(config, mode, report)
    plugin.validate()
    configured_progress = os.environ.get("TESTMON_PROGRESS_PATH")
    if configured_progress is not None:
        progress = Path(configured_progress)
        reports = config.rootpath / ".reports"
        if (
            not progress.is_absolute()
            or ".." in progress.parts
            or reports not in progress.parents
        ):
            raise ValueError(
                "TESTMON_PROGRESS_PATH must be an absolute path within .reports"
            )
        for parent in progress.parents:
            if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
                raise ValueError("TESTMON_PROGRESS_PATH must have physical parents")
        progress.parent.mkdir(parents=True, exist_ok=True)
        with progress.open("x", encoding="utf-8"):
            pass
        plugin.progress = progress
    config.pluginmanager.register(plugin, "agents-testmon-audit")
