"""The worked example of the brief: someone wanted a size that was not there. Who learns of it?

Part one follows the people. On quiet days and on full days: how many wanted a size that was gone,
how many of them the shop's notebook has, and how many left because nobody was free, whom no
record has. Part two runs the same shops four times: the owner alone, and with an adviser that knows
the sales, the sales and a notebook, or everybody who asked. **The last is a diagnosis and never a
method:** no shop could give it.

    PYTHONPATH=src python scripts/realism_rebuild/missed_demand.py --seeds 808,909,1010 --jobs 4

Every run is computed once. The range beside a middle is from drawing the shops again.
"""

import argparse
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import date, datetime
from pathlib import Path
from random import Random
from statistics import median
from zoneinfo import ZoneInfo

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.audit.paired import FIRST_DAY, boiled_down
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.observations.hidden import NOBODY_FREE

ARMS = {"the owner alone": None, "sales": "sales", "notes": "notes", "everybody": "all-requests"}


def one(job: tuple[str, int, int, int, WorldOptions]) -> dict[str, object]:
    arm, seed, index, days, options = job
    shop = world_store(seed, index, FIRST_DAY, days, options)
    ((observed, hidden),) = run_stores(run_id="missed", scenarios=[shop])
    row = {"arm": arm, "seed": seed, "index": index}
    row |= boiled_down(observed, hidden, days, shop.source["resolved"])
    if arm != "notes":
        return row
    # The days of the shop from the quietest to the fullest, and the outer quarters of them.
    visits = {day.day: day.visits for day in hidden.traffic if day.visits}
    order = sorted(visits, key=lambda day: (visits[day], day))
    quarter = max(1, len(order) // 4)
    zone = observed.stores[0].timezone
    gone, sized = Counter(), Counter()
    for ask in hidden.outcomes:
        if ask.first_ask and ask.fulfilled_variant != ask.first_choice:
            gone[_day(ask.at, zone)] += 1
            sized[ask.first_choice] += 1
    left = Counter(_day(r.at, zone) for r in hidden.not_served if r.why == NOBODY_FREE)
    noted = Counter(r.day for r in observed.request_notes)
    for name, some in (("quiet", order[:quarter]), ("full", order[-quarter:])):
        row[name] = [sum(c[day] for day in some) for c in (visits, gone, noted, left)]
    if sized:
        # One size of one shoe: the one that most people asked for in vain.
        (size, times) = min(sized.items(), key=lambda pair: (-pair[1], pair[0]))
        written = sum(r.variant_id == size for r in observed.request_notes)
        sold = sum(r.units for r in observed.sales if r.variant_id == size)
        row["one_size"] = [size, times, written, sold]
    return row


def _day(at: datetime, zone: str) -> date:
    return at.astimezone(ZoneInfo(zone)).date()


def spread(values: list[float]) -> str:
    """The middle, and where it lands in 90 of 100 draws of as many shops."""
    dice = Random("missed-demand")
    again = sorted(median(dice.choices(values, k=len(values))) for _ in range(2000))
    return f"{median(values):+.1f} ({again[100]:+.1f} to {again[1899]:+.1f})"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", default="808,909,1010")
    parser.add_argument("--shops", type=int, default=8)
    parser.add_argument("--days", type=int, default=365)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--out", type=Path, required=True)
    given = parser.parse_args()
    jobs = [
        (arm, int(seed), index, given.days, replace(REBUILT, adviser=knows))
        for seed in given.seeds.split(",")
        for index in range(given.shops)
        for arm, knows in ARMS.items()
    ]
    with ProcessPoolExecutor(given.jobs) as pool, given.out.open("w") as file:
        rows = []
        for row in pool.map(one, jobs):
            rows.append(row)
            file.write(json.dumps(row) + "\n")
            file.flush()
    report(rows)


def report(rows: list[dict]) -> None:
    by = {(row["arm"], row["seed"], row["index"]): row for row in rows}
    shops = sorted({(row["seed"], row["index"]) for row in rows})
    notes = [by["notes", *shop] for shop in shops]
    print("| Days | Visitors | Wanted a size that was gone | In the notebook | Left, nobody free |")
    print("| --- | ---: | ---: | ---: | ---: |")
    for name in ("quiet", "full"):
        came, gone, noted, left = (sum(row[name][n] for row in notes) for n in range(4))
        print(
            f"| {name} | {came} | {gone} | {noted} ({100 * noted / max(1, gone):.0f}%) | {left} |"
        )
    print()
    for row in notes[:6]:
        print(row["seed"], row["index"], "size, in vain, written, sold:", row.get("one_size"))
    groups = {
        "all": shops,
        "well staffed": [s for s in shops if _hurried(by["the owner alone", *s]) < 0.04],
        "hurried": [s for s in shops if _hurried(by["the owner alone", *s]) >= 0.04],
    }
    for group, some in groups.items():
        if len(some) < 3:
            continue
        print(f"\n**{group}, {len(some)} shops, against the owner alone**\n")
        print("| Adviser knows | 26 weeks, points of sales | Better | At cost | Sold up |")
        print("| --- | ---: | ---: | ---: | ---: |")
        for arm in list(ARMS)[1:]:
            pairs = [(by["the owner alone", *s], by[arm, *s]) for s in some]
            points = {
                k: [100 * (b[k] - a[k]) / max(1, a["sales"]) for a, b in pairs]
                for k in ("earned", "earned_26w", "earned_sold_up")
            }
            better = sum(value > 0 for value in points["earned_26w"])
            told = (spread(points[k]) for k in ("earned_26w", "earned", "earned_sold_up"))
            first, *others = told
            print(f"| {arm} | {first} | {better} of {len(some)} | {' | '.join(others)} |")
        print("\n| Adviser knows | Units | Missed, points | Order lines | Dead stock | Closed |")
        print("| --- | ---: | ---: | ---: | ---: | ---: |")
        for arm in ARMS:
            here = [by[arm, *s] for s in some]
            base = [by["the owner alone", *s] for s in some]

            def all_of(key: str, here: list = here, base: list = base) -> str:
                before = max(1, sum(row[key] for row in base))
                return f"{100 * (sum(row[key] for row in here) / before - 1):+.1f}%"

            missed = median(
                100 * (b["missed"] / max(1, b["asked"]) - a["missed"] / max(1, a["asked"]))
                for a, b in zip(base, here, strict=True)
            )
            dead, closed = all_of("dead_cents"), sum(row["closed"] for row in here)
            print(
                f"| {arm} | {all_of('units')} | {missed:+.1f} | {all_of('order_lines')} "
                f"| {dead} | {closed} |"
            )


def _hurried(row: dict) -> float:
    """The share of those who wanted something and left because nobody was free."""
    return row["walked_out"] / max(1, row["walked_out"] + row["asked"])


if __name__ == "__main__":
    main()
