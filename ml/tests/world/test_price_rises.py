"""Brands that raise their prices with a new season's list."""

from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world import price_rises
from jambo_ml.simulate.world.catalog_habits import CatalogHabits
from jambo_ml.simulate.world.price_rises import (
    BY_PERCENT,
    CARRIES_ON,
    DEARER,
    DEARER_TARIFFS,
    FALL,
    SPRING,
    TARIFFS,
    TWICE,
    Rise,
    cost_on,
    price_list,
    price_on,
    rises,
    year_of_tariffs,
)

D = date(2026, 1, 5)
BRANDS = [(seed, f"b{n}") for seed in range(6) for n in range(500)]
USUAL = next(s for s in range(99) if not any(year_of_tariffs(s, y) for y in range(2026, 2036)))
HARD = next(s for s in range(99) if year_of_tariffs(s, 2026) and not year_of_tariffs(s, 2027))


def test_a_brand_sends_one_list_a_year_or_two() -> None:
    lists = [price_list(seed, brand) for seed, brand in BRANDS]
    assert mean(len(rule.days) == 2 for rule in lists) == pytest.approx(TWICE, abs=0.03)
    spring, fall = (range(low, high + 1) for low, high in (SPRING, FALL))
    assert all(r.days[0] in spring and r.days[1] in fall for r in lists if len(r.days) == 2)
    once = [rule.days[0] for rule in lists if len(rule.days) == 1]
    assert mean(day in spring for day in once) == pytest.approx(0.5, abs=0.04)
    assert set(once) == {*spring, *fall}
    for (low, high), drawn in (
        (DEARER, [rule.dearer for rule in lists]),
        (DEARER_TARIFFS, [rule.dearer_tariffs for rule in lists]),
    ):
        assert low <= min(drawn) < low + 0.005 and high - 0.005 < max(drawn) <= high
        assert mean(drawn) == pytest.approx((low + high) / 2, abs=0.01)
    assert price_list(1, "b") != price_list(2, "b") != price_list(2, "c")
    with pytest.raises(ValueError, match="missing supplier"):
        price_list(1, " ")


def test_a_year_of_tariffs_is_one_in_five() -> None:
    found = [year_of_tariffs(seed, year) for seed in range(300) for year in range(2026, 2036)]
    assert mean(found) == pytest.approx(TARIFFS, abs=0.03)


def a_year(seed: int, *, carries_on: bool, first_day: date = date(2025, 12, 31)) -> list:
    """Every style's rises in 2026, of styles that come on its last day or were there before it."""
    launch = first_day if carries_on else date(2026, 12, 31)
    return [
        rises(seed, "s", f"style-{n}", f"b{n % 300}", launch, first_day=first_day, days=366)
        for n in range(9000)
    ]


def percent(found: list) -> float:
    return mean(cost_on(1_000_000, some, date(2027, 6, 1)) for some in found) / 10_000 - 100


def test_new_styles_are_dearer_by_what_the_founders_said() -> None:
    usual, hard = a_year(USUAL, carries_on=False), a_year(HARD, carries_on=False)
    assert percent(usual) == pytest.approx(1.5, abs=0.1)
    assert percent(hard) == pytest.approx(3.5, abs=0.2)
    sizes = [rise.bps for some in usual for rise in some]
    low, high = BY_PERCENT
    assert 100 * low <= min(sizes) < 100 * low + 5 and 100 * high - 5 < max(sizes) <= 100 * high
    # Some, not all: in a usual year three in ten.
    assert mean(bool(some) for some in usual) == pytest.approx(0.3, abs=0.02)
    # Never twice from one list, and always in order.
    for some in usual:
        assert [r.day for r in some] == sorted({r.day for r in some})
        assert all(r.day.year == 2026 for r in some)


def test_what_carries_on_goes_up_far_less_often() -> None:
    for seed, usual in ((USUAL, 1.5), (HARD, 3.5)):
        assert percent(a_year(seed, carries_on=True)) == pytest.approx(usual * CARRIES_ON, abs=0.1)


def test_only_lists_within_the_run_count() -> None:
    every = [
        (n, rises(HARD, "s", f"style-{n}", f"b{n}", D, first_day=D, days=900)) for n in range(2000)
    ]
    end = D + timedelta(days=900)
    assert all(D < rise.day < end for _, some in every for rise in some)
    assert {rise.day.year for _, some in every for rise in some} == {2026, 2027, 2028}
    # A shorter run is the beginning of a longer one.
    for n, some in every:
        short = rises(HARD, "s", f"style-{n}", f"b{n}", D, first_day=D, days=300)
        assert short == tuple(r for r in some if r.day < D + timedelta(days=300))
    # A new style that comes on the very day of the list is on it as a new one.
    brand = next(f"b{n}" for n in range(99) if price_list(HARD, f"b{n}").days[0] in range(*FALL))
    day = date(2026, 1, 1) + timedelta(days=price_list(HARD, brand).days[0])
    for launch, chance in (
        (day, price_list(HARD, brand).dearer_tariffs),
        (day - timedelta(1), price_list(HARD, brand).dearer_tariffs * CARRIES_ON),
    ):
        found = [
            rises(HARD, "s", f"x{n}", brand, launch, first_day=D, days=330) for n in range(3000)
        ]
        assert mean(bool(some) for some in found) == pytest.approx(chance, abs=0.03)


def test_every_style_of_every_shop_has_its_own_luck(monkeypatch: pytest.MonkeyPatch) -> None:
    def who(seed: int, store: str) -> list:
        new = date(2027, 1, 1)
        return [
            rises(seed, store, f"style-{n}", "b1", new, first_day=D, days=400) for n in range(99)
        ]

    assert who(1, "s") == who(1, "s")
    assert who(1, "s") != who(1, "t")
    # Also where the brand is the same in two worlds.
    monkeypatch.setattr(price_rises, "price_list", lambda seed, brand: price_list(1, brand))
    monkeypatch.setattr(price_rises, "year_of_tariffs", lambda seed, year: False)
    assert who(1, "s") != who(2, "s")


def test_the_cost_and_the_tag_go_up_together_and_never_down() -> None:
    found = (Rise(date(2026, 2, 1), 500), Rise(date(2026, 8, 1), 700))
    habits = CatalogHabits()
    seen = [
        (cost_on(6_000, found, day), price_on(12_995, found, day, habits))
        for day in (D, date(2026, 1, 31), date(2026, 2, 1), date(2026, 7, 31), date(2026, 8, 1))
    ]
    # 5% of 129.95 is 6.50, so six dollars, and 7% of 135.95 is 9.52: ten. The .95 stays.
    assert seen == [(6_000, 12_995)] * 2 + [(6_300, 13_595)] * 2 + [(6_741, 14_595)]
    assert cost_on(6_000, (), D) == 6_000 and price_on(12_995, (), D, habits) == 12_995


def test_a_shop_that_prices_in_steps_of_five_dollars_keeps_to_them() -> None:
    habits = CatalogHabits(whole_from_cents=10_000, whole_step_cents=500)
    one = (Rise(D, 700),)
    assert price_on(14_000, one, D, habits) == 15_000
    # 3% of 60 dollars is not a whole step of the cheap ones either, but one dollar and a bit.
    assert price_on(5_995, (Rise(D, 300),), D, habits) == 6_195
    # The first price that is in steps of five.
    assert price_on(10_000, one, D, habits) == 10_500
    # What is far from the next step stays where it is.
    assert price_on(11_000, (Rise(D, 200),), D, habits) == 11_000
