"""Rent and staff as shares of what a shop sells."""

from dataclasses import replace
from datetime import date
from functools import lru_cache
from random import Random
from statistics import mean, median

import pytest

from jambo_ml.simulate.world.business import Store, business
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.catalog_habits import USUAL, catalog_habits
from jambo_ml.simulate.world.costs_of_sales import (
    INSIDE,
    NEW_OPENINGS,
    NO_RENT,
    NO_STAFF,
    RENT,
    SELLS,
    STAFF,
    a_share,
    costs_of_sales,
    is_new_opening,
    usual_week_cents,
)
from jambo_ml.simulate.world.fixed_costs import FixedCosts, fixed_costs
from jambo_ml.simulate.world.shop_limits import made_to_sell_cents
from jambo_ml.simulate.world.shopper import Preferences, preferences

START = date(2026, 1, 5)


@lru_cache(maxsize=1000)
def a_store(seed: int, index: int) -> tuple[Store, tuple[Variant, ...], Preferences]:
    store = business(seed, index)
    return store, catalog(seed, store, START, None), preferences(seed, store)


@lru_cache(maxsize=1)
def many() -> list[tuple[FixedCosts, FixedCosts, float, float]]:
    found = []
    for seed in (42, 7, 11, 23):
        for index in range(100):
            store, rows, shoppers = a_store(seed, index)
            habits = catalog_habits(seed, store.store_id)
            before = fixed_costs(seed, store, rows, shoppers, habits=habits)
            now = costs_of_sales(seed, store, before, rows, shoppers, habits=habits)
            new = is_new_opening(seed, store.store_id)
            sells = usual_week_cents(store, rows, shoppers, hoped=False)
            lease = usual_week_cents(store, rows, shoppers, habits=habits, hoped=new)
            found.append((before, now, lease, sells))
    return found


def rent_share(costs: FixedCosts, week: float) -> float:
    return costs.rent_cents * 12 / (week * 365 / 7)


def staff_share(costs: FixedCosts, week: float) -> float:
    return costs.wages_cents * 7 / costs.pay_every / week


def test_most_shops_are_inside_the_founders_range_and_some_are_not() -> None:
    for name, share, which, none, (low, high) in (
        ("rent", rent_share, 2, NO_RENT, RENT),
        ("staff", staff_share, 3, NO_STAFF, STAFF),
    ):
        found = [share(row[1], row[which]) for row in many()]
        some = [value for value in found if value]
        assert 1 - len(some) / 400 == pytest.approx(none, abs=0.05), name
        assert median(some) == pytest.approx((low * high) ** 0.5, rel=0.06), name
        assert mean(low <= value <= high for value in some) == pytest.approx(INSIDE, abs=0.03)
        assert mean(v < low for v in some) == pytest.approx(mean(v > high for v in some), abs=0.04)


def test_rent_and_staff_do_not_lean_on_each_other() -> None:
    high = [
        (rent_share(now, lease) > 0.0775, staff_share(now, sells) > 0.1936)
        for _, now, lease, sells in many()
        if now.rent_cents and now.wages_cents
    ]
    with_it, without = ([b for a, b in high if a is side] for side in (True, False))
    assert abs(mean(with_it) - mean(without)) < 0.15


def test_only_the_rent_and_the_wages_change() -> None:
    for before, now, _, _ in many():
        back = replace(now, rent_cents=before.rent_cents, wages_cents=before.wages_cents)
        assert back == before
        assert now.rent_cents % 1000 == 0
    assert mean(now.rent_cents < before.rent_cents for before, now, _, _ in many()) > 0.6


