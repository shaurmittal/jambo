"""The two simple rules for refills, one evening at a time and on lines written by hand."""

from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.assembly_buying_rules import refills
from jambo_ml.simulate.world.buying import Line
from jambo_ml.simulate.world.merchant import Snapshot, Terms

MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
# The 28th evening of a run, on which both rules order.
BLOCK_ENDS = MONDAY + 27 * DAY
RICH = 10_000_000
SINGLE = Terms(1000)


def line(name: str = "a", *, sold: int, terms: Terms = SINGLE, **seen: int) -> Line:
    snapshot = Snapshot(
        variant_id=f"store-1/{name}",
        as_of=BLOCK_ENDS,
        recorded=seen.get("recorded", 0),
        on_order=seen.get("on_order", 0),
        sold_28d=sold,
        days_since_sale=0,
        budget_cents=RICH,
    )
    return Line(snapshot, terms)


def ordered(rule: str, *lines: Line, day: date = BLOCK_ENDS, cash: int = RICH) -> dict[str, int]:
    tonight = [replace(item, visible=replace(item.visible, as_of=day)) for item in lines]
    decided = refills(rule, tonight, day=day, first_day=MONDAY, free_cents=cash)
    return {order.variant_id.removeprefix("store-1/"): order.units for order in decided.orders}


# --- Reorder what sold last month ---


def test_last_month_orders_what_sold_whatever_is_there_or_on_its_way() -> None:
    assert ordered("last_month", line(sold=9)) == {"a": 9}
    assert ordered("last_month", line(sold=9, recorded=50, on_order=70)) == {"a": 9}


def test_last_month_orders_only_on_every_28th_evening() -> None:
    evenings = [
        number
        for number in range(1, 100)
        if ordered("last_month", line(sold=9), day=MONDAY + (number - 1) * DAY)
    ]
    assert evenings == [28, 56, 84]


# --- Keep six weeks of stock ---


@pytest.mark.parametrize(
    ("sold", "recorded", "on_order", "units"),
    [
        (8, 0, 0, 12),  # 8 in four weeks is 12 in six
        (9, 0, 0, 14),  # 13.5, rounded up
        (8, 5, 3, 4),
        (8, 12, 0, 0),
        (8, 0, 12, 0),
        (8, 40, 0, 0),
        (8, -3, 0, 12),  # a record below zero is an empty shelf and not three units owed
    ],
)
def test_six_weeks_of_stock_fills_up_to_the_target(
    sold: int, recorded: int, on_order: int, units: int
) -> None:
    wanted = {"a": units} if units else {}
    item = line(sold=sold, recorded=recorded, on_order=on_order)
    assert ordered("weeks_of_stock", item) == wanted


def test_six_weeks_of_stock_is_looked_at_every_evening() -> None:
    for number in range(40):
        assert ordered("weeks_of_stock", line(sold=8), day=MONDAY + number * DAY) == {"a": 12}


# --- What both have in common ---

RULES = pytest.mark.parametrize("rule", ["last_month", "weeks_of_stock"])


@RULES
def test_nothing_is_ordered_of_what_did_not_sell_and_is_there_or_on_its_way(rule: str) -> None:
    assert ordered(rule, line(sold=0, recorded=3), line("b", sold=0, on_order=2)) == {}


@RULES
def test_an_empty_shelf_with_nothing_on_its_way_gets_the_smallest_order(rule: str) -> None:
    # No sales may only mean that there was nothing to sell. Without this an item that was
    # empty for four weeks would never be ordered again.
    packs = Terms(1000, pack=6, minimum=6)
    empty = line(sold=0)
    below_zero = line("b", sold=0, recorded=-2, terms=packs)
    assert ordered(rule, empty, below_zero) == {"a": 1, "b": 6}


def test_last_month_fills_an_empty_shelf_only_when_four_weeks_are_over() -> None:
    assert ordered("last_month", line(sold=0), day=BLOCK_ENDS - DAY) == {}
    assert ordered("weeks_of_stock", line(sold=0), day=BLOCK_ENDS - DAY) == {"a": 1}


