"""Shoppers who come back for a size that was gone: who, when, and how often."""

from collections.abc import Collection, Sequence
from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.comes_again import (
    CALLED_DAYS,
    ComesAgain,
    Hoping,
    LetDown,
    comes_again,
    this_morning,
    tonight,
)

D = date(2026, 3, 2)
RULE = ComesAgain(share=0.5, names=0.0, gap_days=10, longest_days=30, most_times=2)
CALLS = replace(RULE, names=1.0)
CROWD = [LetDown(f"{D}/visit-{n:05d}", f"shoe-{n % 4}/9") for n in range(4000)]


def evening(
    let_down: Sequence[LetDown] = CROWD,
    waiting: Sequence[Hoping] = (),
    came: Sequence[Hoping] = (),
    came_in: Collection[str] = (),
    rule: ComesAgain = RULE,
    today: date = D,
    store: str = "store-1",
) -> tuple[Hoping, ...]:
    return tonight(42, store, rule, waiting, came, let_down, came_in, today)


def names(hoping: Sequence[Hoping]) -> set[str]:
    return {one.visit_id for one in hoping}


def test_a_store_has_one_answer_and_others_have_their_own() -> None:
    assert comes_again(42, "store-1") == comes_again(42, "store-1")
    rules = [comes_again(seed, f"store-{n}") for seed in (42, 7) for n in range(300)]
    assert 0.27 < mean(rule.share == 0 for rule in rules) < 0.4
    assert 0.44 < mean(rule.names == 0 for rule in rules) < 0.56
    assert all(0 <= rule.share <= 0.6 and 0 <= rule.names <= 0.8 for rule in rules)
    assert {rule.gap_days for rule in rules} == set(range(3, 22))
    assert {rule.longest_days for rule in rules} == set(range(7, 61))
    assert {rule.most_times for rule in rules} == {1, 2, 3}
    taking = [rule.names > 0 for rule in rules if rule.share > 0.2]
    others = [rule.names > 0 for rule in rules if rule.share <= 0.2]
    assert abs(mean(taking) - mean(others)) < 0.12


def test_as_many_come_again_as_the_rule_says() -> None:
    assert len(evening()) / 4000 == pytest.approx(0.5, abs=0.03)
    assert not evening(rule=replace(RULE, share=0.0))
    assert {one.variant_id for one in evening()} == {one.variant_id for one in CROWD}


def test_where_more_come_again_everybody_does_who_did_where_fewer_do() -> None:
    assert names(evening(rule=replace(RULE, share=0.2))) < names(evening())


def test_a_shopper_does_the_same_whoever_else_is_let_down() -> None:
    """The same people face two owners, and one of the two lets fewer of them down."""
    few = [person for n, person in enumerate(CROWD) if n % 3 == 0]
    ids = {person.ask_id for person in few}
    assert set(evening(few)) == {one for one in evening() if one.visit_id in ids}


def test_two_stores_do_not_have_the_same_people_coming_again() -> None:
    both = names(evening()) & names(evening(store="store-2"))
    assert len(both) / 4000 == pytest.approx(0.25, abs=0.03)


def test_who_looks_in_again_does_so_within_the_gap_and_not_today() -> None:
    days = [(one.comes - D).days for one in evening() if one.comes]
    assert len(days) == len(evening())
    assert set(days) == set(range(1, 11))
    longest = [(one.until - D).days for one in evening()]
    assert set(longest) == set(range(1, 31))


def test_who_left_a_name_waits_for_the_call_and_comes_soon_after() -> None:
    waiting = evening(rule=CALLS)
    assert {one.comes for one in waiting} == {None}
    tomorrow = D + timedelta(1)
    assert this_morning(waiting, tomorrow) == ((), waiting)
    later = evening([], waiting, came_in={"shoe-1/9"}, rule=CALLS, today=tomorrow)
    called = [one for one in later if one.comes]
    assert {one.variant_id for one in called} == {"shoe-1/9"}
    assert {(one.comes - tomorrow).days for one in called} == set(range(1, CALLED_DAYS + 1))
    assert not [one for one in later if one.variant_id == "shoe-1/9" and one.comes is None]


def test_a_box_changes_nothing_for_who_looks_in_by_themselves() -> None:
    """Nobody told them, and they do not know."""
    waiting = evening()
    after = evening([], waiting, came_in={"shoe-1/9"})
    assert after == waiting


def test_everybody_who_waits_comes_on_their_day_or_the_next_open_one() -> None:
    waiting, seen = evening(), []
    for n in range(1, 31):
        if n % 7 == 0:
            continue  # shut
        today = D + timedelta(n)
        came, waiting = this_morning(waiting, today)
        for one in came:
            assert one.comes in (today, today - timedelta(1))
            assert one.comes == today or (n - 1) % 7 == 0
            assert one.until >= today
        seen += came
    assert not waiting
    assert len(names(seen)) == len(seen)
    in_time = [one for one in evening() if one.comes < one.until]
    assert names(in_time) <= names(seen)


def test_who_wants_it_no_longer_is_gone() -> None:
    one = Hoping("v", "shoe-1/9", 1, D, D)
    assert this_morning([one], D) == ((one,), ())
    assert this_morning([one], D + timedelta(1)) == ((), ())
    assert not evening([], [replace(one, comes=None)])


def test_who_finds_it_gone_again_tries_as_often_as_the_rule_says() -> None:
    first = evening(rule=replace(RULE, longest_days=300))
    today = D + timedelta(1)
    asked = [LetDown(one.ask_id, one.variant_id) for one in first]
    second = evening(asked, came=first, today=today)
    # The same people, who wanted it once and want it still. They need no new throw for that.
    still = [one for one in first if one.until > today]
    assert names(second) == names(still)
    assert {one.times for one in second} == {2}
    assert {one.visit_id: one.until for one in second} == {o.visit_id: o.until for o in still}
    assert not evening([LetDown(o.ask_id, o.variant_id) for o in second], came=second, today=today)
    days = {(one.visit_id, (one.comes - today).days) for one in second}
    assert days != {(one.visit_id, (one.comes - D).days) for one in still}


def test_who_gets_it_the_second_time_does_not_come_a_third_time() -> None:
    first = evening()
    assert not evening([], came=first)


def test_each_ask_has_an_id_of_its_own_that_names_the_person() -> None:
    one = Hoping("2026-03-02/visit-00001", "shoe-1/9", 1, D, None)
    assert one.ask_id == "2026-03-02/visit-00001/again-1"
    assert replace(one, times=2).ask_id == "2026-03-02/visit-00001/again-2"


def test_a_shopper_who_is_there_twice_is_refused() -> None:
    with pytest.raises(ValueError, match="twice"):
        evening([CROWD[0], CROWD[0]])


@pytest.mark.parametrize(
    "wrong",
    [
        {"share": -0.1},
        {"share": float("nan")},
        {"names": 1.1},
        {"gap_days": 0},
        {"longest_days": 2.5},
        {"most_times": 0},
        {"most_times": True},
    ],
)
def test_impossible_ways_are_refused(wrong: dict[str, float]) -> None:
    with pytest.raises(ValueError, match="impossible"):
        replace(RULE, **wrong)


def test_a_store_needs_a_name() -> None:
    with pytest.raises(ValueError, match="store identity"):
        comes_again(42, "")
