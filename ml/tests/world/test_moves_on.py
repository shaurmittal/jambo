"""Shoppers who forget a shoe that left the shop (MOVES-ON.md)."""

from collections import Counter
from statistics import mean, median

import pytest

from jambo_ml.simulate.world.moves_on import MovesOn, finds_another, in_mind, moves_on
from jambo_ml.simulate.world.on_the_wall import Wants

MENU = [(f"s/style-{n}/blue/9", weight) for n, weight in enumerate((5.0, 1.0, 3.0, 1.0))]
GONE = "s/style-0/blue"
RULE = MovesOn(60.0)
MANY = range(6000)


def minds(days: int, rule: MovesOn = RULE, also: tuple[str, ...] = (), **gone: int) -> list:
    missing = {GONE: days} | {f"s/style-{name[1:]}/blue": d for name, d in gone.items()}
    return [
        in_mind(42, "store-1", rule, Wants(f"v-{n}", MENU[0][0], also), missing, MENU) for n in MANY
    ]


def still(found: list) -> float:
    return mean(one is not None and one.first == MENU[0][0] for one in found)


def test_a_shoe_that_is_there_is_wanted_as_ever() -> None:
    wants = Wants("v-1", MENU[1][0], ("a/b/c/9",))
    assert in_mind(42, "store-1", RULE, wants, {GONE: 900}, MENU) is wants


def test_half_have_forgotten_it_after_the_half_life_and_nearly_all_after_a_year() -> None:
    assert still(minds(0)) == 1
    assert still(minds(60)) == pytest.approx(0.5, abs=0.02)
    assert still(minds(365)) < 0.03


def test_who_forgot_it_has_also_forgotten_it_later() -> None:
    sooner, later = (
        {n for n, one in enumerate(minds(days)) if one and one.first == MENU[0][0]}
        for days in (30, 90)
    )
    assert later < sooner


def test_the_others_want_what_is_there_by_how_wanted_it_is() -> None:
    found = Counter(one.first for one in minds(10_000, _3=5))
    assert set(found) == {MENU[1][0], MENU[2][0]}
    assert found[MENU[2][0]] / found[MENU[1][0]] == pytest.approx(3, rel=0.12)


def test_their_next_best_comes_first_if_it_is_there() -> None:
    also = (MENU[3][0], MENU[1][0], MENU[2][0])
    for one in minds(10_000, also=also, _3=5):
        assert (one.first, one.alternatives) == (MENU[1][0], (MENU[2][0],))


def test_a_crowd_that_cares_for_choice_buys_less_of_a_small_range() -> None:
    """With range_pull at 1 a range that lost half of its wish has half of its shoppers."""
    gone = {GONE: 10_000}
    assert finds_another(RULE, gone, MENU) == 1
    all_of_it = finds_another(MovesOn(60.0, 1.0), gone, MENU)
    some = finds_another(MovesOn(60.0, 0.5), gone, MENU)
    assert all_of_it == pytest.approx(0) and 0 < some < 1
    # Half are left, so 0.5 / (0.5 + 0.5 * 0.5) of them ask, and half never wanted the one gone.
    assert 0.5 + 0.5 * some == pytest.approx(2 / 3)
    lost = mean(one is None for one in minds(10_000, MovesOn(60.0, 0.5)))
    assert lost == pytest.approx(1 - some, abs=0.02)


def test_nothing_there_is_nothing_in_mind() -> None:
    found = minds(10_000, _1=10_000, _2=10_000, _3=10_000)
    assert found == [None] * len(found)


def test_every_shop_has_its_own_and_an_impossible_one_is_refused() -> None:
    rules = [moves_on(seed, f"store-{n}", 0.3) for seed in range(40) for n in range(25)]
    lives = [rule.half_life_days for rule in rules]
    assert 30 <= min(lives) < 33 and 110 < max(lives) <= 120
    assert median(lives) == pytest.approx(60, rel=0.07)
    assert {rule.range_pull for rule in rules} == {0.3}
    for wrong in ((0, 0), (float("inf"), 0), (60, 1.1), (60, -0.1)):
        with pytest.raises(ValueError, match="impossible way to move on"):
            MovesOn(*wrong)
    with pytest.raises(ValueError, match="missing store"):
        moves_on(1, " ", 0)
