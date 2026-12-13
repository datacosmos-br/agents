#!/usr/bin/env python3
# Copyright (c) 2026 Datacosmos (modifications). All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Skill Packager - Creates a distributable zip file of a skill folder.

Usage:
    python scripts/package_skill.py <path/to/skill-folder> [output-directory]

Example:
    python scripts/package_skill.py skills/public/my-skill
    python scripts/package_skill.py skills/public/my-skill ./dist

"""

import sys
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from flext_core import u
from quick_validate import physical_directory, validate_skill
from yaml import YAMLError

from agents_governance import Catalog


def package_skill(skill_path: str | Path, output_dir: str | None = None) -> Path:
    """Package a skill folder into a zip file.

    Args:
        skill_path: Path to the skill folder
        output_dir: Output directory, defaulting to the current directory

    Returns:
        Path to the created zip file.

    Raises:
        ValueError: The source or destination violates the skill contract.

    """
    valid, message = validate_skill(skill_path)
    if not valid:
        raise ValueError(message)

    skill_path = Path(skill_path).resolve()
    output_path = physical_directory(output_dir) if output_dir else Path.cwd()
    if output_path.is_relative_to(skill_path):
        message = "ZIP destination must be outside the skill directory"
        raise ValueError(message)
    members = Catalog.physical_tree(skill_path)
    output_path.mkdir(parents=True, exist_ok=True)
    zip_filename = output_path / f"{skill_path.name}.zip"
    if zip_filename.is_symlink():
        message = "ZIP destination must not be a symlink"
        raise ValueError(message)
    with TemporaryDirectory(dir=output_path) as staging:
        candidate = Path(staging) / zip_filename.name
        with zipfile.ZipFile(candidate, "x", zipfile.ZIP_DEFLATED) as zipf:
            for file_path in members:
                if file_path.is_file():
                    zipf.write(file_path, file_path.relative_to(skill_path.parent))
        candidate.replace(zip_filename)

    return zip_filename


_REQUIRED_ARGC = 2


def main() -> None:
    """Validate and package the requested directory."""
    if len(sys.argv) not in {_REQUIRED_ARGC, _REQUIRED_ARGC + 1}:
        u.fatal("Usage: package_skill.py <skill-directory> [output-directory]")
        sys.exit(1)

    skill_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > _REQUIRED_ARGC else None

    try:
        package_skill(skill_path, output_dir)
    except (OSError, TypeError, ValueError, YAMLError) as error:
        u.fatal(str(error))
        sys.exit(1)


if __name__ == "__main__":
    main()
