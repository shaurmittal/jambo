"""What pays in the rebuilt world, and for how many shops: the same shops, one decision changed.

    uv run python scripts/realism_rebuild/stress.py --seeds 101,202 --shops 8 --out data/stress

Every arm is a rule no careful owner has, or one that a shop could take from an adviser. If a crude
one wins nearly everywhere, a model trained here learns it, whatever is true outside. The table
says for each: how many shops it reaches at all, and over those the middle change in what the shop
earned, in points of its own sales, with what is left valued at cost, at 26 weeks and at 13; how
many gained and lost more than a point; and how many closed. The range is the luck of which shops
were drawn. It does not have the luck of a single year in it.

A shop of one seed is the same shop with the same shoppers in every arm. Each run is a process of
its own, since the arms on staff hours change a function for the whole process.
"""

import argparse
import json
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import date, timedelta
from multiprocessing import get_context
from pathlib import Path
from random import Random
from statistics import median
from typing import Final

from jambo_ml.simulate import assembly_back_office as office
from jambo_ml.simulate import assembly_buying_rules as rules
from jambo_ml.simulate.assembly_buying_rules import refills
from jambo_ml.simulate.audit.dice import EVERYTHING, REBUILT
from jambo_ml.simulate.audit.paired import one_shop
from jambo_ml.simulate.core.interfaces import Visible
from jambo_ml.simulate.world.buying import Line, Plan

AS_IT_IS: Final = "as it is"
ARMS: Final[Mapping[str, Mapping[str, object]]] = {
    AS_IT_IS: {},
    "never marks down": {"markdowns": False, "campaigns": False},
    "holds no sales": {"campaigns": False},
    "slow shoes stay at full price": {"markdowns": False},
    # Somebody gives the owner the money for it. Without that most shops begin the first day with
    # less than nothing in the bank, and the run shows what a debt does and not what stock does.
    "three times the stock, paid for": {"stock_multiplier": 3.0},
    "three times the stock, in debt": {"stock_multiplier": 3.0, "stock_is_bought": True},
    "tags 10% lower": {"price_level": 0.9},
    "tags 10% higher": {"price_level": 1.1},
    "half the staff hours": {},
    "nobody but the owner": {},
    # The owner as they are, seasons and markdowns and all. Only how much is refilled is the rule's.
    "refills to six weeks": {},
    # The whole buyer swapped: it knows no seasons and orders nothing ahead. Not the same question.
    "a buyer who only knows six weeks": {"buying_rule": "weeks_of_stock"},
    # What the buyer above does differently, one thing at a time (paper 15).
    "six weeks, and nothing for what did not sell": {"buying_rule": "weeks_of_stock"},
    "only six weeks, and never marks down": {
        "buying_rule": "weeks_of_stock",
        "markdowns": False,
        "campaigns": False,
    },
    "an owner who is never careful": {"careful_refills": False},
    "an owner who knows no seasons": {},
    # Beside "never marks down": what the seasons do to what is bought, and to nothing else.
    "no seasons, and never marks down": {"markdowns": False, "campaigns": False},
    "an owner who orders nothing ahead": {"season_orders": False},
    # Set these two beside each other: a brand is often out of a seasonal shoe in its season.
    "brands run out in the season": {"seasonal_sells_out": True},
    "brands run out, and only six weeks": {
        "seasonal_sells_out": True,
        "buying_rule": "weeks_of_stock",
    },
    "an adviser with the sales": {"adviser": "sales"},
    "an adviser with a notebook": {"adviser": "notes"},
    # One of the newest rules taken away, or put in, and nothing else.
    "no brand turns": {"brand_turns": False},
    "no brand is liked more": {"brand_taste": False},
    "picked-over shoes sell as ever": {"broken_runs": False},
    "no more shoes shown than taken": {"line_sheets": False},
    "broken pairs are written off": {"writes_off": True},
    "trouble on days of its own": {"bad_spells": True},
    "the range keeps up": {"keeps_up": True},
    "older shops plan with twice their sales": {"plans_by_sales": False},
    "the first day lies evenly": {"settled_mix": False},
    "slow shoes are kept full": {"slow_shoes": False},
    "the range goes by chance": {"keeps_up": False},
    # What counting more is worth (capability 1.8). The records of the first day stay the same.
    "nobody counts the best every week": {},
    "the best are counted every week": {},
    "the whole shop is counted once a year": {},
    "the whole shop is counted four times a year": {},
}
# Parts of the usual hours, in hundredths of a percent, from the first evening on.
HOURS: Final = {"half the staff hours": 5_000, "nobody but the owner": 0}
OWNER_REVIEWS: Final = office.WorldBackOffice._review
OWNER_DECIDES: Final = office.WorldBackOffice._decide
OWNER_BEGINS: Final = office.WorldBackOffice.__post_init__
# "before" is every setting that was there when the rebuild began on 31 December 2026.
WORLDS: Final = {"rebuilt": REBUILT, "before": EVERYTHING}
AT: Final = ("earned", "earned_26w", "earned_13w")


