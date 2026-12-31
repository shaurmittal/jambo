"""A diagnostic, not a setting: the same owners, who make a first cut only on deep excess.

    uv run python /path/to/markdown_deep_only.py NAME SEED WEEKS [dead] [--jobs N]

Run from ml/ of a checkout that has reasoned_sales (the mend branch). It replaces the first-cut
test of the owner's rule in this process only: a shoe gets its first markdown when the rule would
cut it AND the stock on hand is more than WEEKS weeks at the pace of the days the owner looks back
on. With "dead", a shoe that sold nothing in those days counts as deep too. Without, it is never
cut. Everything after the first cut is the rule's own. Rows go where the paired tool keeps its
rows, to be read with its compare. Nothing in the simulator is changed.
"""

import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import date

from jambo_ml.simulate.audit import paired
from jambo_ml.simulate.world import reasoned_sales as rs

JOINED = (
    "goods tag_price local_trade stock_costs floor_staff owner_time owner_hears sound_shops "
    "sound_returns reasoned_sales stock_is_bought trades_calendar departments size_runs "
    "carry_over next_versions"
).split()
name, seed, weeks = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
dead = "dead" in sys.argv[4:]
jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 3
theirs = rs.ReasonedSales.cut


def cut(self: rs.ReasonedSales, shoe: rs.Shoe, today: date) -> int:
    bps = theirs(self, shoe, today)
    if not bps or shoe.now_bps:
        return bps
    if shoe.sold_28d <= 0:
        deep = dead
    else:
        deep = shoe.units > weeks * 7 * shoe.sold_28d / shoe.days
    return bps if deep else 0


rs.ReasonedSales.cut = cut

if __name__ == "__main__":
    options = paired.options_with([f"{x}=true" for x in JOINED])
    todo = [(seed, i, 365, options) for i in range(12)]
    with ProcessPoolExecutor(jobs, mp_context=multiprocessing.get_context("fork")) as pool:
        rows = list(pool.map(paired.one_shop, todo))
    paired.FOLDER.mkdir(parents=True, exist_ok=True)
    (paired.FOLDER / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    on_offer, units = sum(r["on_offer"] for r in rows), sum(r["units"] for r in rows)
    print(name, "on offer", on_offer, "of", units, "units")
