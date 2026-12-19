# Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: MIT
"""Module entry point for ``python -m agents_governance``."""

from __future__ import annotations

import sys

from agents_governance.cli.app import run_cli

if __name__ == "__main__":
    raise SystemExit(run_cli(sys.argv[1:]))
