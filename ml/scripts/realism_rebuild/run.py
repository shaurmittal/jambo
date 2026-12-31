"""Make one run for the realism rebuild, with one named list of settings and any changes to it.

    uv run python scripts/realism_rebuild/run.py PRESET SEED STORES DAYS JOBS NAME [key=value ...]

PRESET is EVERYTHING (the audited settings of commit b289c9c) or INTEGRATED (those with every
setting of the realism rebuild that is on this branch, see below). A key=value pair changes one
setting, for a paired run. The run lands in ml/data/rebuild/NAME, which git ignores. Nothing in
the simulator is changed by this file.

INTEGRATED is a list for experiments. No dataset for training is made from it: nothing here was
frozen, and both founders decide that.
"""

import sys
import time
from dataclasses import replace
from datetime import date
from pathlib import Path

from jambo_ml.simulate.assembly import WorldOptions
from jambo_ml.simulate.generate import Settings, make_with_reports

ROOT = Path(__file__).resolve().parents[2] / "data" / "rebuild"
FIRST_DAY = date(2026, 1, 5)


def preset(name: str) -> WorldOptions:
    if name == "EVERYTHING":
        from jambo_ml.simulate.audit.dice import EVERYTHING

        return EVERYTHING
    if name == "INTEGRATED":
        from jambo_ml.simulate.audit.dice import EVERYTHING

        return replace(
            EVERYTHING,
            # Goods with a kind and a season, and a price that every shopper minds.
            goods=True,
            tag_price=True,
            local_trade=True,
            # Stock that takes room and money, and people on the floor who can only do so much.
            stock_costs=True,
            floor_staff=True,
            # An owner with limited evenings who hears some of what was asked for in vain.
            owner_time=True,
            owner_hears=True,
            # Shops whose rent, staff and returns are those of a shop with a door.
            sound_shops=True,
            sound_returns=True,
            # Owners who mark down for a reason.
            reasoned_sales=True,
            # With stock_multiplier, a deeper stock comes out of the shop's own money.
            stock_is_bought=True,
        )
    raise SystemExit(f"unknown preset {name!r}")


def parse(value: str) -> object:
    if value in ("True", "False"):
        return value == "True"
    if value == "None":
        return None
    for kind in (int, float):
        try:
            return kind(value)
        except ValueError:
            continue
    return value


def main(argv: list[str]) -> None:
    name_of_preset, seed, stores, days, jobs, name = (
        argv[0],
        int(argv[1]),
        int(argv[2]),
        int(argv[3]),
        int(argv[4]),
        argv[5],
    )
    changes = {key: parse(value) for key, value in (pair.split("=", 1) for pair in argv[6:])}
    options = replace(preset(name_of_preset), **changes)
    started = time.time()
    settings = Settings(seed, stores, days, FIRST_DAY, options)
    report = make_with_reports(settings, name, ROOT, jobs)
    rows = sum(report["rows"].values())  # type: ignore[union-attr]
    print(name, "done in", round(time.time() - started), "s; code", report["code_revision"], rows)


if __name__ == "__main__":
    main(sys.argv[1:])
