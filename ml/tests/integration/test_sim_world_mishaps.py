"""What breaks reaches the books and the door of a run."""

from dataclasses import replace
from datetime import date, timedelta

from jambo_ml.simulate.assembly import WorldOptions, closed_days, world_store
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world import mishaps as rule

FIRST = date(2026, 1, 5)
DAYS = 120
OFF = WorldOptions(fixed_costs=True, buying=True)
ON = replace(OFF, mishaps=True)


def test_the_bills_are_in_the_books_on_their_day_and_the_shut_days_have_no_sale() -> None:
    bills = shut = 0
    for index in range(10):
        scenario = world_store(42, index, FIRST, DAYS, ON)
        shop = scenario.store.store_id
        ((observed, _),) = run_stores(run_id="mishaps", scenarios=[scenario])
        plan = rule.mishaps(42, shop)
        days = [FIRST + timedelta(days=n) for n in range(DAYS)]
        rent = scenario.back_office.fixed_costs.rent_cents
        due = [
            (day, cents)
            for day in days
            for _, cents in rule.repair_bills(plan, 42, shop, day, rent_cents=rent)
        ]
        booked = [
            (p.day, p.cents)
            for p in observed.postings
            if p.kind == "invoice" and p.reference.startswith("premises/")
        ]
        assert sorted(booked) == sorted(due)
        gone = {day for day in days if rule.is_shut(plan, 42, shop, day)}
        assert gone <= scenario.closed_days
        assert gone >= scenario.closed_days - closed_days(42, scenario.store, FIRST, DAYS, OFF)
        assert not gone & {row.day for row in observed.sales}
        bills, shut = bills + len(booked), shut + len(gone)
    assert bills >= 5


def test_the_rent_is_lower_by_a_usual_year_of_it() -> None:
    before, now = (world_store(42, 0, FIRST, 1, options) for options in (OFF, ON))
    old, new = (shop.back_office.fixed_costs for shop in (before, now))
    plan = rule.mishaps(42, now.store.store_id)
    assert new.rent_cents == rule.rent_without(plan, old.rent_cents) < old.rent_cents
    assert new.wages_cents == old.wages_cents
