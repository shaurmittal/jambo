"""Runs to measure with, never to train on. From ml/ of a checkout of the base:

python .../make_runs.py NAME SEED STORES DAYS JOBS [setting=value ...]

All of REBUILT is on. The rows go to data/synthetic_v1, which git ignores.
"""

import sys
from datetime import date
from pathlib import Path

from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.audit.paired import options_with
from jambo_ml.simulate.generate import Settings, make_dataset

if __name__ == "__main__":
    name, seed, stores, days, jobs, *changes = sys.argv[1:]
    options = options_with(changes, REBUILT)
    settings = Settings(int(seed), int(stores), int(days), date(2026, 1, 5), options)
    root = Path("data/synthetic_v1")
    if (root / name).exists():
        print(f"{name}: there already")
    else:
        make_dataset(settings, name, root, int(jobs))
        print(f"{name}: made", flush=True)
