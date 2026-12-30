"""Rent and wages: who owes what and when."""

from collections import defaultdict
from dataclasses import replace
from datetime import date, timedelta
from itertools import combinations
from statistics import mean

import pytest

from jambo_ml.simulate.world.business import Store, business
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.catalog_habits import catalog_habits
from jambo_ml.simulate.world.commitments import PurchaseLedger
from jambo_ml.simulate.world.fixed_costs import (
    FixedCosts,
    bills,
    closes_down,
    expected_margin,
    fixed_costs,
    out_of_pocket,
)
from jambo_ml.simulate.world.shopper import Preferences, preferences

START = date(2026, 1, 5)
SOME = FixedCosts(
    rent_cents=300_000,
    rent_day=1,
    wages_cents=100_000,
    pay_every=14,
    payday_phase=3,
    set_aside=0.5,
    months_in_bank=3,
    own_money_months=2,
    patience_days=45,
)


def a_store(seed: int, index: int) -> tuple[Store, tuple[Variant, ...], Preferences]:
    store = business(seed, index)
    return store, catalog(seed, store, START, None), preferences(seed, store)


def many() -> list[tuple[FixedCosts, float]]:
    found = []
    for seed in (42, 7, 11, 23):
        for index in range(100):
            store, rows, shoppers = a_store(seed, index)
            found.append(
                (fixed_costs(seed, store, rows, shoppers), expected_margin(store, rows, shoppers))
            )
    return found


def test_a_store_has_one_answer_and_others_have_their_own() -> None:
    store, rows, shoppers = a_store(42, 3)
    assert fixed_costs(42, store, rows, shoppers) == fixed_costs(42, store, rows, shoppers)
    assert len({(c.rent_cents, c.wages_cents, c.set_aside) for c, _ in many()}) == 400


def test_every_draw_has_a_stream_of_its_own() -> None:
    """Two parts with one name would move together."""
    drawn = [
        (c.rent_day == 1, c.pay_every == 7, c.set_aside > 0.5, c.months_in_bank > 3)
        for c, _ in many()
    ]
    for one, other in combinations(range(4), 2):
        with_it = mean(row[other] for row in drawn if row[one])
        without = mean(row[other] for row in drawn if not row[one])
        assert abs(with_it - without) < 0.2


def test_some_stores_pay_no_rent_and_some_no_wages() -> None:
    found = [costs for costs, _ in many()]
    assert 0.05 < mean(costs.rent_cents == 0 for costs in found) < 0.16
    assert 0.18 < mean(costs.wages_cents == 0 for costs in found) < 0.33
    assert 0.6 < mean(costs.rent_day == 1 for costs in found) < 0.8


def test_no_owner_plans_to_lose_money() -> None:
    """Never more than the margin the owner expects, a cent or a round rent apart."""
    for costs, weekly in many():
        a_year = costs.rent_cents * 12 + costs.wages_cents * 364 / costs.pay_every
        assert a_year <= 52 * weekly + 12 * 500 + 52


def test_the_owner_goes_by_what_they_expect() -> None:
    """A rent is agreed before the first shopper comes in."""
    store, rows, shoppers = a_store(42, 3)
    habits = catalog_habits(42, store.store_id)
    low, high = (replace(habits, traffic_guess=guess) for guess in (0.6, 1.2))
    assert expected_margin(store, rows, shoppers, habits=high) == pytest.approx(
        2 * expected_margin(store, rows, shoppers, habits=low)
    )


def test_the_margin_is_that_of_the_opening_stock() -> None:
    store, rows, shoppers = a_store(42, 3)
    dear, cheap = (
        replace(rows[0], cost_cents=cost, price_cents=price, opening_units=units)
        for cost, price, units in ((1000, 5000, 1), (1000, 2000, 3))
    )
    both = expected_margin(store, (dear, cheap), shoppers)
    assert both == pytest.approx(
        expected_margin(store, (dear,), shoppers) * (4000 + 3 * 1000) / 4 / 4000
    )
    empty = [replace(row, opening_units=0) for row in (dear, cheap)]
    assert expected_margin(store, empty, shoppers) > 0


def test_rent_comes_every_month_and_wages_on_a_beat() -> None:
    store, _, _ = a_store(42, 3)
    days = defaultdict(list)
    for step in range(730):
        day = START + timedelta(days=step)
        for bill in bills(42, store, SOME, day):
            assert bill.kind == "invoice" and bill.day == bill.due == day
            days[bill.reference.rsplit("/", 1)[0]].append((day, bill.cents))
    rent, wages = days["landlord/rent"], days["staff/wages"]
    assert len(rent) == 24
    assert {day.day for day, _ in rent} == {1}
    assert {cents for _, cents in rent} == {300_000}
    gaps = {(b - a).days for (a, _), (b, _) in zip(wages, wages[1:], strict=False)}
    assert gaps == {14}
    assert all(90_000 <= cents <= 110_000 for _, cents in wages)
    assert len({cents for _, cents in wages}) > 40


def test_a_rent_can_be_due_on_another_day() -> None:
    store, _, _ = a_store(42, 3)
    later = replace(SOME, rent_day=17, wages_cents=0)
    days = [START + timedelta(days=n) for n in range(90)]
    assert [day for day in days if bills(42, store, later, day)] == [
        date(2026, 1, 17),
        date(2026, 2, 17),
        date(2026, 3, 17),
    ]


