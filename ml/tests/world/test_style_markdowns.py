"""An owner may mark down the whole shoe. Off, each size has a discount of its own."""

from collections import Counter
from collections.abc import Mapping
from dataclasses import replace
from datetime import date, timedelta
from random import Random

import pytest

from jambo_ml.simulate.world.buying import Buyer, Line, Plan, buyer, plan
from jambo_ml.simulate.world.habits import USUAL
from jambo_ml.simulate.world.merchant import Snapshot, Terms
from jambo_ml.simulate.world.style_markdowns import RANGES, StyleMarkdowns, style_markdowns

D = date(2026, 6, 1)
T = Terms(100)
ALWAYS = replace(USUAL, full_price_share=0.0, markdown_bps=(500, 7000))
WHOLE = StyleMarkdowns(quiet_share=0.5, whole_share=1.0)
OWNER = Buyer(1, 0, 0, 0, habits=ALWAYS, style_markdowns=WHOLE)
SIZES = ("7", "8", "9", "10")


def shoe(
    quiet: Mapping[str, int],
    *,
    style: int = 0,
    stock: Mapping[str, int] | None = None,
    marked: Mapping[str, int] | None = None,
    launch: date | None = None,
) -> list[Line]:
    """One shoe with the days since each size last sold."""
    stock, marked = stock or {}, marked or {}
    return [
        Line(
            Snapshot(f"s/style-{style}/blue/{n}", D, stock.get(n, 3), 0, 0, days, 10**9, 28),
            T,
            launch,
            marked_bps=marked.get(n, 0),
        )
        for n, days in quiet.items()
    ]


def tonight(lines: list[Line], policy: Buyer = OWNER, seed: int = 1, day: date = D) -> Plan:
    lines = [replace(x, visible=replace(x.visible, as_of=day)) for x in lines]
    return plan(seed, "s", day, lines, policy, cash_cents=10**9, due_cents=0, reserved_cents=0)


def marks(lines: list[Line], policy: Buyer = OWNER, **when: object) -> dict[str, int]:
    return {vid.rpartition("/")[2]: bps for vid, bps in tonight(lines, policy, **when).discounts}


def test_off_every_size_goes_its_own_way_and_off_is_the_default() -> None:
    off = replace(OWNER, style_markdowns=None)
    assert Buyer(1, 0, 0, 0).style_markdowns is None
    found = marks(shoe({"7": 90, "8": 90, "9": 90, "10": 1}), off)
    assert set(found) == {"7", "8", "9"} and len(set(found.values())) > 1
    # What is marked already means nothing then.
    again = shoe({"7": 90, "8": 90, "9": 90, "10": 1}, marked={"10": 2000})
    assert marks(again, off) == found


def test_a_slow_shoe_gets_one_discount_on_every_size_it_has() -> None:
    found = marks(shoe({"7": 90, "8": 90, "9": 90, "10": 1}))
    assert set(found) == set(SIZES) and len(set(found.values())) == 1


def test_it_takes_enough_quiet_sizes_of_those_in_stock() -> None:
    assert not marks(shoe({"7": 90, "8": 1, "9": 1, "10": 1}))
    assert marks(shoe({"7": 90, "8": 90, "9": 1, "10": 1}))
    assert not marks(shoe({"7": 59, "8": 59, "9": 59, "10": 59}))
    # A size that is gone has no say.
    gone = {"9": 0, "10": 0}
    assert set(marks(shoe({"7": 90, "8": 1, "9": 1, "10": 1}, stock=gone))) == {"7", "8"}
    assert not marks(shoe({"7": 1, "8": 1, "9": 90, "10": 90}, stock=gone))
    strict = replace(OWNER, style_markdowns=replace(WHOLE, quiet_share=1.0))
    assert not marks(shoe({"7": 90, "8": 90, "9": 90, "10": 1}), strict)
    assert marks(shoe({"7": 90, "8": 90, "9": 90, "10": 60}), strict)


def test_every_shoe_has_a_discount_of_its_own_and_some_keep_their_price() -> None:
    lines = [x for style in range(60) for x in shoe(dict.fromkeys(SIZES, 90), style=style)]
    by_shoe: dict[str, set[int]] = {}
    for vid, bps in tonight(lines).discounts:
        by_shoe.setdefault(vid.rpartition("/")[0], set()).add(bps)
    assert len(by_shoe) == 60 and all(len(found) == 1 for found in by_shoe.values())
    assert len(set.union(*by_shoe.values())) > 25
    keeps = replace(OWNER, habits=replace(ALWAYS, full_price_share=0.5))
    assert 15 < len({vid.rpartition("/")[0] for vid, _ in tonight(lines, keeps).discounts}) < 45


def test_a_size_that_comes_back_gets_the_price_of_the_others() -> None:
    first = marks(shoe({"7": 90, "8": 90, "9": 90, "10": 1}, stock={"10": 0}))
    assert set(first) == {"7", "8", "9"}
    # The markdown works: nothing is quiet now, and size 10 is in stock again.
    later = shoe({"7": 2, "8": 5, "9": 1, "10": 1}, marked=first)
    assert marks(later) == {"10": first["7"]}
    # When every pair of it is gone, the markdown is over.
    assert not marks(shoe({"7": 2, "8": 5, "9": 1, "10": 1}))


