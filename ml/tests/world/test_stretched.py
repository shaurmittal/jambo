"""Mistakes that come when it is busy (docs/world/STRETCHED.md)."""

import pytest

from jambo_ml.simulate.world.stretched import MOST, Stretched, stretched

SEED, SHOP = 42, "store-7"
YEAR = [(0.05, 1.0)] * 200 + [(0.3, 4.0)] * 100 + [(1.4, 20.0)] * 10


def test_a_usual_year_has_as_many_mistakes_as_the_shop_drew() -> None:
    for n in range(200):
        rule = stretched(SEED, f"store-{n}", YEAR)
        asks = sum(people for _, people in YEAR)
        times = sum(people * rule.times(load) for load, people in YEAR) / asks
        assert times == pytest.approx(1.0, rel=0.02)
        assert rule.times(0.05) < 1 < rule.times(1.4)


def test_more_to_do_and_less_known_both_make_it_likelier() -> None:
    rule = Stretched(when_full=3.0, when_new=2.0)
    assert [rule.times(load) for load in (0, 0.5, 1, 2, 9)] == [1, 2, 3, 5, 5]
    assert rule.times(0, 1.0) == 2
    assert rule.times(1, 0.5) == 4.5
    assert rule.times(2, 1.0) == MOST


def test_a_shop_to_which_nobody_comes_has_nothing_to_go_by() -> None:
    assert stretched(SEED, SHOP, []).usual == 1.0


def test_what_makes_no_sense_is_refused() -> None:
    with pytest.raises(ValueError, match="identity"):
        stretched(SEED, " ", YEAR)
    with pytest.raises(ValueError, match="impossible way"):
        Stretched(0.9, 1.0)
    with pytest.raises(ValueError, match="impossible floor"):
        Stretched(2, 2).times(-1)
    with pytest.raises(ValueError, match="impossible floor"):
        Stretched(2, 2).times(1, 1.5)