def test_who_pays_every_second_week_pays_twice_as_much() -> None:
    """The beat of the paydays says nothing about what the staff cost in a year."""
    shares = defaultdict(list)
    for costs, weekly in many():
        if costs.wages_cents:
            shares[costs.pay_every].append(costs.wages_cents * 7 / costs.pay_every / weekly)
    assert mean(shares[7]) == pytest.approx(mean(shares[14]), rel=0.15)


def test_a_store_without_costs_gets_no_bills() -> None:
    store, _, _ = a_store(42, 3)
    free = replace(SOME, rent_cents=0, wages_cents=0)
    assert not any(bills(42, store, free, START + timedelta(days=n)) for n in range(400))


def test_two_stores_do_not_share_their_hours() -> None:
    paid = []
    for index in (3, 4):
        store, _, _ = a_store(42, index)
        days = (START + timedelta(days=n) for n in range(100))
        paid.append([b.cents for day in days for b in bills(42, store, SOME, day)][1:])
    assert paid[0] != paid[1]


def test_the_books_take_the_bills_as_they_are() -> None:
    """Owed from the day itself, in what the owner counts as due, and gone once it is paid."""
    store, _, _ = a_store(42, 3)
    book = PurchaseLedger(store.store_id, store.currency, 1_000_000)
    day = date(2026, 2, 1)
    (rent,) = bills(42, store, SOME, day)
    book.post(rent)
    assert book.due_through(day) == book.payable_cents(rent.reference) == 300_000
    book.post(replace(rent, event_id="payment", kind="payment", due=None))
    assert (book.cash_cents, book.due_through(day)) == (700_000, 0)


def test_what_comes_back_earns_nothing() -> None:
    store, rows, shoppers = a_store(42, 3)
    none, half = (replace(shoppers, return_probability=share) for share in (0.0, 0.5))
    assert expected_margin(store, rows, half) == pytest.approx(
        expected_margin(store, rows, none) / 2
    )


def test_an_owner_can_help_out() -> None:
    """Nothing is owed any more, and the store has not paid for it."""
    store, _, _ = a_store(42, 3)
    book = PurchaseLedger(store.store_id, store.currency, 1_000)
    day = date(2026, 2, 1)
    (rent,) = bills(42, store, SOME, day)
    book.post(rent)
    book.post(out_of_pocket(rent))
    assert (book.cash_cents, book.due_through(day)) == (1_000, 0)
    with pytest.raises(ValueError, match="only helps out with"):
        out_of_pocket(replace(rent, reference="supplier-1/receipt/x"))
    with pytest.raises(ValueError, match="only helps out with"):
        out_of_pocket(replace(rent, kind="payment", due=None))


def test_what_an_owner_keeps_back() -> None:
    assert SOME.set_aside_cents == 200_000
    assert replace(SOME, set_aside=0).set_aside_cents == 0


def test_a_store_opens_with_months_of_its_costs_in_the_bank() -> None:
    wages_a_month = 100_000 * 365 / 12 / 14
    assert SOME.opening_reserve_cents == round(3 * (300_000 + wages_a_month))
    assert replace(SOME, rent_cents=0, wages_cents=0).opening_reserve_cents == 0
    months = [costs.months_in_bank for costs, _ in many()]
    assert 0 <= min(months) < 0.2 and 5.8 < max(months) <= 6


def test_half_of_the_owners_cannot_help_out() -> None:
    found = [costs for costs, _ in many()]
    assert 0.42 < mean(costs.own_money_cents == 0 for costs in found) < 0.58
    assert {costs.own_money_months for costs in found if costs.own_money_months < 1} == {0}
    assert 30 <= min(c.patience_days for c in found) < max(c.patience_days for c in found) <= 90
    assert SOME.own_money_cents == round(2 * (300_000 + 100_000 * 365 / 12 / 14))


def test_a_store_closes_once_nobody_waits_any_longer() -> None:
    due = date(2026, 2, 1)
    assert not closes_down(SOME, date(2026, 6, 1), None)
    late = [day for day in range(100) if closes_down(SOME, due + timedelta(days=day), due)]
    assert late == list(range(45, 100))


@pytest.mark.parametrize(
    "wrong",
    [
        {"rent_cents": -1},
        {"wages_cents": 1.5},
        {"rent_day": 0},
        {"rent_day": 29},
        {"pay_every": 0},
        {"payday_phase": 14},
        {"set_aside": 1.1},
        {"months_in_bank": -1},
        {"own_money_months": -1},
        {"patience_days": 0},
    ],
)
def test_impossible_costs_are_refused(wrong: dict[str, object]) -> None:
    with pytest.raises(ValueError, match="impossible fixed costs"):
        replace(SOME, **wrong)


def test_rows_of_another_store_are_refused() -> None:
    store, rows, shoppers = a_store(42, 3)
    with pytest.raises(ValueError, match="rows of one store"):
        fixed_costs(42, business(42, 4), rows, shoppers)
    with pytest.raises(ValueError, match="rows of one store"):
        fixed_costs(42, store, (), shoppers)
