#!/usr/bin/env python3
# Copyright (c) 2026 Datacosmos (modifications). All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Quick validation script for skills - minimal version."""

import sys
from pathlib import Path

from flext_core import u
from yaml import YAMLError

from agents_governance import Catalog

_EXPECTED_ARGC = 2


def physical_directory(path: str | Path) -> Path:
    """Normalize an authoring path without following links.

    Returns:
        An absolute directory path that may still need to be created.

    Raises:
        ValueError: A path component is a symlink.

    """
    absolute = Path(path).absolute()
    cursor = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        cursor = cursor.parent if part == ".." else cursor / part
        if cursor.is_symlink():
            msg = f"Skill path traverses symlink: {cursor}"
            raise ValueError(msg)
    return cursor.resolve()


def validate_skill(skill_path: str | Path) -> tuple[bool, str]:
    """Check the skill file and its required frontmatter.

    Returns:
        A verdict for the file and description checks. The catalog propagates
        header errors to the caller with their original type and traceback.

    """
    directory = physical_directory(skill_path)
    skill_md = directory / "SKILL.md"
    if skill_md.is_symlink():
        return False, "SKILL.md must be physical"
    if not skill_md.is_file():
        return False, "SKILL.md not found"
    header = Catalog.read_skill_header(skill_md)
    description = str(header["description"])
    if "<" in description or ">" in description:
        return False, "Description cannot contain angle brackets (< or >)"
    return True, "Skill is valid!"


if __name__ == "__main__":
    if len(sys.argv) != _EXPECTED_ARGC:
        u.fatal("Usage: quick_validate.py <skill-directory>")
        sys.exit(1)

    try:
        valid, message = validate_skill(sys.argv[1])
    except (OSError, TypeError, ValueError, YAMLError) as error:
        u.fatal(str(error))
        sys.exit(1)
    if not valid:
        u.fatal(message)
        sys.exit(1)