WEEKLY: Final = {"nobody counts the best every week": None, "the best are counted every week": 1}
A_YEAR: Final = {
    "the whole shop is counted once a year": 1,
    "the whole shop is counted four times a year": 4,
}


def live(job: tuple[str, int, int, int, tuple[str, ...], str]) -> dict[str, object]:
    arm, seed, index, days, without, world = job
    if arm in HOURS:
        office.hours_from_now_on = lambda rule, hours_bps, books: HOURS[arm]
        office.looks_tonight = lambda rule, first_day, today: True
    if arm == "refills to six weeks":
        office.WorldBackOffice._decide = refills_to_six_weeks
        office.WorldBackOffice._review = keeps_the_records_open
    if arm == "six weeks, and nothing for what did not sell":
        rules._SIMPLE_RULES = {"weeks_of_stock": only_what_sold}
    if arm in ("an owner who knows no seasons", "no seasons, and never marks down"):
        office.WorldBackOffice.__post_init__ = forgets_the_seasons
    if arm in WEEKLY:
        drawn = office.counts_are_work
        office.counts_are_work = lambda seed, store: replace(
            drawn(seed, store), weekday=WEEKLY[arm]
        )
    if arm in A_YEAR:
        habit = office.stock_counts
        office.stock_counts = lambda seed, store: replace(
            habit(seed, store), times_a_year=A_YEAR[arm]
        )
    options = replace(WORLDS[world], **dict.fromkeys(without, False))
    return {"arm": arm, **one_shop((seed, index, days, replace(options, **ARMS[arm])))}


def only_what_sold(line: Line, evening: int) -> int:
    """Six weeks of stock of what sold in the last four, and no pair of what did not."""
    return rules._weeks_of_stock(line, evening) if line.visible.sold_28d else 0


def forgets_the_seasons(self: office.WorldBackOffice) -> None:
    """The same careful owner, to whom every shoe is one for the whole year."""
    OWNER_BEGINS(self)
    self._core_rule = self._ahead_rule = None
    self._core = frozenset()
    self._seasons_begin = {}
    self._proof = self._careful


def keeps_the_records_open(
    self: office.WorldBackOffice, today: date, visible: Visible
) -> tuple[object, ...]:
    """The owner's evening, with the till at hand for the rule."""
    self.records = visible
    return OWNER_REVIEWS(self, today, visible)


def four_weeks(self: office.WorldBackOffice, line: Line, today: date) -> Line:
    """The same line with the sales of 28 days, which the rule reads. Owners take 14 to 45."""
    name = line.visible.variant_id
    sold = self.records.units_sold(name, today - timedelta(days=27), today)
    seen = replace(line.visible, sold_28d=sold, look_back_days=28, in_stock_days_28d=None)
    return replace(line, visible=seen)


