#!/usr/bin/env python3
"""Repo-root entry point for skills/anu-doctor/check_framework.py.

The doctor resolves its own paths from its location, so this simply forwards
arguments to it. Kept as a stable entry point for CI. Delegation, never a
second implementation: anu-doctor D22 asserts that this file assigns
SKILL_IMPL, that the path resolves, and that it defines no check functions of
its own ("Code is Source of Truth").
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_IMPL = REPO_ROOT / "skills" / "anu-doctor" / "check_framework.py"

if not SKILL_IMPL.exists():
    print(f"check_framework.py not found at {SKILL_IMPL}", file=sys.stderr)
    sys.exit(1)

sys.exit(subprocess.run([sys.executable, str(SKILL_IMPL)] + sys.argv[1:]).returncode)
