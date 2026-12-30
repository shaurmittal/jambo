"""Owners who refill carefully (ml/docs/world/CAREFUL-REFILLS.md)."""

from dataclasses import replace
from datetime import date, timedelta
from statistics import median

import pytest

from jambo_ml.simulate.world.buying import Buyer, Line, plan
from jambo_ml.simulate.world.careful_refills import (
    CarefulRefills,
    ItemSales,
    careful_refills,
    fast_items,
    most_to_order,
)
from jambo_ml.simulate.world.merchant import Snapshot, Terms

RULE = CarefulRefills(proof_days=14, fast_is=2.0, times_usual=1.5)
D = date(2026, 3, 1)
OWNER = Buyer(1, 0, 1, 0)
SELLER = Line(Snapshot("s/a", D, 2, 0, 8, 0, 10**6, in_stock_days_28d=7), Terms(100))


def item(name: str, earlier: int, later: int) -> ItemSales:
    return ItemSales(name, "black", earlier, later)


def fast(*items: ItemSales, rule: CarefulRefills = RULE) -> set[str]:
    return {style for style, _ in fast_items(rule, items)}


def ordered(line: Line) -> int:
    decided = plan(1, "s", D, [line], OWNER, cash_cents=10**6, due_cents=0, reserved_cents=0)
    return sum(order.units for order in decided.orders)


# --- What sells fast ---


def test_one_good_week_is_not_enough() -> None:
    slow = [item(f"slow-{n}", 0, 0) for n in range(3)]
    assert fast(item("steady", 5, 5), item("new-craze", 0, 9), item("over", 9, 0), *slow) == {
        "steady"
    }


def test_what_sold_out_has_not_slowed_down() -> None:
    slow = [item(f"slow-{n}", 0, 0) for n in range(3)]
    gone, half, thin = (
        ItemSales(name, "black", 9, 0, empty)
        for name, empty in (("gone", 1.0), ("half", 0.5), ("thin", 0.4))
    )
    assert fast(gone, half, thin, *slow) == {"gone", "half"}
    # An empty shelf by itself proves nothing.
    assert fast(ItemSales("never-sold", "black", 0, 0, 1.0), *slow) == set()


@pytest.mark.parametrize("empty", [-0.1, 1.1, float("nan")])
def test_the_empty_part_of_a_shelf_is_a_share(empty: float) -> None:
    with pytest.raises(ValueError, match="empty part"):
        ItemSales("a", "black", 1, 1, empty)


def test_in_a_busy_store_all_that_sell_steadily_are_fast() -> None:
    assert fast(*(item(f"s{n}", 6, 6) for n in range(4))) == {"s0", "s1", "s2", "s3"}


def test_in_a_quiet_store_the_best_sellers_are_fast() -> None:
    # Nothing sells two a week in the first store, and one unit in each half does it there.
    quiet = [item("best", 1, 1), item("a", 0, 1), item("b", 0, 0)]
    assert fast(*quiet) == {"best"}
    assert fast(*quiet, *(item(f"busy-{n}", 9, 9) for n in range(9))) >= {"busy-0"}
    assert "best" not in fast(*quiet, *(item(f"busy-{n}", 9, 9) for n in range(9)))


def test_nothing_sold_is_never_fast() -> None:
    assert fast() == set()
    assert fast(item("a", 0, 0), item("b", 0, 0)) == set()


def test_more_sales_never_make_an_item_slow_and_the_order_does_not_matter() -> None:
    others = [item("b", 3, 1), item("c", 2, 4), item("d", 0, 2)]
    was_fast = False
    for units in range(12):
        items = [item("a", units, units), *others]
        now = "a" in fast(*items)
        assert now >= was_fast
        assert fast(*items) == fast(*reversed(items))
        was_fast = now
    assert was_fast


def test_an_item_is_a_style_in_a_colour_and_is_listed_once() -> None:
    with pytest.raises(ValueError, match="twice"):
        fast(item("a", 1, 1), item("a", 2, 2))
    with pytest.raises(ValueError, match="whole numbers"):
        item("a", -1, 0)


def test_the_two_halves_are_all_of_the_days() -> None:
    assert RULE.later_days == 7
    assert replace(RULE, proof_days=15).later_days == 7


# --- How many to put back ---


def test_what_was_sold_goes_back_and_no_more() -> None:
    assert most_to_order(sold=3, refilled=1, there_or_coming=4) == 2
    assert most_to_order(sold=3, refilled=3, there_or_coming=4) == 0
    # A supplier's pack can bring more than was sold. The next sales use that up first.
    assert most_to_order(sold=3, refilled=6, there_or_coming=4) == 0


def test_an_empty_shelf_gets_one() -> None:
    assert most_to_order(sold=0, refilled=0, there_or_coming=0) == 1
    assert most_to_order(sold=2, refilled=2, there_or_coming=-1) == 1
    with pytest.raises(ValueError, match="whole numbers"):
        most_to_order(sold=1, refilled=-1, there_or_coming=0)


def test_the_limit_is_on_the_order() -> None:
    free = ordered(SELLER)
    assert free > 3
    assert ordered(replace(SELLER, at_most=None)) == free
    assert ordered(replace(SELLER, at_most=3)) == 3
    assert ordered(replace(SELLER, at_most=0)) == 0
    # A limit never makes an order bigger.
    assert ordered(replace(SELLER, at_most=free + 50)) == free


def test_the_supplier_s_packs_still_count() -> None:
    packs = replace(SELLER, terms=Terms(100, pack=6, minimum=6), at_most=1)
    assert ordered(packs) == 6


def test_a_first_buy_does_not_go_by_the_limit() -> None:
    new = Line(Snapshot("s/n", D, 0, 0, 0, 0, 10**6), Terms(100), D + timedelta(days=7))
    assert ordered(new) > 0
    assert ordered(replace(new, at_most=0)) == ordered(new)


@pytest.mark.parametrize("limit", [-1, 1.0, True])
def test_a_limit_is_a_whole_number(limit: object) -> None:
    with pytest.raises(ValueError, match="limit"):
        replace(SELLER, at_most=limit)


# --- What an owner draws ---


def test_owners_differ_and_two_weeks_are_usual() -> None:
    drawn = [careful_refills(42, f"store-{n}") for n in range(2000)]
    careful = [rule for rule in drawn if rule is not None]
    assert 0.08 < 1 - len(careful) / len(drawn) < 0.12
    assert 13 <= median(rule.proof_days for rule in careful) <= 18
    assert all(7 <= rule.proof_days <= 42 for rule in careful)
    assert all(0.5 <= rule.fast_is <= 4 and 1 <= rule.times_usual <= 2.5 for rule in careful)
    assert drawn[:20] == [careful_refills(42, f"store-{n}") for n in range(20)]
    assert drawn[:20] != [careful_refills(43, f"store-{n}") for n in range(20)]
    with pytest.raises(ValueError, match="identity"):
        careful_refills(42, " ")


@pytest.mark.parametrize(
    "change",
    [{"proof_days": 1}, {"proof_days": 7.0}, {"fast_is": 0}, {"times_usual": float("nan")}],
)
def test_impossible_rules_are_refused(change: dict[str, object]) -> None:
    with pytest.raises(ValueError, match="impossible"):
        replace(RULE, **change)
