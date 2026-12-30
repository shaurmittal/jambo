"""Lets a test here use the hand-written stores of tests/core, also when it is run by itself.

Pytest puts a test's own folder on the path and no other. So a test in this folder found the helpers
of tests/core only when a test of that folder happened to run in the same command.
"""

import sys
from pathlib import Path

CORE = str(Path(__file__).parent.parent / "core")
if CORE not in sys.path:
    sys.path.insert(0, CORE)
