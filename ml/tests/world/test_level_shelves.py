"""Owners who keep the stock level, and who open with enough money. Off, nothing changes."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from fractions import Fraction
from functools import cache
from statistics import median

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.buying import Buyer, Line, plan
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.catalog_habits import catalog_habits
from jambo_ml.simulate.world.level_shelves import (
    CLEARING_PCT,
    CLEARS_AFTER_DAYS,
    START_WEEKS,
    LevelShelves,
    clearing_cents,
    is_cleared,
    level_shelves,
    puts_one_back,
    start_cents,
    usual_depth,
)
from jambo_ml.simulate.world.merchant import Snapshot, Terms, decide

D = date(2026, 6, 1)
START = date(2026, 1, 5)
SLOW = Terms(100, lead_days=42)
RULE = LevelShelves(1.0, 56, 20, 30.0)


@cache
def rules() -> tuple[LevelShelves, ...]:
    return tuple(level_shelves(seed, f"store-{n}") for seed in (42, 7) for n in range(1500))


# --- What a store draws ---


def test_every_kind_of_owner_is_there_as_often_as_the_paper_says() -> None:
    drawn = rules()
    arrivals = Counter(rule.per_arrival for rule in drawn)
    for share, wanted in ((0.0, 0.1), (0.5, 0.3), (1.0, 0.6)):
        assert arrivals[share] / len(drawn) == pytest.approx(wanted, abs=0.03)
    never = sum(rule.clears_after_days is None for rule in drawn)
    assert never / len(drawn) == pytest.approx(0.1, abs=0.02)


def test_the_ranges_are_used_from_end_to_end() -> None:
    days = [rule.clears_after_days for rule in rules() if rule.clears_after_days is not None]
    assert (min(days), max(days)) == CLEARS_AFTER_DAYS
    paid = [rule.clearing_pct for rule in rules()]
    assert (min(paid), max(paid)) == CLEARING_PCT
    weeks = [rule.start_weeks for rule in rules()]
    assert START_WEEKS[0] <= min(weeks) < 20.2 and 44.5 < max(weeks) <= START_WEEKS[1]
    # Half as many is as likely as twice as many.
    assert median(weeks) == pytest.approx(30, abs=1)


def test_no_draw_follows_from_another() -> None:
    drawn = [rule for rule in rules() if rule.clears_after_days is not None]
    parts = [
        [float(rule.per_arrival) for rule in drawn],
        [float(rule.clears_after_days or 0) for rule in drawn],
        [float(rule.clearing_pct) for rule in drawn],
        [rule.start_weeks for rule in drawn],
    ]
    for i, one in enumerate(parts):
        for other in parts[:i]:
            mean_a, mean_b = sum(one) / len(one), sum(other) / len(other)
            both = sum((a - mean_a) * (b - mean_b) for a, b in zip(one, other, strict=True))
            apart = sum((a - mean_a) ** 2 for a in one) * sum((b - mean_b) ** 2 for b in other)
            assert abs(both / apart**0.5) < 0.08


def test_a_store_keeps_its_draw_and_another_run_has_another() -> None:
    assert level_shelves(42, "store-1") == level_shelves(42, "store-1")
    assert level_shelves(42, "store-1") != level_shelves(7, "store-1")
    with pytest.raises(ValueError, match="store identity"):
        level_shelves(42, " ")


@pytest.mark.parametrize(
    "wrong",
    [
        {"per_arrival": 1.5},
        {"clears_after_days": 0},
        {"clearing_pct": 101},
        {"start_weeks": float("nan")},
    ],
)
def test_an_impossible_owner_is_refused(wrong: dict) -> None:
    with pytest.raises(ValueError, match="impossible"):
        replace(RULE, **wrong)


# --- One back after a single sale (one_back) ---


def seen(sold: int, recorded: int = 0) -> Snapshot:
    return Snapshot("s/a/b/7", D, recorded, 0, sold, 3, 1_000_000, 28)


def bought(snapshot: Snapshot, **own: bool) -> int:
    rule = {"review_days": 1, "skip_probability": 0, "adaptive": True}
    return decide(42, snapshot, SLOW, **rule, **own).order_units


def test_half_of_the_owners_put_one_back_whatever_else_they_drew() -> None:
    stores = [(seed, f"store-{n}") for seed in (42, 7) for n in range(1500)]
    backs = [puts_one_back(*store) for store in stores]
    assert sum(backs) / len(backs) == pytest.approx(0.5, abs=0.03)
    assert backs == [puts_one_back(*store) for store in stores]
    assert backs[:1500] != backs[1500:]
    # As often among the owners who open with much money as among the others.
    rich = [back for back, rule in zip(backs, rules(), strict=True) if rule.start_weeks > 30]
    assert sum(rich) / len(rich) == pytest.approx(0.5, abs=0.04)
    with pytest.raises(ValueError, match="store identity"):
        puts_one_back(42, " ")


def test_a_single_sale_brings_one_back_and_not_the_sales_to_come() -> None:
    assert bought(seen(1)) == 2
    assert bought(seen(1), one_back=True) == 1
    # What is there already is enough.
    assert bought(seen(1, recorded=1)) == 1
    assert bought(seen(1, recorded=1), one_back=True) == 0


@pytest.mark.parametrize("sold", [0, 2, 3, 10])
def test_nothing_changes_for_what_sold_more_or_not_at_all(sold: int) -> None:
    assert bought(seen(sold)) == bought(seen(sold), one_back=True) > 0


def test_the_plan_asks_the_owner_whether_they_put_one_back() -> None:
    owner = Buyer(1, 0, 1, 0, adaptive=True)
    money = {"cash_cents": 1_000_000, "due_cents": 0, "reserved_cents": 0}
    for policy, units in ((owner, 2), (replace(owner, one_back=True), 1)):
        orders = plan(42, "s", D, [Line(seen(1), SLOW)], policy, **money).orders
        assert [order.units for order in orders] == [units]


# --- The first buy of a style nobody has seen sell ---


def first_buy(policy: Buyer, *, belief: float | None = None, sells: bool = False) -> int:
    new = Snapshot("s/new/b/7", D, 0, 0, 0, 0, 10_000_000, 28)
    lines = [Line(new, Terms(100, lead_days=14), D + timedelta(days=14), belief=belief)]
    if sells:
        old = Snapshot("s/old/b/7", D, 500, 0, 28, 0, 10_000_000, 28)
        lines.append(Line(old, Terms(100, lead_days=14)))
    orders = plan(
        1, "s", D, lines, policy, cash_cents=10_000_000, due_cents=0, reserved_cents=0
    ).orders
    return sum(order.units for order in orders if "/new/" in order.variant_id)


def test_an_owner_who_knows_nothing_yet_buys_as_deep_as_the_store_opened() -> None:
    usual = Buyer(7, 0, 6, 0)
    assert first_buy(usual) == 6
    assert first_buy(replace(usual, first_units=Fraction(1))) == 1
    assert first_buy(replace(usual, first_units=Fraction(17, 10))) == 2
    # It is no smaller number for everybody: a store that opened deep buys deep.
    assert first_buy(replace(usual, first_units=Fraction(9))) == 9


def test_a_belief_works_on_it_and_what_the_store_sells_goes_first() -> None:
    owner = Buyer(7, 0, 6, 0, belief_pull=1.0, first_units=Fraction(2))
    assert first_buy(owner, belief=3.0) == 6
    by_sales = replace(owner, first_buy_by_sales=True)
    assert first_buy(by_sales, belief=1.0) == 2
    # One a day, until the first refill can be there.
    known = first_buy(by_sales, belief=1.0, sells=True)
    assert known == first_buy(replace(by_sales, first_units=None), belief=1.0, sells=True) > 14


def test_an_owner_without_these_habits_is_the_one_from_before() -> None:
    assert Buyer(7, 0, 6, 0) == Buyer(7, 0, 6, 0, one_back=False, first_units=None)
    for wrong in ({"one_back": 1}, {"first_units": 2}, {"first_units": Fraction(0)}):
        with pytest.raises(ValueError, match="invalid buyer policy"):
            Buyer(7, 0, 6, 0, **wrong)
    with pytest.raises(ValueError, match="invalid policy"):
        decide(42, seen(1), SLOW, one_back=1)


def row(name: str, units: int, cost: int = 100, launch: date = START) -> Variant:
    return Variant("s", name, "b", 0, "7", "supplier-1", launch, cost, 2 * cost, units)


def test_the_usual_depth_is_that_of_what_is_on_sale_and_counts_the_empty_sizes() -> None:
    later = row("later", 0, launch=START + timedelta(days=1))
    rows = [row("a", 3), row("b", 0), row("c", 1), later]
    assert usual_depth(rows, START) == Fraction(4, 3)
    assert usual_depth([later], START) is None
    assert usual_depth([], START) is None


# --- What is left of a dropped item ---


def test_the_leftovers_leave_on_the_day_and_not_before() -> None:
    days = [is_cleared(RULE, D, D + timedelta(days=n)) for n in range(100)]
    assert days.index(True) == 56 and all(days[56:])
    never = replace(RULE, clears_after_days=None)
    assert not is_cleared(never, D, D + timedelta(days=5000))
    with pytest.raises(ValueError, match="before"):
        is_cleared(RULE, D, D - timedelta(days=1))


def test_leftovers_bring_a_part_of_their_cost() -> None:
    assert clearing_cents(RULE, 1999, 3) == 1199
    assert clearing_cents(RULE, 1999, 0) == 0
    with pytest.raises(ValueError, match="whole numbers"):
        clearing_cents(RULE, 1999, -1)


# --- The money to start with ---


def test_stock_and_money_together_last_the_weeks_the_owner_drew() -> None:
    rows = [row("a", 30, 100), row("b", 10, 300), row("later", 0, 9000, D)]
    # 30 weeks of 10 units at 200 cents, less stock of 6,000 cents.
    assert start_cents(RULE, rows, START, 10) == 60_000 - 6_000
    # Who opens with more on the shelf needs less in the bank, and never less than nothing.
    assert start_cents(RULE, [row("a", 200, 100)], START, 10) == 30_000 - 20_000
    assert start_cents(RULE, [row("a", 999, 100)], START, 10) == 0
    assert start_cents(RULE, [], START, 10) == 0
    with pytest.raises(ValueError, match="expected sales"):
        start_cents(RULE, rows, START, -1)


def test_it_works_on_whole_stores() -> None:
    for index in range(6):
        store = business(42, index)
        habits = catalog_habits(42, store.store_id)
        rows = catalog(42, store, START, None, own_range=True, habits=habits, shop_sizes=True)
        depth = usual_depth(rows, START)
        assert depth is not None and depth > 0.8
        rule = level_shelves(42, store.store_id)
        assert start_cents(rule, rows, START, 1e6) > start_cents(rule, rows, START, 1e3) >= 0
