"""The same shops and the same days, run again with one thing changed.

Every run is boiled down to one row a shop. Two rows of one shop differ only through what was
changed, because every draw is keyed by the shop and the day. The rows are kept as JSON lines, so
a comparison can be made again without running anything.

    python -m jambo_ml.simulate.audit.paired run base --stores 12 --days 365
    python -m jambo_ml.simulate.audit.paired run no-markdowns markdowns=false campaigns=false
    python -m jambo_ml.simulate.audit.paired compare base no-markdowns

What a shop earned comes from the scorecard (scorecard.py) and from nowhere else, with what is left
at the end valued in its four ways, since the answer to "was it wise to buy more?" hangs on that.
"earned" takes it at cost and is kind to dead stock: judge a plan by "earned_26w", and call it
undecided if "earned_13w" or "earned_sold_up" says otherwise. Money of two currencies is never
added: a comparison gives the middle change over shops, and in how many it went up. A result is
also given in points of what the shop sold before the change, since a per cent of a result near
nothing says little.
"""

import argparse
import json
import os
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import fields, replace
from datetime import date, timedelta
from pathlib import Path
from statistics import median
from typing import Final

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING, REBUILT
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.observations.hidden import NOBODY_FREE, NOT_FOUND, HiddenLog
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.scorecard import InMemory, scorecard
from jambo_ml.simulate.world.people import OWNER

FOLDER: Final = Path("data/audit/paired")
FIRST_DAY: Final = date(2026, 1, 5)
DEAD_AFTER: Final = 90  # days without a sale
# What a shop earned, by what the scorecard calls it.
RESULTS: Final = {
    "earned": "result_at_cost_cents",
    "earned_26w": "result_26w_cents",
    "earned_13w": "result_13w_cents",
    "earned_sold_up": "result_sold_up_cents",
}


def options_with(changes: Sequence[str], base: WorldOptions = EVERYTHING) -> WorldOptions:
    """These settings with name=value changes. A value is read as JSON, or else as text."""
    known = {field.name for field in fields(WorldOptions)}
    given: dict[str, object] = {}
    for change in changes:
        name, _, value = change.partition("=")
        if name not in known or not value:
            raise ValueError(f"not a setting and a value: {change}")
        try:
            given[name] = json.loads(value)
        except json.JSONDecodeError:
            given[name] = value
    return replace(base, **given)


