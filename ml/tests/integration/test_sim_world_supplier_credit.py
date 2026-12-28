"""Stores that buy on credit, and suppliers who cut it (ml/docs/world/SUPPLIER-CREDIT.md)."""

import json
from collections import defaultdict
from dataclasses import replace
from datetime import date, timedelta

import pytest
from test_sim_world_collections import PROPOSED

from jambo_ml.simulate import assembly, assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.supplier_credit import SupplierCredit, weeks_ahead

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
OFF = replace(
    PROPOSED,
    collections=True,
    catalog_habits=True,
    owner_habits=True,
    supplier_habits=True,
    fixed_costs=True,
)
ON = replace(OFF, supplier_credit=True)
# A supplier with little patience, and an owner who spends a lot ahead.
STRICT = SupplierCredit(limit_weeks=100.0, cash_after=1, stop_after=6, trust_days=90)
SMALL = 14  # few shoppers, so a year is quick


def lived(options: WorldOptions, index: int = SMALL, days: int = 60) -> tuple:
    scenario = world_store(SEED, index, MONDAY, days, options)
    ((observed, hidden),) = run_stores(run_id="synthetic-v1-test", scenarios=[scenario])
    return scenario.source["resolved"], observed, hidden


def rows(observed: object) -> list:
    return [observed.purchase_orders, observed.postings, observed.cash, observed.sales]


def test_an_owner_who_spends_nothing_ahead_does_what_they_always_did() -> None:
    index = next(n for n in range(100) if not weeks_ahead(SEED, world_id(n)))
    (_, before, _), (resolved, after, _) = lived(OFF, index, 30), lived(ON, index, 30)
    assert resolved["supplier_credit"]["weeks_ahead"] == 0
    assert rows(before) == rows(after)


def world_id(index: int) -> str:
    return f"store-{index}"


def test_the_manifest_says_what_was_drawn() -> None:
    off, on = (
        dict(world_store(SEED, 3, MONDAY, 1, options).source["resolved"]) for options in (OFF, ON)
    )
    drawn = on.pop("supplier_credit")
    assert on == off
    assert set(drawn) == {"weeks_ahead", "expected_buying_cents", "rules"}
    assert set(drawn["expected_buying_cents"]) <= set(drawn["rules"])
    assert all(cents > 0 for cents in drawn["expected_buying_cents"].values())
    json.dumps(drawn)


def poor(patch: pytest.MonkeyPatch) -> None:
    """A store that opens with a thousand dollars for stock."""
    patch.setattr(assembly, "opening_cash_cents", lambda _: 100_000)
    patch.setattr(assembly, "CASH_UNITS_OF_EACH_SIZE", 0)


@pytest.fixture(scope="module")
def strict_year() -> tuple:
    with pytest.MonkeyPatch.context() as patch:
        poor(patch)
        patch.setattr(assembly_back_office, "weeks_ahead", lambda *_: 12.0)
        patch.setattr(assembly_back_office, "supplier_credit", lambda *_: STRICT)
        return lived(ON, days=300)


def test_spending_ahead_makes_bills_late(
    strict_year: tuple, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, with_credit, _ = strict_year
    poor(monkeypatch)
    _, without, _ = lived(OFF, days=300)

    def late(observed: object) -> int:
        paid = {p.reference: p.day for p in observed.postings if p.kind == "payment"}
        bills = [p for p in observed.postings if p.kind == "invoice"]
        return sum(paid.get(p.reference, date.max) > p.due_day for p in bills)

    assert late(with_credit) > late(without)


def test_a_supplier_who_waits_too_long_gets_no_orders_and_then_wants_cash(
    strict_year: tuple,
) -> None:
    """Worked out again from the store's books alone, and held against its orders."""
    _, observed, _ = strict_year
    paid = {p.reference: p.day for p in observed.postings if p.kind == "payment"}
    bills = defaultdict(list)
    for p in observed.postings:
        if p.kind == "invoice" and "/receipt/" in p.reference:
            bills[p.reference.split("/receipt/")[0]].append(p)
    orders = defaultdict(list)
    for order in observed.purchase_orders:
        orders[order.supplier_id, order.day].append(order.order_id)
    on_cash, stopped = set(), 0
    last_day = max(row.day for row in observed.store_days)
    for supplier_id, theirs in bills.items():
        last_late, day = None, MONDAY
        while day <= last_day:
            open_since = [
                p.due_day for p in theirs if p.day <= day < paid.get(p.reference, date.max)
            ]
            late = (day - min(open_since)).days if open_since else 0
            tonight = orders.get((supplier_id, day), [])
            if late >= STRICT.stop_after:
                stopped += 1
                assert not tonight, (supplier_id, day)
            elif late >= STRICT.cash_after or (
                last_late is not None and (day - last_late).days < STRICT.trust_days
            ):
                on_cash.update(tonight)
            if late >= STRICT.cash_after:
                last_late = day
            day += DAY
    assert stopped, "no supplier ever stopped, so this proves nothing"
    due_at_once = 0
    for theirs in bills.values():
        for p in theirs:
            if any(p.reference.split("/receipt/")[1].startswith(f"{o}/") for o in on_cash):
                assert p.due_day == p.day
                due_at_once += 1
    assert due_at_once, "nothing was bought for cash, so this proves nothing"
