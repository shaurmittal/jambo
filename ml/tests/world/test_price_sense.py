"""Shoppers who mind what a shoe costs (world/price_sense.py)."""

import pytest

from jambo_ml.simulate.world.price_sense import ELASTICITY, MOST_TIMES, PriceSense, price_sense

SENSE = PriceSense(elasticity=2.0, hunter_times=1.5)


def test_a_shoe_at_its_usual_price_is_wanted_exactly_as_much() -> None:
    assert SENSE.times(9999, 9999) == 1.0
    assert SENSE.times(9999, 9999, hunter=True) == 1.0


def test_a_cheaper_shoe_is_wanted_more_and_a_dearer_one_less() -> None:
    assert SENSE.times(10_000, 8_000) == pytest.approx(1.5625)
    assert SENSE.times(10_000, 12_000) == pytest.approx(1 / 1.44)
    cheaper = [SENSE.times(10_000, cents) for cents in (12_000, 10_000, 9_000, 7_000, 5_000)]
    assert cheaper == sorted(cheaper)


def test_a_bargain_hunter_reacts_more_both_ways() -> None:
    assert SENSE.times(10_000, 7_000, hunter=True) > SENSE.times(10_000, 7_000)
    assert SENSE.times(10_000, 13_000, hunter=True) < SENSE.times(10_000, 13_000)


def test_a_price_that_no_shop_sets_moves_nobody_beyond_the_cap() -> None:
    assert SENSE.times(10_000, 1) == MOST_TIMES
    assert SENSE.times(10_000, 0) == MOST_TIMES
    assert SENSE.times(100, 1_000_000) == 1 / MOST_TIMES


def test_a_shop_draws_its_own_sense_and_always_the_same() -> None:
    drawn = [price_sense(42, f"store-{n}") for n in range(300)]
    assert drawn[0] == price_sense(42, "store-0")
    assert len({one.elasticity for one in drawn}) > 250
    least, most, _ = ELASTICITY
    assert all(least <= one.elasticity <= most for one in drawn)
    # Most shops are near the likeliest, and both ends happen.
    assert sum(one.elasticity < 1.2 for one in drawn) > 10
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
