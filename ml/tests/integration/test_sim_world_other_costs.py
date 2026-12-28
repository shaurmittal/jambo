"""Stores whose money leaks away (ml/docs/world/OTHER-COSTS.md)."""

import json
from collections import defaultdict
from dataclasses import replace
from datetime import date

from test_sim_world_collections import PROPOSED

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.other_costs import other_costs, rent_now

SEED = 42
MONDAY = date(2026, 1, 5)
OFF = replace(PROPOSED, collections=True, catalog_habits=True, fixed_costs=True)
ON = replace(OFF, other_costs=True)
DAYS = 130


def lived(options: WorldOptions, index: int, days: int = DAYS) -> tuple:
    scenario = world_store(SEED, index, MONDAY, days, options)
    ((observed, hidden),) = run_stores(run_id="synthetic-v1-test", scenarios=[scenario])
    return dict(scenario.source["resolved"]), observed, hidden


def with_a_loan() -> int:
    """A small store that has every one of the costs."""
    for index in (14, 26, 3, 0, 5, 8, 17, 1):
        costs = world_store(SEED, index, MONDAY, 1, ON).source["resolved"]["other_costs"]
        if costs["loan_cents"] and costs["freight_bps"] and costs["rise_bps"]:
            return index
    raise AssertionError("no store here has them all")


def test_without_rent_and_wages_it_does_nothing() -> None:
    off = replace(OFF, fixed_costs=False)
    before, after = (lived(options, 3, 40) for options in (off, replace(off, other_costs=True)))
    assert before == after


def test_only_the_new_costs_are_new_in_the_manifest() -> None:
    off, on = (lived(options, 3, 1)[0] for options in (OFF, ON))
    drawn = on.pop("other_costs")
    assert on == off
    json.dumps(drawn)


def test_the_books_have_every_cost_to_the_cent() -> None:
    """Worked out again from the store's own sales, deliveries and draw."""
    index = with_a_loan()
    resolved, observed, hidden = lived(ON, index)
    assert not hidden.closings
    costs = resolved["other_costs"]
    billed = defaultdict(dict)
    sales, goods = defaultdict(int), defaultdict(int)
    for p in observed.postings:
        if p.kind == "sale":
            sales[p.day] += p.cents
        elif p.kind == "invoice":
            if "/receipt/" in p.reference:
                goods[p.day] += p.cents
            else:
                billed[p.reference.rpartition("/")[0]][p.day] = p.cents
    firsts = [date(2026, month, 1) for month in range(1, 6)]
    for before, day in zip([MONDAY, *firsts[1:]], firsts[1:], strict=False):
        # The sales of the first itself are in that night's bill, and so are its deliveries.
        since = [d for d in sales if (before < d or before == MONDAY) and d <= day]
        fee = sum(sales[d] for d in since) * costs["card_fee_bps"] // 10_000
        assert billed["bank/cards"].get(day, 0) == fee
        since = [d for d in goods if (before < d or before == MONDAY) and d <= day]
        freight = sum(goods[d] for d in since) * costs["freight_bps"] // 10_000
        assert billed["carrier/freight"].get(day, 0) == freight
    paid = billed["bank/loan"]
    assert len(paid) >= 4
    assert {day.day for day in paid} == {costs["loan_day"]}
    assert set(paid.values()) == {costs["loan_cents"]}


def test_the_rent_in_the_books_goes_up() -> None:
    for index in range(40):
        resolved = world_store(SEED, index, MONDAY, 1, ON).source["resolved"]
        costs = resolved["other_costs"]
        if resolved["fixed_costs"]["rent_cents"] and 3 <= costs["lease_month"] <= 4:
            if costs["rise_bps"]:
                break
    _, observed, _ = lived(ON, index)
    rents = {p.day: p.cents for p in observed.postings if p.reference.startswith("landlord/")}
    rents = {day: cents for day, cents in rents.items() if cents}
    margin_free = other_costs(SEED, f"store-{index}", 0.0)
    for day, cents in rents.items():
        usual = resolved["fixed_costs"]["rent_cents"]
        assert cents == rent_now(margin_free, usual, MONDAY, day)
    assert len(set(rents.values())) == 2


def test_a_longer_run_begins_the_same() -> None:
    index = with_a_loan()
    (_, short, _), (_, long, _) = lived(ON, index, 70), lived(ON, index, 100)
    end = max(p.day for p in short.postings)

    def begins(observed: object) -> list:
        return [(p.reference, p.kind, p.cents) for p in observed.postings if p.day <= end]

    assert begins(short) == begins(long)
