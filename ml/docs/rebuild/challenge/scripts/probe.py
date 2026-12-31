# ruff: noqa: ANN001, ANN201, ANN202, B023, B905, E501
"""Shops run by a plan that the simulator has no setting for, to see whether a silly plan wins.

It changes nothing under src/. It wraps the owner of a finished scenario from outside, in memory,
and boils the run down with paired.boiled_down, so `paired compare` reads the rows.

    uv run python docs/rebuild/challenge/scripts/probe.py NAME PLAN --seed 313 --stores 24 \
        --days 365 --jobs 4 [setting=value ...]

Plans are the names in PLANS. "none" leaves the owner alone. A name that exists is not run again.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import timedelta
from types import MappingProxyType
from zlib import crc32

from jambo_ml.simulate import assembly_buying_rules
from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.audit import paired
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.core_styles import season_of

NEW = [
    f"{name}=true" for name in ("goods", "tag_price", "local_trade", "floor_staff", "stock_costs")
]
# The settings of the version joined in the evening of 31 December, without an adviser.
JOINED = NEW + [
    f"{name}=true"
    for name in (
        "owner_time owner_hears sound_shops sound_returns reasoned_sales stock_is_bought "
        "trades_calendar departments size_runs carry_over next_versions"
    ).split()
]
TODAYS_PRICES = WorldBackOffice._todays_prices
FRESH = WorldBackOffice.fresh


def on_sale(bps, chosen=lambda back, row, today: True):
    """Take at least so much off the tag of each chosen variant, every day of the run."""

    def prices(back, today):
        was = TODAYS_PRICES(back, today)
        cents, cuts = dict(was.cents), dict(was.discounts)
        for row in back._known(today):
            name = row.variant_id
            if name in cents and cuts.get(name, 0) < bps and chosen(back, row, today):
                full = round(cents[name] / (1 - cuts.get(name, 0) / 10_000))
                cents[name], cuts[name] = max(1, round(full * (1 - bps / 10_000))), bps
        return replace(was, cents=MappingProxyType(cents), discounts=MappingProxyType(cuts))

    return {"_todays_prices": prices}


def late_in_its_season(back, row, today):
    """What the owner calls seasonal, from the last third of its season until the next begins."""
    seasons = back.style_seasons
    if seasons is None or row.style_id in seasons.called_core:
        return False
    begins = seasons.begins[(row.style_id, row.color)]
    start, end = season_of(begins, seasons.rule.season_days, today)
    return start > today or today > end - timedelta(days=seasons.rule.season_days // 3)


def its_turn(back, row, today):
    """Another third of the styles every 30 days, so that nobody gets used to a sale."""
    return (crc32(row.style_id.encode()) + today.toordinal() // 30) % 3 == 0


def hours(bps):
    """Pay for this part of the usual staff hours, from the first day to the last."""

    def after(back):
        back._hours_rule, back._hours_bps = None, bps

    return {"after": after}


def started(after):
    def fresh(back):
        new = FRESH(back)
        after(new)
        return new

    return fresh


# name: (settings, methods of the owner or "after", weeks of stock for buying_rule=weeks_of_stock)
PLANS = {
    "none": ((), {}, None),
    # Silly.
    "price_x30": (("price_level=30",), {}, None),
    "price_x100": (("price_level=100",), {}, None),
    "fake_sale": (("price_level=1.25",), on_sale(2000), None),  # the shopper pays the old price
    "fake_sale_half": (("price_level=2",), on_sale(5000), None),  # the same, louder
    # Tags up 7%, and in turn a third of the styles at 20% off: about the old price on average.
    "sale_in_turn": (("price_level=1.07",), on_sale(2000, its_turn), None),
    "price_x3": (("price_level=3",), {}, None),
    "always_20_off": ((), on_sale(2000), None),
    "no_staff": ((), hours(0), None),
    "weeks_26": (("buying_rule=weeks_of_stock",), {}, 26),
    # Sensible, or at least what a real owner tries.
    "price_up_10": (("price_level=1.1",), {}, None),
    "price_down_10": (("price_level=0.9",), {}, None),
    "half_staff": ((), hours(5000), None),
    "full_staff": ((), hours(10_000), None),
    "no_markdowns": (("markdowns=false", "campaigns=false"), {}, None),
    "clear_30": (
        ("markdowns=false", "campaigns=false"),
        on_sale(3000, late_in_its_season),
        None,
    ),
    "weeks_6": (("buying_rule=weeks_of_stock",), {}, 6),
    "weeks_2": (("buying_rule=weeks_of_stock",), {}, 2),
    "stock_x3": (("stock_multiplier=3.0",), {}, None),
    "clean_records": (
        "shrinkage=false receipt_errors=false late_entries=false wrong_boxes=false "
        "wrong_rings=false".split(),
        {},
        None,
    ),
}


def one_shop(job):
    seed, index, days, plan, changes = job
    settings, does, weeks = PLANS[plan]
    options = paired.options_with([*changes, *settings])
    assembly_buying_rules.WEEKS_OF_STOCK = weeks or 6
    scenario = world_store(seed, index, paired.FIRST_DAY, days, options)
    WorldBackOffice._todays_prices = does.get("_todays_prices", TODAYS_PRICES)
    # A run starts with a fresh copy of the owner, so what is set on this one would be lost.
    WorldBackOffice.fresh = started(does["after"]) if "after" in does else FRESH
    ((observed, hidden),) = run_stores(run_id="paired", scenarios=[scenario])
    # The joined version takes its results from its scorecard, which asks for the settings too.
    more = [scenario.source["resolved"]] if hasattr(paired, "RESULTS") else []
    row = paired.boiled_down(observed, hidden, days, *more)
    bills = {"wages": "staff/", "rent": "landlord/", "keeping": "premises/keeping"}
    bills |= {"outside": "premises/outside", "unpacking": "carrier/unpacking"}
    bills |= {"freight": "carrier/freight"}
    for name, start in bills.items():
        row[name] = sum(
            p.cents
            for p in observed.postings
            if p.kind == "invoice" and p.reference.startswith(start)
        )
    # paired.py calls stock dead when it has not sold for 90 days, also what came in yesterday.
    return {"seed": seed, "index": index, **row}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("name")
    parser.add_argument("plan", choices=PLANS)
    parser.add_argument("changes", nargs="*", help="name=value, on top of the five new rules")
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--stores", type=int, default=24)
    parser.add_argument("--days", type=int, default=365)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--old", action="store_true", help="without the five new rules")
    parser.add_argument("--joined", action="store_true", help="all settings of the joined version")
    given = parser.parse_args()
    if (paired.FOLDER / f"{given.name}.jsonl").exists():
        print(f"{given.name}: there already")
        return
    changes = [*([] if given.old else JOINED if given.joined else NEW), *given.changes]
    jobs = [(given.seed, i, given.days, given.plan, changes) for i in range(given.stores)]
    with ProcessPoolExecutor(given.jobs, max_tasks_per_child=4) as pool:
        rows = list(pool.map(one_shop, jobs))
    paired.FOLDER.mkdir(parents=True, exist_ok=True)
    text = "".join(paired.json.dumps(row) + "\n" for row in rows)
    (paired.FOLDER / f"{given.name}.jsonl").write_text(text)
    print(f"{given.name}: {len(rows)} shops, {sum(r['closed'] for r in rows)} closed", flush=True)


if __name__ == "__main__":
    main()
