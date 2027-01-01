"""Whom an owner pays first, and who keeps their boxes, in a run (world/pays_first.py)."""

from collections import defaultdict
from dataclasses import replace
from datetime import date, timedelta

import pytest
from test_sim_world_supplier_credit import MONDAY, ON, lived, poor, rows

from jambo_ml.simulate import assembly, assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.world.fixed_costs import FixedCosts
from jambo_ml.simulate.world.pays_first import PaysFirst
from jambo_ml.simulate.world.supplier_credit import SupplierCredit

DAY = timedelta(days=1)
PICKS = replace(ON, one_shipment=True, supplier_kinds=True, pays_first=True)
DAYS = 240
SEVERAL_BRANDS = 16  # a small shop that buys from three of them
DEAR = 5.5  # times the rent and the wages, and an owner who has no money of their own
# An owner who keeps money for one brand and lets the others wait for three weeks.
OWNER = PaysFirst(main_brands=1, looks_ahead_days=14, lets_wait_days=21)
TRUST = SupplierCredit(limit_weeks=100.0, cash_after=8, stop_after=200, trust_days=30)


def a_poor_shop(owner: PaysFirst | None, seen: list[frozenset[str]] | None = None) -> tuple:
    """seen: gets, for each evening, the brands that the owner pays on their day."""
    with pytest.MonkeyPatch.context() as patch:
        poor(patch)
        usual = assembly.fixed_costs

        def dear(*args: object, **more: object) -> FixedCosts:
            costs = usual(*args, **more)
            return replace(
                costs,
                rent_cents=round(costs.rent_cents * DEAR),
                wages_cents=round(costs.wages_cents * DEAR),
                set_aside=0.0,
                patience_days=900,
            )

        patch.setattr(assembly, "fixed_costs", dear)
        patch.setattr(assembly_back_office, "weeks_ahead", lambda *_: 12.0)
        patch.setattr(assembly_back_office, "pays_first", lambda *_: owner)
        patch.setattr(assembly_back_office, "trust_of_its_kind", lambda *_: TRUST)
        if seen is not None:
            decide = assembly_back_office.waits_tonight

            def noted(*args: object, **more: object) -> frozenset[str]:
                seen.append(more["on_time"])
                return decide(*args, **more)

            patch.setattr(assembly_back_office, "waits_tonight", noted)
        return lived(PICKS, SEVERAL_BRANDS, days=DAYS)


@pytest.fixture(scope="module")
def picking() -> tuple:
    return a_poor_shop(OWNER)


@pytest.fixture(scope="module")
def as_it_lies() -> tuple:
    return a_poor_shop(None)


def days_late(observed: object, main: set[str]) -> tuple[float, float]:
    """How late the bills of the main brand are paid on average, and those of the others."""
    last = max(row.day for row in observed.store_days)
    paid = {p.reference: p.day for p in observed.postings if p.kind == "payment"}
    late = {True: [], False: []}
    for p in observed.postings:
        if p.kind == "invoice" and "/receipt/" in p.reference and p.due_day <= last:
            waited = (paid.get(p.reference, last) - p.due_day).days
            late[p.reference.split("/receipt/")[0] in main].append(max(0, waited))
    return tuple(sum(late[one]) / len(late[one]) for one in (True, False))


def test_it_is_off_and_needs_suppliers_who_give_credit() -> None:
    assert not WorldOptions().pays_first
    with pytest.raises(ValueError, match="needs supplier_credit"):
        world_store(42, 3, MONDAY, 1, replace(PICKS, supplier_credit=False))


def test_the_manifest_says_what_was_drawn() -> None:
    drawn = world_store(42, 3, MONDAY, 1, PICKS).source["resolved"]
    assert set(drawn["pays_first"]) == {"rule", "lives_on"}
    plain = world_store(42, 3, MONDAY, 1, replace(PICKS, pays_first=False)).source["resolved"]
    assert "pays_first" not in plain
    before, now = (one["supplier_credit"]["rules"] for one in (plain, drawn))
    assert set(before) == set(now)
    for name, rule in now.items():
        same = drawn["supplier_kinds"][name]["kind"] == "badly run"
        assert (rule == before[name]) is same, name
        assert rule["limit_weeks"] == before[name]["limit_weeks"]