def boiled_down(
    observed: ObservedLog, hidden: HiddenLog, days: int, resolved: Mapping[str, object]
) -> dict[str, object]:
    """One shop's run as one row."""
    (card,) = scorecard(InMemory(observed, hidden, resolved)).to_dicts()
    (profile,) = observed.stores
    last = observed.store_days[-1].day
    cost = {row.variant_id: row.cost_cents for row in observed.catalog}

    asked, missed, nothing = Counter(), Counter(), 0
    for row in hidden.outcomes:
        if not row.first_ask:
            continue
        asked[row.first_choice] += 1
        if row.fulfilled_variant != row.first_choice:
            missed[row.first_choice] += 1
        nothing += row.fulfilled_variant is None

    shelf: dict[str, int] = {}
    empty, held_cents, there = Counter(), 0, Counter()
    for row in hidden.balances:
        shelf[row.variant_id] = row.physical_units
        there[row.variant_id] += 1
        empty[row.variant_id] += row.physical_units <= 0
        held_cents += max(0, row.physical_units) * cost[row.variant_id]
    ranked = [v for v, _ in asked.most_common()]
    top = ranked[: max(1, len(ranked) // 10)]
    slow = ranked[len(ranked) // 2 :]

    def out(items: Sequence[str]) -> float:
        listed = sum(there[v] for v in items)
        return sum(empty[v] for v in items) / listed if listed else 0.0

    last_sold: dict[str, date] = {}
    sold_at_cost = 0
    for row in observed.sales:
        last_sold[row.variant_id] = row.day
        sold_at_cost += row.units * cost[row.variant_id]
    since = last - timedelta(days=DEAD_AFTER)
    stock = {v: units for v, units in shelf.items() if units > 0}
    at_cost = sum(units * cost[v] for v, units in stock.items())
    dead = sum(u * cost[v] for v, u in stock.items() if last_sold.get(v, date.min) < since)
    back_at_cost = sum(cost[row.variant_id] for row in observed.returns if row.restocked)
    opening = sum(r.physical_units * cost[r.variant_id] for r in hidden.opening_balances)

    money: dict[str, int] = defaultdict(int)
    for row in observed.postings:
        money[row.kind] += row.cents
    billed = money["invoice"] - money["credit"]
    on_offer = sum(row.discount_bps > 0 for row in observed.sales)
    return {
        "store": profile.store_id,
        "currency": profile.currency,
        "days": len(observed.store_days),
        "closed": len(observed.store_days) < days,
        "visits": sum(row.visits for row in hidden.traffic),
        "asked": sum(asked.values()),
        "missed": sum(missed.values()),
        "left_with_nothing": nothing,
        "advised": len(observed.advice_given),
        "followed": sum(row.answer in ("approve", "edit") for row in observed.advice_given),
        "walked_out": sum(row.why == NOBODY_FREE for row in hidden.not_served),
        "not_found": sum(row.why == NOT_FOUND for row in hidden.walked_out),
        "walked_out_from_stock": sum(row.was_there for row in hidden.walked_out),
        "units": sum(row.units for row in observed.sales),
        "returns": len(observed.returns),
        "on_offer": on_offer,
        "sales": money["sale"],
        "refunds": money["refund"],
        "billed": billed,
        "margin": money["sale"] - money["refund"] - sold_at_cost + back_at_cost,
        **{name: card[column] for name, column in RESULTS.items()},
        "days_below_zero": card["days_below_zero"],
        "cash_least": card["cash_least_cents"],
        "owner_took": money["owner"],
        "loans": money["loan"],
        "cash": observed.cash[-1].cash_cents if observed.cash else 0,
        "owed": observed.cash[-1].payable_cents if observed.cash else 0,
        "stock_units": sum(stock.values()),
        "stock_cents": at_cost,
        "stock_days_cents": held_cents,
        "dead_cents": dead,
        "opening_cents": opening,
        "orders": len({(r.day, r.supplier_id) for r in observed.purchase_orders}),
        "order_lines": len(observed.purchase_orders),
        "bought_units": sum(r.units for r in observed.purchase_orders),
        "out_top_tenth": out(top),
        "out_slow_half": out(slow),
        "deepest": max(stock.values(), default=0),
        "own_hours": sum(
            (row.ends_at - row.starts_at).total_seconds() / 3600
            for row in observed.shifts
            if row.person_id == OWNER
        ),
        "people": len({row.person_id for row in observed.shifts}),
        "adjustments": len(observed.adjustments),
        "price_changes": len(observed.price_changes),
    }


def one_shop(job: tuple[int, int, int, WorldOptions]) -> dict[str, object]:
    seed, index, days, options = job
    scenario = world_store(seed, index, FIRST_DAY, days, options)
    ((observed, hidden),) = run_stores(run_id="paired", scenarios=[scenario])
    row = boiled_down(observed, hidden, days, scenario.source["resolved"])
    return {"seed": seed, "index": index, **row}


def run(
    name: str, jobs: Sequence[tuple[int, int, int, WorldOptions]], processes: int
) -> list[dict[str, object]]:
    """Run them side by side, and keep a row of each."""
    with ProcessPoolExecutor(processes) as pool:
        rows = list(pool.map(one_shop, jobs))
    FOLDER.mkdir(parents=True, exist_ok=True)
    (FOLDER / f"{name}.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    return rows


def kept(name: str) -> dict[tuple[int, int], dict[str, object]]:
    lines = (FOLDER / f"{name}.jsonl").read_text().splitlines()
    return {(row["seed"], row["index"]): row for row in map(json.loads, lines)}


# What is compared as a change in per cent, and what as a change in points of a share.
AMOUNTS: Final = (
    "visits asked units sales margin cash stock_units stock_days_cents dead_cents orders "
    "bought_units days_below_zero"
).split()
SHARES: Final = {
    "missed": ("missed", "asked"),
    "left with nothing": ("left_with_nothing", "asked"),
    "on offer": ("on_offer", "units"),
}


def compared(
    before: Mapping[tuple[int, int], Mapping], after: Mapping[tuple[int, int], Mapping]
) -> list[tuple[str, float, int, int, int]]:
    """(what, middle change, shops up, shops down, shops) for every number."""
    both = sorted(before.keys() & after.keys())
    result = []
    for what in AMOUNTS:
        pairs = [(before[k][what], after[k][what]) for k in both]
        changes = [100 * (b - a) / abs(a) for a, b in pairs if a]
        ups, downs = sum(b > a for a, b in pairs), sum(b < a for a, b in pairs)
        result.append((f"{what}, %", median(changes) if changes else 0.0, ups, downs, len(both)))
    for what in RESULTS:
        points = [
            100 * (after[k][what] - before[k][what]) / before[k]["sales"]
            for k in both
            if before[k]["sales"]
        ]
        ups, downs = sum(x > 0 for x in points), sum(x < 0 for x in points)
        middle = median(points) if points else 0.0
        result.append((f"{what}, points of sales", middle, ups, downs, len(both)))
    for what, (part, whole) in SHARES.items():
        shares = [
            tuple(100 * run[k][part] / max(1, run[k][whole]) for run in (before, after))
            for k in both
        ]
        ups, downs = sum(b > a for a, b in shares), sum(b < a for a, b in shares)
        middle = median(b - a for a, b in shares) if shares else 0.0
        result.append((f"{what}, points", middle, ups, downs, len(both)))
    return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    todo = parser.add_subparsers(dest="todo", required=True)
    runs = todo.add_parser("run")
    runs.add_argument("name")
    runs.add_argument("changes", nargs="*", help="name=value")
    runs.add_argument("--seed", type=int, default=42)
    runs.add_argument("--first", type=int, default=0, help="the first shop of the seed")
    runs.add_argument("--stores", type=int, default=12)
    runs.add_argument("--days", type=int, default=365)
    runs.add_argument("--rebuilt", action="store_true", help="begin from REBUILT in dice.py")
    runs.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 4))
    compares = todo.add_parser("compare")
    compares.add_argument("before")
    compares.add_argument("after", nargs="+")
    given = parser.parse_args(argv)
    if given.todo == "run":
        options = options_with(given.changes, REBUILT if given.rebuilt else EVERYTHING)
        shops = range(given.first, given.first + given.stores)
        rows = run(given.name, [(given.seed, i, given.days, options) for i in shops], given.jobs)
        missed = sum(r["missed"] for r in rows) / max(1, sum(r["asked"] for r in rows))
        closed = sum(r["closed"] for r in rows)
        print(f"{given.name}: {len(rows)} shops, {missed:.1%} missed, {closed} closed")
        return 0
    before = kept(given.before)
    for name in given.after:
        print(f"{given.before} -> {name}")
        for what, middle, ups, downs, shops in compared(before, kept(name)):
            print(f"  {what:38} {middle:+8.1f}   up {ups:3}  down {downs:3}  of {shops}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
