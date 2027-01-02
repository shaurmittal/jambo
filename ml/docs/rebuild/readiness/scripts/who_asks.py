# ruff: noqa: ANN001, ANN201, E501, SLF001
"""The chance that a visitor asks for anything, year by year, with no owner and no stock in it.

PYTHONPATH=src:. python docs/rebuild/readiness/scripts/who_asks.py OUT.json SEED [SEED ...]
20 places a seed, four years, every second week. Once as it is, and once with no shoe losing by age.
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import date, timedelta
from multiprocessing import get_context

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.audit.paired import options_with
from jambo_ml.simulate.world.new_openings import is_new_opening
from jambo_ml.simulate.world.shopper_types import KINDS

FIRST = date(2026, 1, 5)


def chance(wants, day):
    """Over all kinds of shoppers and all sizes, as many as there are of each."""
    offers = wants._offers(day, {})
    kinds = (
        [(1.0, offers)]
        if wants.types is None
        else [(s, offers.offers[k]) for k, s in zip(KINDS, wants.types.shares, strict=True) if s]
    )
    total = sum(s for s, _ in kinds)
    return sum(
        share
        / total
        * sum(w * m.conversion for w, m in zip(one.sizes, one.menus, strict=True))
        / sum(one.sizes)
        for share, one in kinds
    )


def one_shop(job):
    seed, index = job
    scenario = world_store(seed, index, FIRST, 1460, options_with([], REBUILT))
    wants, r = scenario.demand, scenario.source["resolved"]
    rows = wants.rows
    fresh = replace(
        wants,
        goods=replace(
            wants.goods, rule=replace(wants.goods.rule, a_year_later=1.0), last_years=None
        ),
        stock_of=None,
    )
    fresh = replace(fresh, opening=fresh.range_on(FIRST))
    years = []
    for y in range(4):
        days = [FIRST + timedelta(364 * y + 14 * k) for k in range(26)]
        on = {(v.style_id, v.color) for v in rows if v.launch <= days[-1]}
        before = {(v.style_id, v.color) for v in rows if v.launch <= days[0] - timedelta(1)}
        years.append(
            {
                "as_is": sum(chance(wants, d) for d in days) / 26,
                "ageless": sum(chance(fresh, d) for d in days) / 26,
                "range": sum(sum(wants.range_on(d)) for d in days[::5])
                / 6
                / max(1e-9, sum(wants.opening)),
                "shoes": len(on),
                "new": len(on - before),
            }
        )
    rule = r["collections"]["rule"]
    return {
        "seed": seed,
        "index": index,
        "new": is_new_opening(seed, scenario.store.store_id),
        "a_year": rule["a_year"],
        "renewed": rule["renewed_share"],
        "pull": wants.habits.range_pull,
        "keeps": wants.goods.rule.a_year_later,
        "years": years,
    }


if __name__ == "__main__":
    jobs = [(int(s), i) for s in sys.argv[2:] for i in range(20)]
    with (
        ProcessPoolExecutor(2, mp_context=get_context("spawn")) as pool,
        open(sys.argv[1], "w") as out,
    ):
        for row in pool.map(one_shop, jobs):
            out.write(json.dumps(row) + "\n")
            out.flush()
