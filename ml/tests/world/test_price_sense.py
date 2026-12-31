"""Shoppers who mind what a shoe costs (world/price_sense.py)."""

import pytest

from jambo_ml.simulate.world.price_sense import ELASTICITY, MOST_TIMES, PriceSense, price_sense

SENSE = PriceSense(elasticity=2.0, hunter_times=1.5)


def test_a_shoe_at_its_usual_price_is_wanted_exactly_as_much() -> None:
    assert SENSE.times(9999, 9999) == 1.0
    assert SENSE.times(9999, 9999, hunter=True) == 1.0


def test_a_cheaper_shoe_is_wanted_more_and_a_dearer_one_less() -> None:
    assert SENSE.times(10_000, 8_000) == pytest.approx(1.5625)
    # Dearer than usual the power is times the ratio: 1.2 to the power of minus 2.4.
    assert SENSE.times(10_000, 12_000) == pytest.approx(1.2**-2.4)
    cheaper = [
        SENSE.times(10_000, cents)
        for cents in (40_000, 20_000, 12_000, 10_001, 10_000, 9_999, 9_000, 7_000, 5_000)
    ]
    assert cheaper == sorted(cheaper)
    assert len(set(cheaper)) == len(cheaper)


def test_a_cent_either_side_of_the_usual_price_moves_the_wish_alike() -> None:
    """The two sides meet without a step or a corner, so a cent up is not a cliff."""
    up = 1 - SENSE.times(1_000_000, 1_000_100)
    down = SENSE.times(1_000_000, 999_900) - 1
    assert up == pytest.approx(down, rel=1e-3)
    assert up == pytest.approx(2.0 * 1e-4, rel=1e-3)


@pytest.mark.parametrize("elasticity", [ELASTICITY[0], ELASTICITY[2], ELASTICITY[1]])
@pytest.mark.parametrize("hunter", [False, True])
def test_nothing_is_won_by_asking_far_too_much(elasticity: float, hunter: bool) -> None:
    """Twice the price never takes in more money, and from there every rise takes in less.

    The rule this replaced fell by one power all the way and stopped at a twelfth, so a shop
    whose shoppers hardly minded took in more at twenty times the price.
    """
    sense = PriceSense(elasticity=elasticity, hunter_times=1.5)
    usual = 10_000
    takings = [
        times * sense.times(usual, int(usual * times), hunter=hunter)
        for times in (2, 3, 5, 10, 20, 100, 10_000)
    ]
    assert takings[0] <= 1.0
    assert takings == sorted(takings, reverse=True)
    assert takings[2] < 0.01
    assert takings[-1] == 0.0


@pytest.mark.parametrize("elasticity", [ELASTICITY[0], ELASTICITY[2], ELASTICITY[1]])
def test_a_tag_put_up_and_marked_back_down_sells_no_more(elasticity: float) -> None:
    """Only the price asked counts: no pump of money in a higher tag and a bigger cut."""
    sense = PriceSense(elasticity=elasticity, hunter_times=1.5)
    assert sense.times(10_000, round(12_500 * 0.8)) == 1.0


def test_a_bargain_hunter_reacts_more_both_ways() -> None:
    assert SENSE.times(10_000, 7_000, hunter=True) > SENSE.times(10_000, 7_000)
    assert SENSE.times(10_000, 13_000, hunter=True) < SENSE.times(10_000, 13_000)


def test_a_price_that_no_shop_sets_moves_nobody_beyond_the_cap() -> None:
    assert SENSE.times(10_000, 1) == MOST_TIMES
    assert SENSE.times(10_000, 0) == MOST_TIMES
    assert SENSE.times(100, 1_000_000) == 0.0


def test_a_shop_draws_its_own_sense_and_always_the_same() -> None:
    drawn = [price_sense(42, f"store-{n}") for n in range(300)]
    assert drawn[0] == price_sense(42, "store-0")
    assert len({one.elasticity for one in drawn}) > 250
    least, most, _ = ELASTICITY
    assert all(least <= one.elasticity <= most for one in drawn)
    # Most shops are near the likeliest, and both ends happen.
    assert least >= 1.0
    assert sum(one.elasticity < 1.4 for one in drawn) > 10
    assert sum(one.elasticity > 2.6 for one in drawn) > 10


@pytest.mark.parametrize("bad", [(0, 100), (100, -1), (100.0, 100), (100, 99.5)])
def test_a_price_that_is_none_is_refused(bad: tuple[object, object]) -> None:
    with pytest.raises(ValueError):
        SENSE.times(*bad)  # type: ignore[arg-type]


def test_an_impossible_sense_is_refused() -> None:
    for elasticity, hunter in ((-0.1, 1.5), (2.0, 0.9), (float("nan"), 1.5), (2, 1.5)):
        with pytest.raises(ValueError):
            PriceSense(elasticity, hunter)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        price_sense(42, " ")
