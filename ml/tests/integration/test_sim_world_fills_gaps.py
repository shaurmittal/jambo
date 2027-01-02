"""fills_gaps in whole shops (FILLS-GAPS.md)."""

from collections import Counter
from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.run import run_stores

SEED, INDEX, FIRST, DAYS = 6505, 2, date(2026, 1, 5), 220
ON, OFF = replace(REBUILT, fills_gaps=True), replace(REBUILT, fills_gaps=False)


def test_it_is_off_and_says_what_it_needs() -> None:
    assert not WorldOptions().fills_gaps
    with pytest.raises(ValueError, match="fills_gaps is about"):
        WorldOptions(fills_gaps=True)


def left_by_day(options: WorldOptions) -> tuple[Counter, Counter, int]:
    """Shoes that went back, shoes dropped for new ones, and how many go for each that comes."""
    scenario = world_store(SEED, INDEX, FIRST, DAYS, options)
    drawn = scenario.source["resolved"]["level_shelves"]["per_arrival"]
    ((observed, hidden),) = run_stores(run_id="gaps", scenarios=[scenario])
    shoe = {row.variant_id: (row.style_id, row.color) for row in observed.catalog}
    back = {(shoe[row.variant_id], row.day) for row in observed.brand_deals if row.agreed}
    went, made_way = Counter(), Counter()
    for row in hidden.range_drops:
        kind = went if ((row.style_id, row.color), row.day) in back else made_way
        kind[row.day] += 1
    return went, made_way, drawn


def test_what_went_back_is_not_made_up_for_by_dropping_one_more() -> None:
    went, before, one_for_one = left_by_day(OFF)
    assert one_for_one == 1 and sum(went.values()) >= 1
    went, now, _ = left_by_day(ON)
    first = min(went)
    # Until a shoe goes back nothing is different, and then the next look takes fewer.
    assert {day: n for day, n in now.items() if day <= first} == {
        day: n for day, n in before.items() if day <= first
    }
    after = min(day for day in before if day > first)
    gone = sum(n for day, n in went.items() if day < after)
    assert now[after] == max(0, before[after] - gone)
