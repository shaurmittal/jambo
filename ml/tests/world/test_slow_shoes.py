"""A shoe that hardly sells is not refilled (docs/world/SLOW-SHOES.md)."""

from statistics import mean, median

import pytest

from jambo_ml.simulate.world.slow_shoes import (
    MOST_WEEKS,
    NEVER_LOOKS,
    SlowShoes,
    is_slow,
    slow_shoes,
)

RULE = SlowShoes(26.0)


def test_what_lasts_longer_than_the_line_is_slow() -> None:
    # 10 pairs in 13 weeks, so 20 pairs are 26 weeks.
    assert not is_slow(RULE, sold=10, there_or_coming=20)
    assert is_slow(RULE, sold=10, there_or_coming=21)


def test_it_is_refilled_again_once_enough_has_sold() -> None:
    assert [is_slow(RULE, sold=5, there_or_coming=n) for n in (14, 11, 10, 3)] == [
        True,
        True,
        False,
        False,
    ]


def test_a_shoe_that_sold_nothing_is_slow_while_some_is_there() -> None:
    assert is_slow(RULE, sold=0, there_or_coming=1)
    assert not is_slow(RULE, sold=0, there_or_coming=0)


def test_who_never_looks_refills_everything() -> None:
    assert not is_slow(SlowShoes(None), sold=0, there_or_coming=500)


def test_owners_differ_and_each_keeps_their_way() -> None:
    drawn = [slow_shoes(3, f"store-{n}").most_weeks for n in range(3000)]
    lines = [weeks for weeks in drawn if weeks is not None]
    assert mean(weeks is None for weeks in drawn) == pytest.approx(NEVER_LOOKS, abs=0.025)
    assert MOST_WEEKS[0] <= min(lines) < 20.5 and 39 < max(lines) <= MOST_WEEKS[1]
    assert median(lines) == pytest.approx(28.3, abs=0.8)
    assert slow_shoes(3, "store-4").most_weeks == drawn[4]
    assert len({slow_shoes(seed, "store-4").most_weeks for seed in range(9)}) > 3


def test_impossible_input_is_refused() -> None:
    for weeks in (0.0, -1.0, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            SlowShoes(weeks)
    with pytest.raises(ValueError):
        slow_shoes(1, " ")
    for wrong in ({"sold": -1, "there_or_coming": 1}, {"sold": 1, "there_or_coming": 1.5}):
        with pytest.raises(ValueError):
            is_slow(RULE, **wrong)
