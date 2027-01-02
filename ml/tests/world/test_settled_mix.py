"""Where the first day's stock of an older shop lies (docs/world/SETTLED-MIX.md)."""

from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.world.catalog import Variant
from jambo_ml.simulate.world.settled_mix import seen_to_sell, settled_mix

DAY = date(2026, 1, 5)
HIT, SLOW = ("hit", "black"), ("slow", "black")


def row(style: str, size: int, units: int, cost: int = 5_000) -> Variant:
    return Variant("s", style, "black", size, str(size), "b", DAY, cost, 2 * cost, units)


EVEN = [row(style, size, 4) for style in ("hit", "slow") for size in range(3)]


def test_what_sells_gets_more_for_the_same_money() -> None:
    now = settled_mix(EVEN, {HIT: 90.0, SLOW: 10.0}, (0.25, 0.5, 0.25))
    assert sum(r.opening_units * r.cost_cents for r in now) == 24 * 5_000
    units = {(r.style_id, r.size_index): r.opening_units for r in now}
    assert units["hit", 1] > units["hit", 0] > units["slow", 0] >= 1
    assert [replace(r, opening_units=0) for r in now] == [replace(r, opening_units=0) for r in EVEN]


def test_every_size_keeps_one_and_none_gets_a_first() -> None:
    rows = [*EVEN, row("hit", 3, 0)]
    now = settled_mix(rows, {HIT: 100.0, SLOW: 0.0}, (0.2, 0.3, 0.2, 0.3))
    assert [r.opening_units for r in now if r.style_id == "slow"] == [1, 1, 1]
    assert now[-1].opening_units == 0


def test_it_never_costs_more_when_shoes_cost_different_sums() -> None:
    rows = [row("hit", 0, 5, 7_001), row("slow", 0, 9, 3_333)]
    now = settled_mix(rows, {HIT: 3.0, SLOW: 2.0}, (1.0,))
    was, is_ = (sum(r.opening_units * r.cost_cents for r in each) for each in (rows, now))
    assert was - 7_001 < is_ <= was


def test_nothing_to_go_by_leaves_it_as_it_was() -> None:
    assert settled_mix(EVEN, {HIT: 0.0, SLOW: 0.0}, (1.0, 1.0, 1.0)) == tuple(EVEN)
    assert settled_mix([], {}, ()) == ()


def test_a_large_shop_has_seen_more_clearly() -> None:
    appeal = {("s" + str(n), "red"): 1.0 for n in range(200)}

    def off(sold: float) -> float:
        seen = seen_to_sell(1, "s", appeal, sold)
        return sum(abs(x / (sold / 200) - 1) for x in seen.values()) / 200

    assert off(200_000) < 0.05 < off(2_000)
    assert min(seen_to_sell(1, "s", appeal, 50).values()) >= 0
    with pytest.raises(ValueError, match="less than nothing"):
        seen_to_sell(1, "s", appeal, -1)


def test_each_shoe_has_a_luck_of_its_own() -> None:
    seen = seen_to_sell(1, "s", {(f"s{n}", "red"): 1.0 for n in range(50)}, 50 * 25.0)
    off = [x / 25 - 1 for x in seen.values()]
    assert min(off) < -0.2 and max(off) > 0.2
    assert abs(sum(off) / 50) < 0.1
