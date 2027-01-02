# ruff: noqa: ANN201, E501
"""Which places the last gate takes: in each fresh town the first older shop and the first new opening.

PYTHONPATH=src python last_gate_places.py FIRST_SEED LAST_SEED     prints SEED INDEX older|new
"""

import sys
from datetime import date

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.world.new_openings import is_new_opening

MOST = 60  # no town has needed more than a few


def of_one_town(seed):  # noqa: ANN001
    found = {}
    for index in range(MOST):
        store = world_store(seed, index, date(2026, 1, 5), 1, REBUILT).store.store_id
        found.setdefault("new" if is_new_opening(seed, store) else "older", index)
        if len(found) == 2:  # noqa: PLR2004
            break
    return found


if __name__ == "__main__":
    for town in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
        for kind, index in sorted(of_one_town(town).items()):
            print(town, index, kind, flush=True)
