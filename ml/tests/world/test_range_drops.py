"""An owner may drop slow items. Off, a style stays in the range for ever."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from random import Random

import pytest

from jambo_ml.simulate.world.buying import Buyer, Line, Plan, plan
from jambo_ml.simulate.world.merchant import Snapshot, Terms
from jambo_ml.simulate.world.range_drops import (
    KEEPS,
    LOOKS_BACK_DAYS,
    PER_ARRIVAL,
    DropRule,
    RangeItem,
    drop_rule,
    drops,
    is_review,
)

D = date(2026, 6, 1)
ONE_FOR_ONE = DropRule(per_arrival=1.0, taste=0.0, phase=0)
T = Terms(100)


def a_range(*sold: int, days: int = 91) -> list[RangeItem]:
    return [RangeItem(f"style-{n}", "blue", days, units) for n, units in enumerate(sold)]


def dropped(items: list[RangeItem], rule: DropRule = ONE_FOR_ONE, arrived: int | None = 1) -> set:
    return {style for style, _ in drops(1, "s", D, rule, items, arrived=arrived)}


# --- When ---


def test_a_store_with_collections_looks_at_its_range_when_one_arrives() -> None:
    year = [D + timedelta(days=n) for n in range(365)]
    assert is_review(ONE_FOR_ONE, D, arrived=3)
    assert not any(is_review(ONE_FOR_ONE, day, arrived=0) for day in year)


def test_a_store_without_collections_looks_every_13_weeks_on_days_of_its_own() -> None:
    year = [D + timedelta(days=n) for n in range(365)]
    for phase in (0, 40, 90):
        rule = replace(ONE_FOR_ONE, phase=phase)
        days = [day for day in year if is_review(rule, day, arrived=None)]
        assert len(days) in (4, 5)
        assert all((b - a).days == 91 for a, b in zip(days, days[1:], strict=False))
    assert not is_review(ONE_FOR_ONE, days[0], arrived=None)


# --- What ---


def test_what_sold_least_goes_first_and_one_goes_for_each_that_comes() -> None:
    items = a_range(9, 1, 30, 50, 0, 70, 4, 60, 80, 90, 95, 99)
    assert dropped(items, arrived=1) == {"style-4"}
    assert dropped(items, arrived=3) == {"style-4", "style-1", "style-6"}
    assert dropped(items, arrived=0) == set()


def test_an_owner_who_never_drops_never_drops() -> None:
    never = replace(ONE_FOR_ONE, per_arrival=0.0)
    items = a_range(*range(30))
    assert dropped(items, never, 9) == dropped(items, never, None) == set()


def test_half_of_an_odd_number_is_drawn_and_right_on_average() -> None:
    half, items = replace(ONE_FOR_ONE, per_arrival=0.5), a_range(*range(40))
    counts = Counter(
        len(drops(1, "s", D + timedelta(days=n), half, items, arrived=3)) for n in range(400)
    )
    assert set(counts) == {1, 2} and 150 < counts[1] < 250


def test_without_collections_a_few_go_at_each_look() -> None:
    items = a_range(*range(100))
    assert len(dropped(items, arrived=None)) == 5
    assert len(dropped(items, replace(ONE_FOR_ONE, per_arrival=0.5), None)) in (2, 3)


def test_what_is_new_gets_eight_weeks() -> None:
    items = [*a_range(20, 30, 40, 50, 60, 70, 80), RangeItem("new", "blue", 55, 0)]
    assert "new" not in dropped(items, arrived=2)
    assert "new" in dropped([*items[:-1], RangeItem("new", "blue", 56, 0)], arrived=2)


def test_a_short_time_on_sale_counts_as_a_short_time() -> None:
    """Ten in eight weeks is more than twelve in thirteen."""
    items = [*a_range(12, 50, 60, 70, 80, 90, 99), RangeItem("new", "blue", 56, 10)]
    assert dropped(items, arrived=1) == {"style-0"}


def test_the_better_half_and_the_last_few_always_stay() -> None:
    items = a_range(*range(20))
    assert dropped(items, arrived=50) == {f"style-{n}" for n in range(10)}
    few = a_range(*range(KEEPS + 1))
    assert dropped(few, arrived=50) == {"style-0"}
    assert dropped(few[:KEEPS], arrived=50) == set()


def test_a_taste_changes_which_ones_and_not_how_many() -> None:
    items = a_range(*range(3, 43))
    fond = [
        drops(seed, "s", D, replace(ONE_FOR_ONE, taste=1.0), items, arrived=5) for seed in range(60)
    ]
    assert {len(found) for found in fond} == {5}
    assert len(set(fond)) > 40
    # The owner likes an item or does not. It is not another opinion every season.
    again = drops(3, "s", D + timedelta(days=91), replace(ONE_FOR_ONE, taste=1.0), items, arrived=5)
    assert again == fond[3]


def test_the_order_of_the_records_does_not_matter() -> None:
    rng = Random(1)
    rule = replace(ONE_FOR_ONE, taste=0.6)
    for _ in range(50):
        items = [RangeItem(f"style-{n}", c, 91, rng.randint(0, 4)) for n in range(15) for c in "ab"]
        found = drops(1, "s", D, rule, items, arrived=6)
        rng.shuffle(items)
        assert drops(1, "s", D, rule, items, arrived=6) == found


def test_impossible_records_are_refused() -> None:
    for bad in ((0, 1), (LOOKS_BACK_DAYS + 1, 1), (91, -1), (91.0, 1)):
        with pytest.raises(ValueError, match="range item"):
            RangeItem("style-0", "blue", *bad)
    twice = [*a_range(1, 2, 3), *a_range(1)]
    with pytest.raises(ValueError, match="twice"):
        drops(1, "s", D, ONE_FOR_ONE, twice, arrived=1)
    with pytest.raises(ValueError, match="drop rule"):
        replace(ONE_FOR_ONE, per_arrival=1.5)


# --- What a store draws ---


def test_every_kind_of_owner_is_drawn() -> None:
    rules = [drop_rule(42, f"store-{n}") for n in range(900)]
    kinds = Counter(rule.per_arrival for rule in rules)
    assert set(kinds) == set(PER_ARRIVAL) == {0.0, 0.5, 1.0}
    assert min(kinds.values()) > 240
    assert min(r.taste for r in rules) < 0.05 and max(r.taste for r in rules) > 0.95
    assert len({r.phase for r in rules}) == LOOKS_BACK_DAYS
    assert drop_rule(42, "store-1") == drop_rule(42, "store-1") != drop_rule(7, "store-1")
    with pytest.raises(ValueError, match="store"):
        drop_rule(42, " ")


# --- What the owner then does ---


def seen(sold: int, recorded: int = 0, quiet: int = 0) -> Snapshot:
    return Snapshot("s/style-0/blue/9", D, recorded, 0, sold, quiet, 10**9, 28)


def tonight(line: Line) -> Plan:
    owner = Buyer(1, 0, 2, 0, launch_buffer_days=14)
    return plan(1, "s", D, [line], owner, cash_cents=10**9, due_cents=0, reserved_cents=0)


def test_a_dropped_item_is_never_ordered_again() -> None:
    assert not Line(seen(28), T).dropped
    for sold in (0, 1, 28):
        assert tonight(Line(seen(sold), T)).orders
        made = tonight(Line(seen(sold), T, dropped=True))
        assert not made.orders and not made.unfunded
    # Also when it never came: a launch that could not be paid for and was given up.
    late = Line(seen(0), T, announced_launch=D - timedelta(days=60))
    assert tonight(late).orders and not tonight(replace(late, dropped=True)).orders


def test_a_dropped_item_that_was_too_dear_is_not_waiting_for_money() -> None:
    poor = Line(replace(seen(28), budget_cents=10), T)
    assert tonight(poor).unfunded and not tonight(replace(poor, dropped=True)).unfunded


def test_what_is_left_is_still_counted_and_marked_down() -> None:
    marked = 0
    for style in range(20):
        slow = replace(seen(0, recorded=5, quiet=90), variant_id=f"s/style-{style}/blue/9")
        kept, gone = tonight(Line(slow, T)), tonight(Line(slow, T, dropped=True))
        assert gone.discounts == kept.discounts and gone.recounts == kept.recounts != ()
        marked += bool(gone.discounts)
    assert marked > 5
    assert tonight(Line(seen(3, recorded=-1), T, dropped=True)).recounts


def test_dropped_is_yes_or_no() -> None:
    with pytest.raises(ValueError, match="dropped"):
        Line(seen(1), T, dropped=1)


def test_a_place_that_is_empty_already_saves_an_old_shoe() -> None:
    items = a_range(*range(20))
    all_go = drops(1, "s", D, ONE_FOR_ONE, items, arrived=5)
    fewer = drops(1, "s", D, ONE_FOR_ONE, items, arrived=5, room=2)
    assert len(all_go) == 5 and len(fewer) == 3 and set(fewer) < set(all_go)
    assert drops(1, "s", D, ONE_FOR_ONE, items, arrived=5, room=5) == ()
    assert drops(1, "s", D, ONE_FOR_ONE, items, arrived=5, room=9) == ()