def test_the_price_tag_is_there_at_once_and_not_at_the_next_review() -> None:
    weekly = replace(OWNER, review_days=7, skip_probability=1)
    back = shoe({"7": 2, "10": 1}, marked={"7": 2000})
    assert all(set(marks(back, weekly, day=D + timedelta(days=n))) == {"10"} for n in range(7))


def test_a_quiet_size_of_a_shoe_that_sells_is_still_ordered() -> None:
    """A size that is marked down alone is not ordered that evening. Here it keeps its price."""
    quick = replace(OWNER, habits=replace(ALWAYS, markdown_after_days=5))
    lines = shoe({"7": 9, "8": 1, "9": 1, "10": 1})
    lines[0] = replace(lines[0], visible=replace(lines[0].visible, sold_28d=28))
    made = tonight(lines, quick)
    assert not made.discounts and [o.variant_id for o in made.orders] == ["s/style-0/blue/7"]
    alone = tonight(lines, replace(quick, style_markdowns=None))
    assert alone.discounts and not alone.orders


def test_some_owners_mark_down_only_the_quiet_sizes_all_by_the_same() -> None:
    odd = replace(OWNER, style_markdowns=replace(WHOLE, whole_share=0.0))
    found = marks(shoe({"7": 90, "8": 90, "9": 90, "10": 1}), odd)
    assert set(found) == {"7", "8", "9"} and len(set(found.values())) == 1
    # And a size that turns quiet later joins them at the same price.
    later = shoe({"7": 1, "8": 1, "9": 1, "10": 90}, marked=found)
    assert marks(later, odd) == {"10": found["7"]}
    assert not marks(shoe({"7": 1, "8": 1, "9": 1, "10": 9}, marked=found), odd)


def test_a_launch_that_has_not_begun_is_left_alone() -> None:
    assert not marks(shoe(dict.fromkeys(SIZES, 90), launch=D + timedelta(days=3)))
    assert marks(shoe(dict.fromkeys(SIZES, 90), launch=D - timedelta(days=90)))


def test_an_owner_looks_at_a_shoe_as_often_as_at_everything_else() -> None:
    weekly = replace(OWNER, review_days=7)
    lines = shoe(dict.fromkeys(SIZES, 90))
    days = [n for n in range(70) if marks(lines, weekly, day=D + timedelta(days=n))]
    assert len(days) == 10 and all(b - a == 7 for a, b in zip(days, days[1:], strict=False))
    lazy = replace(OWNER, skip_probability=0.4)
    some = sum(bool(marks(lines, lazy, day=D + timedelta(days=n))) for n in range(200))
    assert 90 < some < 150
    assert not marks(lines, replace(OWNER, skip_probability=1))


def test_orders_and_counts_do_not_change() -> None:
    for case in range(400):
        rng = Random(f"style-markdowns/{case}")
        policy = replace(buyer(case % 5, "s", own_habits=True), style_markdowns=None)
        back = policy.habits.look_back_days
        lines = [
            Line(
                Snapshot(
                    *(f"s/style-{n // 4}/blue/{SIZES[n % 4]}", D, rng.randint(-1, 9), 0),
                    *(rng.choice((0, rng.randint(1, 60))), rng.randint(0, 90), 10**6),
                    *(rng.randint(0, back),),
                    look_back_days=back,
                ),
                T,
            )
            for n in range(24)
        ]
        old = tonight(lines, policy)
        new = tonight(lines, replace(policy, style_markdowns=WHOLE))
        assert new.recounts == old.recounts
        # An item that is quiet and marked down is not ordered that evening. By the shoe it is.
        assert {o.variant_id for o in old.orders} <= {o.variant_id for o in new.orders}
        for line in lines:
            if line.visible.days_since_sale < policy.habits.markdown_after_days:
                same = [
                    {o.units for o in made.orders if o.variant_id == line.visible.variant_id}
                    for made in (old, new)
                ]
                assert same[0] == same[1]


def test_what_a_store_draws() -> None:
    drawn = [style_markdowns(42, f"store-{n}") for n in range(500)]
    for name, (low, high) in RANGES.items():
        values = [getattr(rule, name) for rule in drawn]
        assert low <= min(values) < low + 0.03 and high - 0.03 < max(values) <= high
    assert style_markdowns(42, "store-1") == drawn[1] != style_markdowns(7, "store-1")
    assert max(Counter(drawn).values()) == 1
    with pytest.raises(ValueError, match="store"):
        style_markdowns(42, "")


def test_impossible_settings_are_refused() -> None:
    for bad in ({"quiet_share": 0}, {"quiet_share": 1.1}, {"whole_share": -0.1}):
        with pytest.raises(ValueError, match="style markdowns"):
            replace(WHOLE, **bad)
    with pytest.raises(ValueError, match="invalid buyer policy"):
        replace(OWNER, style_markdowns=True)
    for bps in (-1, 10_000, 5.0):
        with pytest.raises(ValueError, match="markdown"):
            replace(shoe({"7": 1})[0], marked_bps=bps)