@RULES
def test_what_sells_is_bought_before_an_empty_shelf_is_filled(rule: str) -> None:
    empty, selling = line("a", sold=0), line("b", sold=1)
    (units,) = ordered(rule, selling).values()
    assert ordered(rule, empty, selling, cash=units * 1000) == {"b": units}


@pytest.mark.parametrize(
    ("terms", "units"),
    [
        (Terms(1000, pack=1, minimum=1), 7),
        (Terms(1000, pack=6, minimum=6), 12),
        (Terms(1000, pack=1, minimum=10), 10),
        (Terms(1000, pack=6, minimum=20), 24),  # the minimum is not a whole number of packs
    ],
)
def test_an_order_is_whole_packs_and_at_least_the_minimum(terms: Terms, units: int) -> None:
    assert terms.valid(units)
    assert ordered("last_month", line(sold=7, terms=terms)) == {"a": units}


def test_six_weeks_of_stock_rounds_up_to_packs_too() -> None:
    packs = Terms(1000, pack=6, minimum=6)
    assert ordered("weeks_of_stock", line(sold=8, recorded=11, terms=packs)) == {"a": 6}


@RULES
def test_the_best_seller_is_bought_first_and_a_cheaper_one_after_a_line_that_does_not_fit(
    rule: str,
) -> None:
    best = line("best", sold=20, terms=Terms(100))
    dear = line("dear", sold=10, terms=Terms(5000))
    cheap = line("cheap", sold=2, terms=Terms(100))
    tonight = [cheap, dear, best]
    free = 4000
    decided = refills(rule, tonight, day=BLOCK_ENDS, first_day=MONDAY, free_cents=free)
    assert [order.variant_id for order in decided.orders] == ["store-1/best", "store-1/cheap"]
    assert decided.deferred == ("store-1/dear",)
    spent = sum(order.units * order.terms.unit_cents for order in decided.orders)
    assert decided.cost_cents == spent <= free


@RULES
def test_money_is_spent_to_the_last_cent_and_not_beyond(rule: str) -> None:
    item = line(sold=4)
    (units,) = ordered(rule, item).values()
    assert ordered(rule, item, cash=units * 1000) == {"a": units}
    assert ordered(rule, item, cash=units * 1000 - 1) == {}


@RULES
def test_items_that_sold_the_same_are_taken_by_their_id_whatever_order_they_come_in(
    rule: str,
) -> None:
    items = [line(name, sold=4) for name in ("c", "a", "b")]
    (units,) = ordered(rule, items[0]).values()
    assert ordered(rule, *items, cash=2 * units * 1000) == {"a": units, "b": units}


@RULES
def test_an_item_that_is_not_on_offer_yet_is_not_refilled(rule: str) -> None:
    early = replace(line(sold=5), announced_launch=BLOCK_ENDS + DAY, launch_ordered=True)
    launched = replace(early, announced_launch=BLOCK_ENDS)
    assert ordered(rule, early) == {}
    assert ordered(rule, launched) != {}


@RULES
def test_an_order_has_the_id_the_worlds_owner_would_give_it(rule: str) -> None:
    decided = refills(rule, [line(sold=5)], day=BLOCK_ENDS, first_day=MONDAY, free_cents=RICH)
    (order,) = decided.orders
    assert order.order_id == f"{BLOCK_ENDS}/store-1/a"
    assert (order.variant_id, order.placed, order.terms) == ("store-1/a", BLOCK_ENDS, SINGLE)


@pytest.mark.parametrize("rule", ["owner", "best_guess"])
def test_a_rule_that_is_not_one_of_the_two_is_refused(rule: str) -> None:
    with pytest.raises(ValueError, match=rule):
        refills(rule, [line(sold=5)], day=BLOCK_ENDS, first_day=MONDAY, free_cents=RICH)
