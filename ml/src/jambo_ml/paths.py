"""Where things live on disk.

The folders are worked out from where this file sits, so they are right no matter
which folder a command is run from.
"""

from pathlib import Path
from typing import Final

# This file is ml/src/jambo_ml/paths.py, so ml/ is three folders above it.
ML_ROOT: Final[Path] = Path(__file__).resolve().parents[2]

# Datasets. Never committed to git, so this folder is missing on a fresh copy of the repo.
DATA_DIR: Final[Path] = ML_ROOT / "data"

# The results of experiments, which are committed to git.
RESULTS_DIR: Final[Path] = ML_ROOT / "results"