def refills_to_six_weeks(
    self: office.WorldBackOffice,
    today: date,
    lines: list[Line],
    everything: list[Line] | None = None,
) -> Plan:
    """The owner's own evening. Of what they would refill at all, the rule says how much.

    First buys, buys for a season, markdowns and counts stay the owner's, and the money is the same.
    The rule looks at 28 days and goes through every evening: it forgets nothing, as rules do.
    """
    whole = OWNER_DECIDES(self, today, lines, everything)
    by_rule = [
        four_weeks(self, line, today)
        for line in lines
        if line.at_most != 0
        and line.season is None
        and (line.announced_launch is None or line.launch_ordered)
    ]
    names = {line.visible.variant_id for line in by_rule}
    asked = refills(
        "weeks_of_stock",
        by_rule,
        day=today,
        first_day=self.first_day,
        free_cents=whole.available_cents,
    )
    left, kept, put_off = whole.available_cents - asked.cost_cents, [], []
    for order in whole.orders:
        if order.variant_id in names:
            continue
        cents = order.units * order.terms.unit_cents
        if cents <= left:
            kept.append(order)
            left -= cents
        else:
            put_off.append(order.variant_id)
    return replace(
        whole,
        remaining_cents=left,
        orders=(*asked.orders, *kept),
        deferred=(*asked.deferred, *put_off, *(v for v in whole.deferred if v not in names)),
        capped_refills=(),
        trimmed=tuple(v for v in whole.trimmed if v not in names and v not in put_off),
    )


def spread(values: Sequence[float]) -> str:
    """The middle, and where it lands in 90 of 100 draws of as many shops."""
    dice = Random("stress")
    again = sorted(median(dice.choices(values, k=len(values))) for _ in range(2000))
    return f"{median(values):+.1f} ({again[100]:+.1f} to {again[1899]:+.1f})"


def table(rows: Sequence[Mapping[str, object]]) -> list[str]:
    of = {(row["arm"], row["seed"], row["index"]): row for row in rows}
    shops = [key[1:] for key in of if key[0] == AS_IT_IS]
    lines = [
        "| Changed | Shops it reaches | At cost | 26 weeks (90 of 100) | 13 weeks "
        "| Gain / lose over 1 point | Units | Closed |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for arm in dict.fromkeys(row["arm"] for row in rows):
        both = [(of[AS_IT_IS, *shop], of[arm, *shop]) for shop in shops if (arm, *shop) in of]
        both = [(old, new) for old, new in both if old["sales"]]
        if arm != AS_IT_IS:
            # A family without staff has no hours to cut. Such a shop is the same to the cent.
            both = [(old, new) for old, new in both if {**old, "arm": arm} != new]
        if not both:
            continue
        points = {
            name: [100 * (new[name] - old[name]) / old["sales"] for old, new in both] for name in AT
        }
        units = [100 * (new["units"] / max(1, old["units"]) - 1) for old, new in both]
        gain, lose = (sum(sign * p > 1 for p in points["earned_26w"]) for sign in (1, -1))
        cells = [f"{len(both)} of {len(shops)}", f"{median(points['earned']):+.1f}"]
        cells += [spread(points["earned_26w"]), f"{median(points['earned_13w']):+.1f}"]
        cells += [f"{gain} / {lose}", f"{median(units):+.1f}%"]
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
    parser.add_argument("--world", choices=WORLDS, default="rebuilt")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--out", type=Path, required=True)
    given = parser.parse_args()
    arms = list(dict.fromkeys([AS_IT_IS, *(arm.strip() for arm in given.arms.split(";"))]))
    if unknown := [arm for arm in arms if arm not in ARMS]:
        parser.error(f"there is no arm called {unknown[0]!r}")
    without = tuple(name for name in given.without.split(",") if name)
    jobs = [
        (arm, int(seed), index, given.days, without, given.world)
        for arm in arms
        for seed in given.seeds.split(",")
        for index in range(given.shops)
    ]
    with ProcessPoolExecutor(
        given.jobs, mp_context=get_context("spawn"), max_tasks_per_child=1
    ) as pool:
        given.out.mkdir(parents=True, exist_ok=True)
        rows = []
        with (given.out / "rows.jsonl").open("w") as file:
            for row in pool.map(live, jobs):
                rows.append(row)
                file.write(json.dumps(row) + "\n")
                file.flush()
    print("\n".join(table(rows)))


if __name__ == "__main__":
    main()
