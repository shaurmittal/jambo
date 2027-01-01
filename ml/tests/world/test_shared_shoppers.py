"""What an owner allows for when more shoes share the same shoppers (world/shared_shoppers.py)."""

from statistics import mean

import pytest

from jambo_ml.simulate.world.shared_shoppers import (
    ALLOWS_FOR,
    NEVER_THINKS,
    SharedShoppers,
    shared_shoppers,
)


def test_who_allows_for_all_of_it_plans_for_the_same_sales_in_all() -> None:
    rule = SharedShoppers(1.0)
    assert rule.part(now=176, then=620) * 620 == pytest.approx(176)
    assert rule.part(now=600, then=300) == pytest.approx(2)  # and fewer shoes sell more each


def test_who_never_thinks_of_it_buys_as_ever() -> None:
    assert SharedShoppers(0.0).part(now=176, then=620) == 1


def test_most_allow_for_a_part() -> None:
    part = SharedShoppers(0.5).part(now=100, then=400)
    assert part == pytest.approx(0.5)


@pytest.mark.parametrize(("now", "then"), [(0, 300), (300, 0), (0, 0)])
def test_with_nothing_to_go_by_nothing_changes(now: float, then: float) -> None:
    assert SharedShoppers(1.0).part(now=now, then=then) == 1


def test_owners_differ_and_one_in_five_never_thinks_of_it() -> None:
    drawn = [shared_shoppers(7, f"store-{n}").allows_for for n in range(4000)]
    never = mean(part == 0 for part in drawn)
    others = [part for part in drawn if part]
    assert never == pytest.approx(NEVER_THINKS, abs=0.02)
    assert ALLOWS_FOR[0] <= min(others) < ALLOWS_FOR[0] + 0.02
    assert ALLOWS_FOR[1] - 0.02 < max(others) <= ALLOWS_FOR[1]
    assert shared_shoppers(7, "store-3") == shared_shoppers(7, "store-3")
    assert shared_shoppers(8, "store-3") != shared_shoppers(7, "store-3")


@pytest.mark.parametrize("part", [-0.1, 1.1, float("nan")])
def test_an_impossible_owner_is_refused(part: float) -> None:
    with pytest.raises(ValueError, match="impossible way to plan"):
        SharedShoppers(part)


def test_impossible_shelves_and_nameless_stores_are_refused() -> None:
    with pytest.raises(ValueError, match="less than nothing"):
        SharedShoppers(1.0).part(now=-1, then=3)
    with pytest.raises(ValueError, match="store identity"):
        shared_shoppers(7, " ")
