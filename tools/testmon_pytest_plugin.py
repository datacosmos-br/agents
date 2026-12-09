"""Emit strict test accounting for the canonical root test verbs."""

# Copyright 2026 Datacosmos.

from __future__ import annotations

import faulthandler
import json
import os
import sys
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from time import monotonic
from typing import Protocol, cast

import pytest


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


_TESTMON_PLUGINS = ("TestmonCollect", "TestmonSelect")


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
    _stack_descriptor: int | None = field(default=None, init=False)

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

    def pytest_runtest_logstart(self, nodeid: str) -> None:
        self._progress("start", nodeid)

    def pytest_deselected(self, items: Sequence[object]) -> None:
        for item in items:
            if isinstance(item, pytest.Item):
                self.deselected.add(item.nodeid)
            elif self.mode == "incremental":
                self.placeholders += 1
            else:
                raise TypeError(f"deselected entry is not a pytest item: {item!r}")

    def _close_finalization_stack(self) -> None:
        descriptor = self._stack_descriptor
        if descriptor is None:
            return
        primary = sys.exception()
        try:
            faulthandler.cancel_dump_traceback_later()
            os.close(descriptor)
            self._stack_descriptor = None
            self._progress("finalization_stack", state="cancelled")
        except BaseException as diagnostic_failure:
            if primary is None:
                raise
            primary.add_note(
                "finalization stack cleanup failed: "
                f"{type(diagnostic_failure).__name__}"
            )

    def _arm_finalization_stack(self, nodeid: str) -> None:
        if self.progress is None or self._stack_descriptor is not None:
            return
        timeout = cast(float | str, self.config.getini("faulthandler_timeout"))
        if float(timeout) != 0:
            self._progress(
                "finalization_stack",
                nodeid,
                state="unavailable:pytest_faulthandler_timeout",
            )
            return
        self._stack_descriptor = os.open(
            f"{self.progress}.stacks.txt",
            os.O_WRONLY | os.O_CREAT | os.O_EXCL,
            0o600,
        )
        self.config.add_cleanup(self._close_finalization_stack)
        faulthandler.dump_traceback_later(
            2.0, repeat=True, file=self._stack_descriptor, exit=False
        )
        self._progress("finalization_stack", nodeid, state="armed", interval_s=2.0)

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
        if (
            report.when == "teardown"
            and self.progress is not None
            and self._ordinals[report.nodeid] == len(self._ordinals)
        ):
            self._arm_finalization_stack(report.nodeid)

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
