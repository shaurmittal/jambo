"""Shoes of which few sizes are left (world/broken_runs.py)."""

from statistics import mean

import pytest

from jambo_ml.simulate.world.broken_runs import (
    LOOKS_BROKEN_BELOW,
    NO_EFFECT,
    STILL_SEEN,
    BrokenRuns,
    as_they_see_it,
    broken_runs,
    passed_over,
)

RULE = BrokenRuns(below=0.5, still_seen=0.4)
BOOT, CLOG = "shop/boot/black", "shop/clog/red"


def misses(rule: BrokenRuns, share: float, many: int = 4000) -> float:
    there = {BOOT: share}
    return mean(
        BOOT in passed_over(rule, 1, "shop", f"day/{n}", [f"{BOOT}/9"], there) for n in range(many)
    )


def test_shops_differ_and_some_know_no_such_effect() -> None:
    drawn = [broken_runs(1, f"shop-{n}") for n in range(2000)]
    assert abs(mean(rule.still_seen == 1 for rule in drawn) - NO_EFFECT) < 0.03
    rest = [rule.still_seen for rule in drawn if rule.still_seen < 1]
    assert STILL_SEEN[0] <= min(rest) < 0.35 and 0.85 < max(rest) <= STILL_SEEN[1]
    assert all(LOOKS_BROKEN_BELOW[0] <= rule.below <= LOOKS_BROKEN_BELOW[1] for rule in drawn)
    assert broken_runs(1, "shop-1") == drawn[1]


def test_a_shoe_with_enough_sizes_is_seen_by_all() -> None:
    assert RULE.seen(1.0) == RULE.seen(0.5) == 1.0
    assert misses(RULE, 0.5) == 0


def test_the_fewer_sizes_the_fewer_see_it() -> None:
    assert RULE.seen(0.25) == pytest.approx(0.7)
    assert RULE.seen(0.0) == pytest.approx(0.4)
    assert misses(RULE, 0.25) == pytest.approx(0.3, abs=0.03)
    assert misses(RULE, 0.05) > misses(RULE, 0.25) > misses(RULE, 0.45) > 0


def test_who_overlooks_it_with_more_sizes_does_so_with_fewer() -> None:
    for n in range(500):
        wants = [f"{BOOT}/9"]
        many = passed_over(RULE, 1, "shop", f"day/{n}", wants, {BOOT: 0.4})
        few = passed_over(RULE, 1, "shop", f"day/{n}", wants, {BOOT: 0.1})
        assert many <= few


def test_no_effect_is_no_effect() -> None:
    assert misses(BrokenRuns(0.6, 1.0), 0.01) == 0


def test_a_shoe_that_is_gone_is_left_to_the_wall() -> None:
    wants = [f"{BOOT}/9"]
    assert not any(passed_over(RULE, 1, "shop", f"day/{n}", wants, {}) for n in range(200))


def test_each_shoe_has_a_throw_of_its_own_and_only_wishes_are_looked_at() -> None:
    there = {BOOT: 0.05, CLOG: 0.05, "shop/mule/tan": 0.05}
    wants = [f"{BOOT}/9", f"{CLOG}/9"]
    seen = {passed_over(RULE, 1, "shop", f"day/{n}", wants, there) for n in range(300)}
    assert seen == {frozenset(), frozenset({BOOT}), frozenset({CLOG}), frozenset({BOOT, CLOG})}


def test_odd_pairs_catch_the_eye_less_of_somebody_who_looks_around() -> None:
    menu = [(f"{BOOT}/9", 2.0), (f"{CLOG}/9", 1.0), ("shop/mule/tan/9", 3.0)]
    seen = as_they_see_it(RULE, menu, {BOOT: 0.25, CLOG: 1.0})
    assert seen == [(f"{BOOT}/9", pytest.approx(1.4)), (f"{CLOG}/9", 1.0), ("shop/mule/tan/9", 3.0)]


@pytest.mark.parametrize("bad", [(-0.1, 0.5), (0.5, 1.1), (float("nan"), 0.5), ("0.5", 0.5)])
def test_impossible_numbers_are_refused(bad: tuple) -> None:
    with pytest.raises(ValueError):
        BrokenRuns(*bad)


def test_what_is_missing_is_refused() -> None:
    with pytest.raises(ValueError):
        broken_runs(1, " ")
    for share in (-0.1, 1.1):
        with pytest.raises(ValueError):
            RULE.seen(share)