def test_a_shop_that_exists_pays_by_its_sales_and_a_new_one_by_its_hopes() -> None:
    store, rows, shoppers = a_store(42, 3)
    too_many = replace(USUAL, traffic_guess=1.8)

    def week(guess: float, *, hoped: bool) -> float:
        habits = replace(USUAL, traffic_guess=guess)
        return usual_week_cents(store, rows, shoppers, habits=habits, hoped=hoped)

    # What an owner hopes moves only the lease of a new shop.
    assert week(1.8, hoped=False) == week(0.6, hoped=False)
    assert week(1.8, hoped=True) == pytest.approx(3 * week(0.6, hoped=True))
    assert week(1.0, hoped=True) * SELLS == pytest.approx(week(1.0, hoped=False))
    # A new shop that rents.
    for n in range(200):
        new = a_store(42, n)
        costs = fixed_costs(42, *new)
        plain = costs_of_sales(42, new[0], costs, *new[1:])
        if is_new_opening(42, new[0].store_id) and plain.rent_cents:
            break
    hopes = costs_of_sales(42, new[0], costs, *new[1:], habits=too_many)
    assert hopes.rent_cents == pytest.approx(1.8 * plain.rent_cents, rel=0.01)
    assert hopes.wages_cents == plain.wages_cents
    old = next(n for n in range(200) if not is_new_opening(42, a_store(42, n)[0].store_id))
    shop, *rest = a_store(42, old)
    costs = fixed_costs(42, shop, *rest)
    same = costs_of_sales(42, shop, costs, *rest)
    assert costs_of_sales(42, shop, costs, *rest, habits=too_many) == same


def test_a_usual_week_is_what_the_shop_sells_less_what_comes_back() -> None:
    store, rows, shoppers = a_store(7, 5)
    same = tuple(replace(row, opening_units=1) for row in rows)
    a_year = made_to_sell_cents(replace(store, currency="USD"), shoppers.conversion, same)
    kept = 1 - shoppers.return_probability
    week = usual_week_cents(store, same, shoppers, hoped=False)
    assert week * 365 / 7 == pytest.approx(a_year * SELLS * kept)
    # A dear shoe of which there is more weighs more, and with no stock all weigh the same.
    dear = max(range(len(rows)), key=lambda n: rows[n].price_cents)
    more = tuple(replace(row, opening_units=9 if n == dear else 1) for n, row in enumerate(rows))
    assert usual_week_cents(store, more, shoppers, hoped=False) > week
    none = tuple(replace(row, opening_units=0) for row in rows)
    assert usual_week_cents(store, none, shoppers, hoped=False) == pytest.approx(week)


def test_each_run_has_its_own_share_of_new_openings() -> None:
    shares = [mean(is_new_opening(seed, f"store-{n}") for n in range(2000)) for seed in range(60)]
    low, high = NEW_OPENINGS
    assert low - 0.03 < min(shares) < low + 0.05 and high - 0.05 < max(shares) < high + 0.03
    assert mean(shares) == pytest.approx((low + high) / 2, abs=0.03)
    found = [is_new_opening(1, f"store-{n}") for n in range(50)]
    assert found == [is_new_opening(1, f"store-{n}") for n in range(50)]
    assert found != [is_new_opening(2, f"store-{n}") for n in range(50)]
    # A shop that is new in one run is no likelier to be new in another.
    one, other = ([is_new_opening(seed, f"s{n}") for n in range(4000)] for seed in (1, 2))
    both = mean(a and b for a, b in zip(one, other, strict=True))
    assert both == pytest.approx(mean(one) * mean(other), abs=0.015)


def test_a_share_is_as_often_below_the_range_as_above() -> None:
    luck = Random(1)
    found = [a_share(luck, (0.05, 0.12)) for _ in range(20_000)]
    assert mean(value < 0.05 for value in found) == pytest.approx(0.025, abs=0.005)
    assert mean(value > 0.12 for value in found) == pytest.approx(0.025, abs=0.005)
    assert 0.12 < max(found) < 0.25


def test_what_cannot_be_is_refused() -> None:
    store, rows, shoppers = a_store(42, 3)
    with pytest.raises(ValueError, match="missing store"):
        is_new_opening(42, " ")
    for wrong in ((), a_store(42, 4)[1]):
        with pytest.raises(ValueError, match="one store"):
            usual_week_cents(store, wrong, shoppers, hoped=True)
