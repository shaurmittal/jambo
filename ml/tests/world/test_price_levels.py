"""What a shop asks as a whole, and what the ends live by (PRICE-LEVELS.md)."""

from statistics import mean, median

import pytest

from jambo_ml.simulate.world.catalog_habits import catalog_habits
from jambo_ml.simulate.world.goods import TRADE_MARKUP, prices_elsewhere
from jambo_ml.simulate.world.price_levels import PriceLevel, price_level

LEVELS = [price_level(seed, f"store-{n}") for seed in range(60) for n in range(50)]


def test_most_shops_ask_what_the_founder_says() -> None:
    brands = [level.markup for level in LEVELS if level.kind == "brands"]
    assert 0.80 < len(brands) / len(LEVELS) < 0.86
    assert 2.2 <= median(brands) <= 2.5
    assert mean(2.2 <= markup <= 2.5 for markup in brands) > 0.5
    assert 1.95 <= min(brands) and max(brands) <= 2.75


def test_both_ends_stay_and_each_has_its_reason() -> None:
    little = [level for level in LEVELS if level.markup < 1.9]
    much = [level for level in LEVELS if level.markup > 2.8]
    assert 0.08 < len(little) / len(LEVELS) < 0.12
    assert 0.05 < len(much) / len(LEVELS) < 0.09
    assert {level.kind for level in little} == {"cheap place", "self-service"}
    assert {level.kind for level in much} == {"own label"}
    for level in little:
        assert level.rent < 1 and level.wages < 1
        assert (level.rent < level.wages) == (level.kind == "cheap place")
    assert all(level.rent == level.wages == 1 for level in LEVELS if level.markup >= 1.95)


def test_a_shop_keeps_its_level_and_an_impossible_one_is_refused() -> None:
    assert price_level(3, "store-1") == price_level(3, "store-1")
    for wrong in ((1.0, 1, 1), (2.0, 0, 1), (2.0, 1, float("nan"))):
        with pytest.raises(ValueError, match="impossible price level"):
            PriceLevel("brands", *wrong)
    with pytest.raises(ValueError, match="missing store"):
        price_level(1, " ")


def test_the_catalog_goes_by_the_level_and_nothing_else_of_it_moves() -> None:
    for n in range(40):
        was = catalog_habits(1, f"store-{n}")
        now = catalog_habits(1, f"store-{n}", markup_middle=2.3)
        assert sum(now.markup) / 2 == pytest.approx(2.3)
        assert now.cost_cents == was.cost_cents and now.suppliers == was.suppliers


def test_a_label_of_its_own_is_dear_beside_nobody() -> None:
    costs = {f"style-{n}": 4000 for n in range(1000)}
    tags = {style: 12_400 for style in costs}
    brand = prices_elsewhere(1, "store-1", costs, tags)
    own = prices_elsewhere(1, "store-1", costs, tags, own_label=True)
    assert median(own.values()) == pytest.approx(12_400, rel=0.012)
    assert TRADE_MARKUP * 4000 < median(brand.values()) < 0.97 * 12_400
