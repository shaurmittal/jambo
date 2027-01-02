"""older_range in whole shops (OLDER-RANGE.md)."""

from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.world.new_openings import is_new_opening

SEED, FIRST = 42, date(2026, 1, 5)
ON, OFF = replace(REBUILT, older_range=True), replace(REBUILT, older_range=False)


def test_it_is_off_and_says_what_it_needs() -> None:
    assert not WorldOptions().older_range
    with pytest.raises(ValueError, match="older_range is about"):
        WorldOptions(older_range=True)


def test_an_older_shop_begins_with_shoes_from_years_before_and_a_new_one_does_not() -> None:
    seen = set()
    for index in range(8):
        now, was = (world_store(SEED, index, FIRST, 30, options) for options in (ON, OFF))
        new = is_new_opening(SEED, now.store.store_id)
        drawn = now.source["resolved"].get("older_range")
        a, b = now.demand.goods.left(FIRST), was.demand.goods.left(FIRST)
        if new:
            assert drawn is None and a == b
            seen.add("new")
            continue
        for name in drawn:
            item = tuple(name.split("/"))
            assert a[item] < b.get(item, 1.0) or b.get(item, 1.0) == 0
        assert {i: p for i, p in a.items() if "/".join(i) not in drawn} == {
            i: p for i, p in b.items() if "/".join(i) not in drawn
        }
        # How many ask is measured against the first day, old shoes and all.
        assert now.demand.range_on(FIRST) == pytest.approx(now.demand.opening)
        seen.add("older" if drawn else "older, all new")
    assert {"new", "older"} <= seen
