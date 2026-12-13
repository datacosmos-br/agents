#!/usr/bin/env python3
# Copyright (c) 2026 Datacosmos (modifications). All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Quick validation script for skills - minimal version."""

import re
import sys
from pathlib import Path

_EXPECTED_ARGC = 2


def _name_error(frontmatter: str) -> str | None:
    # Extract name for validation
    name_match = re.search(r"name:\s*(.+)", frontmatter)
    if name_match:
        name = name_match.group(1).strip()
        # Check naming convention (hyphen-case: lowercase with hyphens)
        if not re.match(r"^[a-z0-9-]+$", name):
            return (
                f"Name '{name}' should be hyphen-case "
                "(lowercase letters, digits, and hyphens only)"
            )
        if name.startswith("-") or name.endswith("-") or "--" in name:
            return (
                f"Name '{name}' cannot start/end with hyphen "
                "or contain consecutive hyphens"
            )

    return None


def _validate_fields(frontmatter: str) -> tuple[bool, str]:
    if "name:" not in frontmatter:
        return False, "Missing 'name' in frontmatter"
    if "description:" not in frontmatter:
        return False, "Missing 'description' in frontmatter"
    error = _name_error(frontmatter)
    if error is not None:
        return False, error
    # Extract and validate description
    desc_match = re.search(r"description:\s*(.+)", frontmatter)
    if desc_match:
        description = desc_match.group(1).strip()
        # Check for angle brackets
        if "<" in description or ">" in description:
            return False, "Description cannot contain angle brackets (< or >)"

    return True, "Skill is valid!"


def validate_skill(skill_path: str | Path) -> tuple[bool, str]:
    """Check the skill file and its required frontmatter.

    Returns:
        A verdict and the first diagnostic for the caller.

    """
    skill_path = Path(skill_path)

    # Check SKILL.md exists
    skill_md = skill_path / "SKILL.md"
    if not skill_md.exists():
        return False, "SKILL.md not found"

    # Read and validate frontmatter
    content = skill_md.read_text()
    if not content.startswith("---"):
        return False, "No YAML frontmatter found"

    # Extract frontmatter
    match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
    if not match:
        return False, "Invalid frontmatter format"

    return _validate_fields(match.group(1))


if __name__ == "__main__":
    if len(sys.argv) != _EXPECTED_ARGC:
        sys.exit(1)

    valid, message = validate_skill(sys.argv[1])
    sys.exit(0 if valid else 1)
