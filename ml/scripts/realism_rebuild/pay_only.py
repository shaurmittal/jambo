"""A diagnostic, not a setting: the owner takes nothing, and the shop starts with the same money.

    uv run python /path/to/pay_only.py NAME SEED MODE [--jobs N] [--stores N] [--days N]

Run from ml/ of a checkout of the joined base. Switching `owner_pay` off does two things at once:
nobody is paid, and the first day's money is worked out another way (`assembly.py`, where
`opening_cents` replaces every sum above it). On seeds 7 and 11 that gives most shops several
times as much money on the first day. So a run with `owner_pay=false` does not say what the pay
costs a shop.

This leaves the setting on, so the first day's money, the cushion and the kind of owner are the
ones the shop was drawn with, and changes one thing in this process only:

    MODE same    nothing. The rows must equal the paired tool's own, which is the check that
                 this file changes nothing else.
    MODE nopay   the monthly pay is 0 and nothing that is over goes home.

Rows go where the paired tool keeps its rows. Nothing in the simulator is changed.
"""

import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

from jambo_ml.simulate import assembly
from jambo_ml.simulate.audit import paired
from jambo_ml.simulate.world.owner_pay import OwnerPay

JOINED = (
    "goods tag_price local_trade stock_costs floor_staff owner_time owner_hears sound_shops "
    "sound_returns reasoned_sales stock_is_bought trades_calendar departments size_runs "
    "carry_over next_versions"
).split()


def given(flag: str, otherwise: int) -> int:
    return int(sys.argv[sys.argv.index(flag) + 1]) if flag in sys.argv else otherwise


NAME, SEED, MODE = sys.argv[1], int(sys.argv[2]), sys.argv[3]
if MODE not in ("same", "nopay"):
    raise SystemExit("MODE is same or nopay")
theirs = assembly.owner_pay


def takes_nothing(seed: int, store_id: str, left_by_plan_cents: float) -> OwnerPay:
    """The owner this shop was drawn with, who takes no pay and leaves what is over in the shop."""
    rule = theirs(seed, store_id, left_by_plan_cents)
    return rule if MODE == "same" else replace(rule, pay_cents=0, home_on=())


if __name__ == "__main__":
    assembly.owner_pay = takes_nothing  # before the fork, so every worker has it
    options = paired.options_with([f"{x}=true" for x in JOINED])
    stores, days = given("--stores", 12), given("--days", 365)
    todo = [(SEED, i, days, options) for i in range(stores)]
    fork = multiprocessing.get_context("fork")
    with ProcessPoolExecutor(given("--jobs", 3), mp_context=fork) as pool:
        rows = list(pool.map(paired.one_shop, todo))
    paired.FOLDER.mkdir(parents=True, exist_ok=True)
    (paired.FOLDER / f"{NAME}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    took = sum(r["owner_took"] or 0 for r in rows)
    print(NAME, MODE, "owners took", took, "units", sum(r["units"] for r in rows), len(rows))
