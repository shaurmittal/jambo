"""Which brand makes which shoe (world/brand_taste.py)."""

from math import sqrt
from random import Random
from statistics import correlation, mean, pvariance

import pytest

from jambo_ml.simulate.world.brand_taste import (
    GOES_WITH_THE_BRAND,
    MOST,
    BrandTaste,
    brand_taste,
    maker_of,
    standing_of,
)

BRANDS = tuple((f"supplier-{n}", 1.0) for n in range(12))


def shoes(rule: BrandTaste, *, seed: int = 1, shop: str = "shop", many: int = 4000) -> list:
    luck = Random(f"shoes/{seed}/{shop}")
    liked = [luck.gauss(0, 1) for _ in range(many)]
    return [(z, maker_of(rule, seed, shop, f"style-{n}", z, BRANDS)) for n, z in enumerate(liked)]


def explained(made: list) -> float:
    """The part of the difference between shoes that lies between brands."""
    by: dict[str, list[float]] = {}
    for z, name in made:
        by.setdefault(name, []).append(z)
    everything = mean(z for z, _ in made)
    between = sum(len(v) * (mean(v) - everything) ** 2 for v in by.values()) / len(made)
    return between / pvariance([z for z, _ in made])


def test_a_run_has_one_part_within_the_range_and_runs_differ() -> None:
    parts = [brand_taste(seed).part for seed in range(300)]
    low, high = GOES_WITH_THE_BRAND
    assert all(low <= part <= high for part in parts)
    assert min(parts) < low + 0.05 and max(parts) > high - 0.05
    assert brand_taste(7) == brand_taste(7)


def test_with_nothing_for_the_brand_no_brand_says_anything() -> None:
    assert explained(shoes(BrandTaste(0.0))) < 0.01


@pytest.mark.parametrize("part", [0.1, 0.25, 0.4])
def test_brands_explain_about_the_part_that_was_drawn(part: float) -> None:
    found = mean(explained(shoes(BrandTaste(part), seed=seed)) for seed in range(20))
    assert part * 0.8 < found < part * 1.05


def test_a_brand_that_is_liked_makes_more_of_the_good_shoes() -> None:
    made = shoes(BrandTaste(0.3))
    standing = {name: standing_of(1, "shop", name) for name, _ in BRANDS}
    assert correlation([z for z, _ in made], [standing[name] for _, name in made]) > 0.3


def test_the_shares_of_the_brands_hardly_move() -> None:
    made = shoes(BrandTaste(0.4), many=12_000)
    for name, _ in BRANDS:
        assert 0.5 / 12 < sum(maker == name for _, maker in made) / len(made) < 2 / 12


def test_a_brand_the_shop_does_not_buy_makes_nothing() -> None:
    brands = (("supplier-1", 0.0), ("supplier-2", 1.0))
    rule = BrandTaste(0.4)
    assert {maker_of(rule, 1, "shop", str(n), 2.0, brands) for n in range(200)} == {"supplier-2"}


def test_each_shoe_is_thrown_by_itself() -> None:
    rule = BrandTaste(0.3)
    few, many = shoes(rule, many=50), shoes(rule, many=500)
    assert many[:50] == few


def test_most_of_a_standing_is_the_same_in_every_shop() -> None:
    names = [f"supplier-{n}" for n in range(3000)]
    here = [standing_of(3, "a", name) for name in names]
    there = [standing_of(3, "b", name) for name in names]
    assert 0.6 < correlation(here, there) < 0.8
    assert abs(mean(here)) < 0.06 and 0.85 < sqrt(pvariance(here)) < 1.05
    assert max(map(abs, here)) <= MOST


def test_one_shoe_beyond_measure_counts_as_a_very_good_one() -> None:
    rule = BrandTaste(0.4)
    for n in range(50):
        far = maker_of(rule, 1, "shop", str(n), 50.0, BRANDS)
        assert far == maker_of(rule, 1, "shop", str(n), MOST, BRANDS)


@pytest.mark.parametrize("part", [-0.1, 1.0, float("nan"), True, "0.1"])
def test_an_impossible_part_is_refused(part: object) -> None:
    with pytest.raises(ValueError):
        BrandTaste(part)


def test_what_is_missing_is_refused() -> None:
    rule = BrandTaste(0.1)
    with pytest.raises(ValueError):
        maker_of(rule, 1, "shop", "style", float("nan"), BRANDS)
    for brands in ((), (("supplier-1", 0.0),), (("supplier-1", -1.0), ("supplier-2", 1.0))):
        with pytest.raises(ValueError):
            maker_of(rule, 1, "shop", "style", 0.0, brands)
    with pytest.raises(ValueError):
        standing_of(1, " ", "supplier-1")
    with pytest.raises(ValueError):
        standing_of(1, "shop", "")
