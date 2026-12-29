"""Shoppers who take the next size of the same shoe: who, which way, and before what else."""

from dataclasses import replace
from datetime import date
from statistics import mean

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.next_size import Beside, NextSize, makes_do, next_size, sizes_beside

D = date(2026, 3, 2)
RULE = NextSize(takes_it=0.4, up=0.8)
SHOE = {
    "s/style-0/blue/8": Beside(None, "s/style-0/blue/9"),
    "s/style-0/blue/9": Beside("s/style-0/blue/8", "s/style-0/blue/10"),
    "s/style-0/blue/10": Beside("s/style-0/blue/9", None),
}
NINE, OTHER = "s/style-0/blue/9", ("s/style-4/red/9", "s/style-2/blue/9")
MANY = range(8000)


def take(
    number: int,
    rule: NextSize = RULE,
    first: str = NINE,
    others: tuple[str, ...] = OTHER,
    store: str = "store-1",
) -> tuple[str, ...]:
    return makes_do(42, store, rule, f"{D}/visit-{number:05d}", first, others, SHOE)


def test_some_take_the_next_size_and_more_of_them_go_up() -> None:
    answers = [take(n) for n in MANY]
    up = answers.count(("s/style-0/blue/10", *OTHER))
    down = answers.count(("s/style-0/blue/8", *OTHER))
    assert (up + down) / len(MANY) == pytest.approx(0.4, abs=0.02)
    assert up / (up + down) == pytest.approx(0.8, abs=0.03)
    assert answers.count(OTHER) == len(MANY) - up - down


def test_nobody_does_in_a_store_that_drew_nobody() -> None:
    assert {take(n, replace(RULE, takes_it=0.0)) for n in range(500)} == {OTHER}


def test_who_would_take_nothing_else_may_still_take_the_next_size() -> None:
    assert {take(n, others=()) for n in range(500)} == {
        (),
        ("s/style-0/blue/8",),
        ("s/style-0/blue/10",),
    }


def test_nobody_turns_round_when_there_is_no_size_that_way() -> None:
    everybody_up = NextSize(1.0, 1.0)
    assert take(1, everybody_up) == ("s/style-0/blue/10", *OTHER)
    assert take(1, everybody_up, first="s/style-0/blue/10") == OTHER
    assert take(1, replace(everybody_up, up=0.0), first="s/style-0/blue/8") == OTHER


def test_nothing_is_there_twice() -> None:
    others = ("s/style-4/red/9", "s/style-0/blue/10")
    assert take(1, NextSize(1.0, 1.0), others=others) == ("s/style-0/blue/10", "s/style-4/red/9")


def test_each_shopper_has_throws_of_their_own() -> None:
    some = {n for n in MANY if take(n) != OTHER}
    more = {n for n in MANY if take(n, replace(RULE, takes_it=0.6)) != OTHER}
    assert some < more
    assert all(take(n) == take(n, replace(RULE, takes_it=0.6)) for n in some)
    assert [take(n) for n in range(300)] != [take(n, store="store-2") for n in range(300)]


@pytest.mark.parametrize("index", range(6))
def test_the_sizes_beside_each_other_are_of_one_shoe(index: int) -> None:
    rows = catalog(42, business(42, index), D, 12)
    by_name = {row.variant_id: row for row in rows}
    beside = sizes_beside(rows)
    assert beside.keys() == by_name.keys()
    found = 0
    for name, sizes in beside.items():
        for other, step in ((sizes.below, -1), (sizes.above, 1)):
            same = [
                row.variant_id
                for row in rows
                if (row.style_id, row.color) == (by_name[name].style_id, by_name[name].color)
                and row.size_index == by_name[name].size_index + step
            ]
            assert same == ([] if other is None else [other])
            # So a shopper is never offered what has not come out yet.
            assert other is None or by_name[other].launch == by_name[name].launch
            found += other is not None
    assert found


def test_a_shoe_that_has_a_size_twice_is_refused() -> None:
    row = catalog(42, business(42, 0), D, 1)[0]
    assert sizes_beside([row, row]) == {row.variant_id: Beside(None, None)}
    with pytest.raises(ValueError, match="twice"):
        sizes_beside([row, replace(row, size="other")])


def test_a_store_has_one_answer_and_others_have_their_own() -> None:
    assert next_size(42, business(42, 0)) == next_size(42, business(42, 0))
    assert next_size(42, business(42, 0)) != next_size(7, business(42, 0))
    stores = [business(seed, n) for seed in (42, 7) for n in range(500)]
    rules = [next_size(42 if n < 500 else 7, store) for n, store in enumerate(stores)]
    for segment, most in (("footwear", 0.25), ("apparel", 0.5)):
        own = [r for r, s in zip(rules, stores, strict=True) if s.segment == segment]
        assert mean(rule.takes_it for rule in own) == pytest.approx(most / 2, rel=0.1)
        assert max(rule.takes_it for rule in own) <= most
        high = [rule.up for rule in own if rule.takes_it > most / 2]
        assert mean(high) == pytest.approx(0.725, abs=0.03)
    assert all(0.5 <= rule.up <= 0.95 for rule in rules)


def test_what_cannot_be_is_refused() -> None:
    for wrong in ({"takes_it": 1.1}, {"up": -0.1}, {"up": float("nan")}, {"up": True}):
        with pytest.raises(ValueError, match="impossible"):
            replace(RULE, **wrong)