def test_a_shop_with_money_for_everybody_is_as_before() -> None:
    (_, before, _), (_, after, _) = lived(replace(PICKS, pays_first=False), 3), lived(PICKS, 3)
    # The bills of one evening may be written down in another order.
    (orders, bills, cash, sales), (orders_now, bills_now, cash_now, sales_now) = (
        rows(observed) for observed in (before, after)
    )
    assert (orders, sales) == (orders_now, sales_now)
    assert [row.cash_cents for row in cash] == [row.cash_cents for row in cash_now]
    paid, paid_now = (
        {(p.day, p.kind, p.reference, p.cents) for p in some} for some in (bills, bills_now)
    )
    assert paid == paid_now


def test_the_small_ones_wait_longest(picking: tuple, as_it_lies: tuple) -> None:
    main = set(picking[0]["pays_first"]["lives_on"])
    assert len(main) == 1
    first, others = days_late(picking[1], main)
    _, others_before = days_late(as_it_lies[1], main)
    assert others > others_before
    assert others > first


def paid_shortly_before(observed: object, days: int = 7) -> int:
    """The bills of suppliers that were paid in the days before a payday without the money."""
    paid = {p.reference: p.day for p in observed.postings if p.kind == "payment"}
    missed = [
        p.due_day
        for p in observed.postings
        if p.kind == "invoice"
        and p.reference.startswith("staff/")
        and paid.get(p.reference) != p.due_day
    ]
    evenings = [day for name, day in paid.items() if "/receipt/" in name]
    return sum(any(0 <= (due - day).days <= days for due in missed) for day in evenings)


def test_the_money_for_the_wages_does_not_go_to_a_supplier(
    picking: tuple, as_it_lies: tuple
) -> None:
    assert paid_shortly_before(as_it_lies[1]) > 10
    assert paid_shortly_before(picking[1]) == 0


def test_whoever_keeps_boxes_is_paid_like_a_main_brand(picking: tuple) -> None:
    seen: list[frozenset[str]] = []
    _, observed, _ = a_poor_shop(OWNER, seen)
    assert rows(observed) == rows(picking[1])
    main = set(picking[0]["pays_first"]["lives_on"])
    assert all(main <= on_time for on_time in seen)
    assert any(on_time == main for on_time in seen)
    assert any(on_time > main for on_time in seen)


def test_nothing_comes_from_a_brand_that_waits_for_its_money(picking: tuple) -> None:
    """Worked out again from the store's books alone, and held against what came in."""
    _, observed, hidden = picking
    paid = {p.reference: p.day for p in observed.postings if p.kind == "payment"}
    bills, came = defaultdict(list), defaultdict(set)
    for p in observed.postings:
        if p.kind == "invoice" and "/receipt/" in p.reference:
            supplier_id, delivery_id = p.reference.split("/receipt/")
            bills[supplier_id].append(p)
            came[supplier_id].add((p.day, delivery_id))
    checked = 0
    for supplier_id, theirs in bills.items():
        for day, _ in came[supplier_id]:
            evening = day - DAY
            open_since = [
                p.due_day for p in theirs if p.day <= evening < paid.get(p.reference, date.max)
            ]
            assert not open_since or (evening - min(open_since)).days < TRUST.cash_after
            checked += 1
    assert checked
    planned = {row.delivery_id: row.arrives_day for row in hidden.delivery_plans}
    kept = [
        (day - planned[name]).days
        for theirs in came.values()
        for day, name in theirs
        if day != planned[name]
    ]
    assert kept, "no box was ever kept back, so this proves nothing"
    assert min(kept) > 0  # a box never comes earlier for it


def waits_beside_the_money(observed: object) -> set[str]:
    """The suppliers of whom a bill was late on an evening with enough in the bank to pay it."""
    paid = {p.reference: p.day for p in observed.postings if p.kind == "payment"}
    cash = {row.day: row.cash_cents for row in observed.cash}
    found = set()
    for p in observed.postings:
        if p.kind == "invoice" and "/receipt/" in p.reference:
            waited = (day for day in cash if p.due_day <= day < paid.get(p.reference, date.max))
            if any(cash[day] >= p.cents for day in waited):
                found.add(p.reference.split("/receipt/")[0])
    return found


def test_a_bill_waits_although_there_is_money(picking: tuple, as_it_lies: tuple) -> None:
    """It is kept for the rent, the wages and the brand the shop lives on."""
    main = set(picking[0]["pays_first"]["lives_on"])
    assert waits_beside_the_money(picking[1]) - main
    assert not waits_beside_the_money(as_it_lies[1])
