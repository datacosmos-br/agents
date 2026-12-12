"""Hatch build hook: ship the governance catalog with the built artifacts.

Declared as ``hatch_build_hook_path`` in ``config/codegen.yaml``. A release
wheel bundles each catalog path under ``CATALOG_PREFIX``; the sdist carries the
same paths at their repository location so the wheel built from it is
identical. An editable install keeps reading the source checkout
(``resources.resource_root``), so nothing is force-included there.

Dependency-free by contract: Hatchling loads this module inside its build
environment, where the package itself is not installed. The hook class is
created there, so the package never imports Hatchling.

Copyright (c) 2026 Datacosmos. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from importlib import import_module, util
from pathlib import Path
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from collections.abc import MutableMapping
    from types import ModuleType

_DECLARATION = Path("src/agents_governance/catalog_paths.py")
_HOOK_INTERFACE = "hatchling.builders.hooks.plugin.interface"


class _HookInstance(Protocol):
    """Hatch attributes the hook reads."""

    root: str
    target_name: str


def _declaration(root: Path) -> ModuleType:
    """Load the catalog declaration from its source file.

    Returns:
        The executed declaration module.

    Raises:
        ImportError: If the declaration cannot be loaded.

    """
    path = root / _DECLARATION
    spec = util.spec_from_file_location("_agents_governance_catalog_paths", path)
    if spec is None or spec.loader is None:
        message = f"cannot load the catalog declaration: {path}"
        raise ImportError(message)
    module = util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def catalog_inclusions(root: Path, target_name: str) -> dict[str, str]:
    """Return the source-to-artifact mapping of the catalog for one target.

    Returns:
        Absolute source paths mapped to their artifact-relative destinations.

    Raises:
        ValueError: If the target is neither a wheel nor an sdist.

    """
    declaration = _declaration(root)
    match target_name:
        case "wheel":
            prefix = f"{declaration.CATALOG_PREFIX}/"
        case "sdist":
            prefix = ""
        case _:
            message = f"unsupported Hatch target for the catalog: {target_name}"
            raise ValueError(message)
    return {
        str(root / relative): f"{prefix}{relative}"
        for relative in declaration.CATALOG_PATHS
    }


def _initialize(
    hook: _HookInstance,
    version: str,
    build_data: MutableMapping[str, MutableMapping[str, str]],
) -> None:
    """Add the catalog to Hatch's force-include mapping for a standard build."""
    if version == "editable":
        return
    build_data["force_include"].update(
        catalog_inclusions(Path(hook.root), hook.target_name)
    )


def get_build_hook() -> type[object]:
    """Create the hook class inside Hatch's build environment.

    Returns:
        The build hook class.

    Raises:
        TypeError: If Hatch's BuildHookInterface is not a class.

    """
    interface = import_module(_HOOK_INTERFACE).BuildHookInterface
    if not isinstance(interface, type):
        message = "Hatch BuildHookInterface is not a class"
        raise TypeError(message)
    return type("CatalogBuildHook", (interface,), {"initialize": _initialize})
