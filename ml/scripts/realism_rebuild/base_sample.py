"""A small dataset from the joined base (ishnoor/realism-rebuild), written to a folder.

    uv run python /path/to/base_sample.py SEED STORES DAYS OUT [name=value ...]

Run from ml/ in a clean checkout of the base, not of this branch: this file only holds the list of
settings. It takes the audited settings (EVERYTHING in simulate/audit/dice.py) with the 16 joined
settings on, as the paired runs of 05-before-and-after.md do, and any name=value after that changes
one more. The folder OUT/sample-SEED gets the observed tables, the hidden tables, a manifest and a
run report. The same command gives the same rows. Nothing in the simulator is changed by this file,
and no dataset made with it is for training: nothing was frozen.
"""

import sys
from datetime import date
from pathlib import Path

from jambo_ml.simulate.audit.paired import options_with

from jambo_ml.simulate.generate import Settings, make_with_reports

FIRST_DAY = date(2026, 1, 5)
JOINED = (
    "goods tag_price local_trade stock_costs floor_staff owner_time owner_hears sound_shops "
    "sound_returns reasoned_sales stock_is_bought trades_calendar departments size_runs "
    "carry_over next_versions"
).split()


def main(argv: list[str]) -> None:
    seed, stores, days, out = int(argv[0]), int(argv[1]), int(argv[2]), Path(argv[3])
    options = options_with([f"{name}=true" for name in JOINED] + argv[4:])
    settings = Settings(seed, stores, days, FIRST_DAY, options)
    report = make_with_reports(settings, f"sample-{seed}", out)
    rows = sum(report["rows"].values())  # type: ignore[union-attr]
    print(out / f"sample-{seed}", "code", report["code_revision"], "rows", rows)


if __name__ == "__main__":
    main(sys.argv[1:])
