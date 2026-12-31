"""What pays in the rebuilt world, and for how many shops: the same shops, one decision changed.

    uv run python scripts/realism_rebuild/stress.py --seeds 101,202 --shops 8 --out data/stress

Every arm is a rule no careful owner has, or one that a shop could take from an adviser. If a crude
one wins nearly everywhere, a model trained here learns it, whatever is true outside. The table
says for each: the middle change in what the shop earned, in points of its own sales, with what is
left valued at cost, at 26 weeks and at 13; in how many shops it was better; and how many closed.

A shop of one seed is the same shop with the same shoppers in every arm. Each run is a process of
its own, since the arms on staff hours change a function for the whole process.
"""

import argparse
import json
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from multiprocessing import get_context
from pathlib import Path
from statistics import median
from typing import Final

from jambo_ml.simulate import assembly_back_office as office
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.audit.paired import one_shop

AS_IT_IS: Final = "as it is"
ARMS: Final[Mapping[str, Mapping[str, object]]] = {
    AS_IT_IS: {},
    "never marks down": {"markdowns": False, "campaigns": False},
    "holds no sales": {"campaigns": False},
    "slow shoes stay at full price": {"markdowns": False},
    "three times the stock": {"stock_multiplier": 3.0, "stock_is_bought": True},
    "tags 10% lower": {"price_level": 0.9},
    "tags 10% higher": {"price_level": 1.1},
    "half the staff hours": {},
    "nobody but the owner": {},
    "six weeks of stock": {"buying_rule": "weeks_of_stock"},
    "hears more requests": {"adviser": "notes"},
}
# Parts of the usual hours, in hundredths of a percent, from the first evening on.
HOURS: Final = {"half the staff hours": 5_000, "nobody but the owner": 0}
AT: Final = ("earned", "earned_26w", "earned_13w")


def live(job: tuple[str, int, int, int, tuple[str, ...]]) -> dict[str, object]:
    arm, seed, index, days, without = job
    if arm in HOURS:
        office.hours_from_now_on = lambda rule, hours_bps, books: HOURS[arm]
        office.looks_tonight = lambda rule, first_day, today: True
    options = replace(REBUILT, **dict.fromkeys(without, False))
    return {"arm": arm, **one_shop((seed, index, days, replace(options, **ARMS[arm])))}


def table(rows: Sequence[Mapping[str, object]]) -> list[str]:
    of = {(row["arm"], row["seed"], row["index"]): row for row in rows}
    shops = [key[1:] for key in of if key[0] == AS_IT_IS]
    lines = [
        "| Changed | At cost | 26 weeks | 13 weeks | Better at 26 weeks | Units | Closed |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for arm in dict.fromkeys(row["arm"] for row in rows):
        both = [(of[AS_IT_IS, *shop], of[arm, *shop]) for shop in shops if (arm, *shop) in of]
        both = [(old, new) for old, new in both if old["sales"]]
        points = {
            name: [100 * (new[name] - old[name]) / old["sales"] for old, new in both] for name in AT
        }
        units = [100 * (new["units"] / max(1, old["units"]) - 1) for old, new in both]
        better = sum(change > 0 for change in points["earned_26w"])
        cells = [f"{median(points[name]):+.1f}" for name in AT]
        cells += [f"{better} of {len(both)}", f"{median(units):+.1f}%"]
        cells += [str(sum(bool(new["closed"]) for _, new in both))]
        lines.append(f"| {arm} | " + " | ".join(cells) + " |")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--arms", default=";".join(ARMS), help="some of: " + "; ".join(ARMS))
    parser.add_argument("--seeds", default="101,202")
    parser.add_argument("--shops", type=int, default=8)
    parser.add_argument("--days", type=int, default=365)
    parser.add_argument("--without", default="", help="settings to turn off, with commas")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--out", type=Path, required=True)
    given = parser.parse_args()
    arms = list(dict.fromkeys([AS_IT_IS, *given.arms.split(";")]))
    without = tuple(name for name in given.without.split(",") if name)
    jobs = [
        (arm, int(seed), index, given.days, without)
        for arm in arms
        for seed in given.seeds.split(",")
        for index in range(given.shops)
    ]
    with ProcessPoolExecutor(
        given.jobs, mp_context=get_context("spawn"), max_tasks_per_child=1
    ) as pool:
        rows = list(pool.map(live, jobs))
    given.out.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(row) + "\n" for row in rows)
    (given.out / "rows.jsonl").write_text(text)
    print("\n".join(table(rows)))


if __name__ == "__main__":
    main()
