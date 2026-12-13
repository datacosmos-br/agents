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


def validate_skill(skill_path: str | Path) -> tuple[bool, str]:
    """Check the skill file and its required frontmatter.

    Returns:
        A verdict for the file and description checks. The catalog propagates
        header errors to the caller with their original type and traceback.

    """
    directory = Path(skill_path).absolute()
    skill_md = directory / "SKILL.md"
    if not skill_md.is_file():
        return False, "SKILL.md not found"
    if directory.is_symlink() or skill_md.is_symlink():
        return False, "The skill and SKILL.md must be physical"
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
