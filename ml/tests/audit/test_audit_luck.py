"""The yardsticks of luck.py have to say what the simulator's shoppers really do."""

from collections import Counter
from datetime import date, timedelta
from math import sqrt

import polars as pl
import pytest

from jambo_ml.simulate.assembly import WorldDemand, WorldOptions, world_store
from jambo_ml.simulate.audit import luck
from jambo_ml.simulate.audit.dice import WITH_SHOPS
from jambo_ml.simulate.core.clock import business_days

MONDAY = date(2026, 1, 5)
FIRST = MONDAY + timedelta(days=210)
WEEKS = [FIRST + timedelta(days=n) for n in range(28)]


def shoppers(index: int, options: WorldOptions = WITH_SHOPS) -> WorldDemand:
    return world_store(42, index, MONDAY, 300, options).demand


def asked(store: WorldDemand, discounts: dict[str, int]) -> Counter[str]:
    return Counter(
        request.first_choice
        for day in business_days(store.store, FIRST, 28)
        for request in store.requests_for(day, discounts).requests
    )


@pytest.mark.parametrize("discount", [0, 4000])
def test_what_is_left_after_knowing_every_day_is_the_luck_of_counting(discount: int) -> None:
    """With every setting on. A count by pure luck is off by the root of what was expected."""
    off, spread = [], []
    for index in (0, 1, 2, 3, 4, 5, 8, 9):
        store = shoppers(index)
        # Every third size is marked down, so that a discount has to move the shoppers.
        deals = {v.variant_id: discount for v in store.rows[::3] if discount}
        told = luck.knows_every_day(store, WEEKS, lambda day, deals=deals: deals)
        real = asked(store, deals)
        assert set(real) <= set(told)
        expected = sum(told.values())
        off.append((sum(real.values()) - expected) / sqrt(expected))
        spread += [(real[v] - units) ** 2 / units for v, units in told.items() if units >= 1]
    assert max(map(abs, off)) < 4
    assert abs(sum(off)) / sqrt(len(off)) < 3
    assert len(spread) > 300
    assert sum(spread) / len(spread) == pytest.approx(1, abs=0.2)


def test_the_morning_is_told_nothing_that_comes_later() -> None:
    """Weather, shocks and how busy a day is come out as averages, and never as they were."""
    store = shoppers(0)
    one = luck.knows_the_morning(store, WEEKS, {})
    every = luck.knows_every_day(store, WEEKS, lambda day: {})
    assert set(one) == set(every)
    assert one != every
    longer = luck.knows_the_morning(store, WEEKS[:7], {})
    assert 0 < sum(longer.values()) < sum(one.values())


def test_over_many_stores_the_morning_is_right_on_average() -> None:
    # By how much each store is off, as a ratio. The middle must not lean to one side.
    ratios = []
    for index in range(40):
        store = shoppers(index)
        told = sum(luck.knows_the_morning(store, WEEKS, {}).values())
        real = sum(luck.knows_every_day(store, WEEKS, lambda day: {}).values())
        ratios.append(told / real)
    assert sorted(ratios)[20] == pytest.approx(1, abs=0.1)


def test_it_refuses_a_run_in_which_shoppers_stay_at_home() -> None:
    from dataclasses import replace

    store = shoppers(0, replace(WITH_SHOPS, lost_shoppers=True))
    with pytest.raises(ValueError, match="stays at home"):
        luck.knows_the_morning(store, WEEKS, {})
    with pytest.raises(ValueError, match="rules per store"):
        luck.knows_the_morning(shoppers(0, WorldOptions()), WEEKS, {})


def test_a_miss_is_all_the_errors_as_a_share_of_the_units() -> None:
    made = pl.DataFrame(
        {
            "cutoff": [MONDAY, MONDAY],
            "store_id": ["s", "s"],
            "variant_id": ["s/a/red/S", "s/a/red/M"],
            "own": [3.0, 1.0],
            "curve": [2.0, 2.0],
            "morning": [1.0, 3.0],
            "day": [1.0, 3.0],
            "wanted": [1, 3],
        }
    )
    found = luck.levels(made)
    assert found["a size"] == {"own": 1.0, "curve": 0.5, "morning": 0.0, "day": 0.0}
    assert found["a style in a colour"]["own"] == 0


def test_the_middle_count_is_the_guess_with_the_smallest_miss() -> None:
    assert luck.middle_counts([0.0, 0.2, 0.69, 0.7, 1.0, 5.0, 1000.0]) == [0, 0, 0, 1, 1, 5, 1000]
