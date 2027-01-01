"""The simulated shops beside what a founder heard from shop owners on 1 January 2027.

    PYTHONPATH=src python scripts/realism_rebuild/beside_answers.py --seeds 1111,1212,1313 \
        --jobs 6 --out data/answers.jsonl

His answers are directions for independent shoe shops in the US and Canada, with exceptions, and no
measurements. Nothing here sets a number of the world: it says where the world and the answers
differ. Every number is of one shop over a year, and the table gives the middle shop and the middle
half of them. It reads the hidden layer, as it judges the simulator and no way to run a shop.
"""

import argparse
import json
from collections import Counter, defaultdict
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import timedelta
from pathlib import Path
from statistics import mean, median, quantiles
from typing import Final

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.audit.paired import FIRST_DAY, boiled_down
from jambo_ml.simulate.core.run import run_stores

# What is measured, how the founder put it, and the range that he gave.
ANSWERS: Final = {
    "gone": ("First choice not there, of 100 who ask", "20 to 40"),
    "nothing": ("Leave with nothing because of it, of 100 who ask", "10 to 25"),
    "converted": ("Of 100 whose first choice is gone: take something else", "about 50"),
    "weeks_held": ("Weeks of stock, mean of the year", "13 to 20"),
    "weeks_most": ("Weeks of stock, the fullest month", "18 to 26"),
    "weeks_least": ("Weeks of stock, the emptiest month", "8 to 12"),
    "old": ("Stock at cost that did not sell for 90 days, of 100", "20 to 30"),
    "spring": ("Pairs that arrive February to April, of 100", "a wave"),
    "autumn": ("Pairs that arrive late July to October, of 100", "the biggest wave"),
    "december": ("Pairs that arrive in December, of 100", "the fewest"),
    "first_cut": ("First cut of a single shoe, percent", "20 to 30"),
    "deepest": ("Deepest price of a shoe that was cut, percent", "40 to 75"),
    "cut_again_days": ("Days from the first cut to the second", "28 to 42"),
    "broken": ("Shoes with under 30 of 100 of their most pairs left, of all on the wall", "-"),
    "items_most": ("Shoes on the wall on the fullest day, against the first day", "-"),
    "own_hours": ("Hours a week the owner is on the floor", "up to 50 to 60"),
}


def one(job: tuple[int, int, int]) -> dict[str, object]:
    seed, index, days = job
    shop = world_store(seed, index, FIRST_DAY, days, REBUILT)
    ((seen, hidden),) = run_stores(run_id="answers", scenarios=[shop])
    row = {"seed": seed, "index": index}
    row |= boiled_down(seen, hidden, days, shop.source["resolved"])
    row["gone"] = 100 * row["missed"] / max(1, row["asked"])
    row["nothing"] = 100 * row["left_with_nothing"] / max(1, row["asked"])
    row["converted"] = 100 * (1 - row["left_with_nothing"] / max(1, row["missed"]))
    row["old"] = 100 * row["dead_cents"] / max(1, row["stock_cents"])
    shoe = {r.variant_id: (r.style_id, r.color) for r in seen.catalog}

    # Weeks of stock: what is there in a month against the mean sales of a week over the year.
    there: dict[object, int] = Counter()
    items: dict[object, Counter] = defaultdict(Counter)
    for r in hidden.balances:
        if r.physical_units > 0:
            there[r.day] += r.physical_units
            items[r.day][shoe[r.variant_id]] += r.physical_units
    a_week = row["units"] / max(1, row["days"]) * 7
    months = defaultdict(list)
    for day, units in there.items():
        months[day.year, day.month].append(units / max(1, a_week))
    full = [mean(weeks) for weeks in months.values() if len(weeks) > 20]
    row["weeks_held"] = mean(there.values()) / max(1, a_week)
    row["weeks_most"], row["weeks_least"] = max(full, default=0), min(full, default=0)

    came = Counter()
    for r in seen.receipts:
        came[r.day.month] += r.received_units
        came["autumn"] += r.received_units * ((7, 20) <= (r.day.month, r.day.day) <= (10, 31))
    whole = max(1, sum(came[month] for month in range(1, 13)))
    row["spring"] = 100 * sum(came[month] for month in (2, 3, 4)) / whole
    row["autumn"], row["december"] = 100 * came["autumn"] / whole, 100 * came[12] / whole

    cuts: dict[object, list] = defaultdict(list)
    for r in sorted(seen.price_changes, key=lambda r: r.sequence):
        now = cuts[shoe[r.variant_id]]
        if r.discount_bps and (not now or r.discount_bps > now[-1][1]):
            now.append((r.day, r.discount_bps))
    some = [steps for steps in cuts.values() if steps]
    row["first_cut"] = median([steps[0][1] / 100 for steps in some]) if some else None
    row["deepest"] = median([steps[-1][1] / 100 for steps in some]) if some else None
    again = [(steps[1][0] - steps[0][0]).days for steps in some if len(steps) > 1]
    row["cut_again_days"] = median(again) if again else None

    first = min(items)
    most, broken, on_the_wall = Counter(), 0, 0
    for day in sorted(items):
        for name, units in items[day].items():
            most[name] = max(most[name], units)
        if (day - first).days >= 90:
            on_the_wall += len(items[day])
            broken += sum(units < 0.3 * most[name] for name, units in items[day].items())
    row["broken"] = 100 * broken / max(1, on_the_wall)
    row["items_first"] = len(items[first])
    row["items_most"] = max(map(len, items.values())) / len(items[first])
    worked = sum((r.ends_at - r.starts_at) / timedelta(hours=1) for r in seen.shifts
                 if r.person_id == "owner")  # fmt: skip
    row["own_hours"] = 7 * worked / row["days"]
    return row


def report(rows: Sequence[dict]) -> None:
    print("| What | His answer | Middle shop | Middle half of the shops |")
    print("| --- | --- | ---: | ---: |")
    for name, (what, said) in ANSWERS.items():
        values = [row[name] for row in rows if row[name] is not None]
        if len(values) < 2:
            continue
        low, _, high = quantiles(values, n=4)
        print(f"| {what} | {said} | {median(values):.1f} | {low:.1f} to {high:.1f} |")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seeds", default="1111,1212,1313")
    parser.add_argument("--shops", type=int, default=8)
    parser.add_argument("--days", type=int, default=365)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--out", type=Path, required=True)
    given = parser.parse_args()
    jobs = [(int(s), i, given.days) for s in given.seeds.split(",") for i in range(given.shops)]
    with ProcessPoolExecutor(given.jobs) as pool:
        rows = list(pool.map(one, jobs))
    given.out.write_text("".join(json.dumps(row) + "\n" for row in rows))
    report(rows)


if __name__ == "__main__":
    main()
