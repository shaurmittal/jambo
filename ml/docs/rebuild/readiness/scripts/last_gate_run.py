# ruff: noqa: ANN001, ANN201, E501
"""One place of the last gate, four years of 364 days. Writes one line of plain numbers and no data.

PYTHONPATH=src python last_gate_run.py SEED INDEX OUT.json [setting=value ...]
"""

import json
import sys
from collections import Counter, defaultdict
from datetime import date

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.audit.paired import options_with
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.new_openings import is_new_opening

FIRST, YEAR, YEARS = date(2026, 1, 5), 364, 4


def year(day):
    return (day - FIRST).days // YEAR


def the_street(scenario):
    """Who would come and who would want something, year by year, by the rules alone.

    No owner, no shelf and no closing is in it: every second open day of all four years.
    """
    found = defaultdict(Counter)
    for day in business_days(scenario.store, FIRST, YEAR * YEARS)[::2]:
        who = scenario.demand.requests_for(day, {})
        found[year(day.day)]["days"] += 1
        found[year(day.day)]["visits"] += who.visits
        found[year(day.day)]["wishes"] += len(who.requests)
    return {y: dict(v) for y, v in found.items()}


def one_place(seed, index, settings, length=YEAR * YEARS):
    scenario = world_store(seed, index, FIRST, length, options_with(settings, REBUILT))
    store, drawn = scenario.store.store_id, scenario.source["resolved"]
    ((seen, hidden),) = run_stores(run_id="gate", scenarios=[scenario])
    shoe = {r.variant_id: (r.style_id, r.color) for r in seen.catalog}
    cost = {r.variant_id: r.cost_cents for r in seen.catalog}
    shut = min(((r.day - FIRST).days for r in hidden.closings), default=None)

    sums = defaultdict(Counter)
    for r in seen.postings:
        if r.kind == "sale" and r.day >= FIRST:
            sums[year(r.day)]["sales"] += r.cents
    for r in seen.sales:
        sums[year(r.day)]["pairs"] += r.units
    for r in hidden.traffic:
        sums[year(r.day)]["visits"] += r.visits
        sums[year(r.day)]["days"] += 1

    there, at_hand, full = defaultdict(set), defaultdict(set), Counter()
    for r in hidden.balances:
        if r.physical_units > 0:
            there[r.day].add(shoe[r.variant_id])
            full[r.day] += r.physical_units * cost[r.variant_id]
            at_hand[r.day].add(r.variant_id)
    for day, money in full.items():
        sums[year(day)]["stock_cost"] += money
        sums[year(day)]["sizes_there"] += len(at_hand[day])
        sums[year(day)]["shoes_there"] += len(there[day])

    dropped = {}
    for r in hidden.range_drops:
        dropped.setdefault((r.style_id, r.color), r.day)
    # What somebody first wanted, whether they said so or not, and whether they took that pair home.
    wanted = {r.event_id: (r.at.date(), r.wanted, False) for r in hidden.not_on_the_wall}
    for r in hidden.outcomes:
        if r.first_ask and r.event_id not in wanted:
            got = r.fulfilled_variant == r.first_choice
            wanted[r.event_id] = (r.at.date(), r.first_choice, got)
    for day, variant, got in wanted.values():
        row = sums[year(day)]
        row["wanted"] += 1
        if got:
            row["got_it"] += 1
        elif variant in at_hand[day]:
            # Not seen on a full wall, nobody free to serve them, or not won over.
            row["size_was_there"] += 1
        elif shoe[variant] in there[day]:
            # Shelves are read in the evening, so a last pair sold that day counts as gone.
            row["missing_size"] += 1
        elif dropped.get(shoe[variant], date.max) <= day:
            row["retired_sku"] += 1
        else:
            row["sold_out_shoe"] += 1

    chose = {"retires", "illness"}
    return {
        "seed": seed,
        "index": index,
        "settings": settings,
        "new": is_new_opening(seed, store),
        "wishes_a_week": drawn["weekly_requests"],
        "styles": drawn["styles"],
        "shut": shut,
        "owner_left": shut is not None and any(r.effort in chose for r in hidden.rescue_steps),
        "street": the_street(scenario),
        "years": {y: dict(v) for y, v in sums.items() if 0 <= y < YEARS},
    }


if __name__ == "__main__":
    row = one_place(int(sys.argv[1]), int(sys.argv[2]), sys.argv[4:])
    with open(sys.argv[3], "w") as out:
        out.write(json.dumps(row) + "\n")
