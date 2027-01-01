"""Counts that cost hours and can be wrong, and a weekly look at the best (counts_are_work.py)."""

from collections import Counter
from datetime import date, timedelta
from statistics import mean, median

import pytest

from jambo_ml.simulate.world.counts_are_work import (
    BEST,
    BY_ONE,
    LOOKS_WEEKLY,
    OVERLOOKS,
    PAIRS_AN_HOUR,
    WRONG,
    CountsAreWork,
    best_shoes,
    counts_are_work,
    miscounted,
)

MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
RULE = CountsAreWork(pairs_an_hour=300, wrong=0.02, weekday=0)


# --- How one shop counts ---


def test_the_draws_fill_their_ranges() -> None:
    drawn = [counts_are_work(42, f"store-{n}") for n in range(4000)]
    for values, (low, high) in (
        ([rule.pairs_an_hour for rule in drawn], PAIRS_AN_HOUR),
        ([rule.wrong for rule in drawn], WRONG),
    ):
        assert low <= min(values) < low + 0.02 * (high - low)
        assert high - 0.02 * (high - low) < max(values) <= high
    assert mean(rule.wrong for rule in drawn) == pytest.approx(0.02, rel=0.03)
    assert median(r.pairs_an_hour for r in drawn) == pytest.approx(300, rel=0.05)  # by ratio


def test_one_owner_in_three_looks_weekly_on_a_weekday_of_their_own() -> None:
    days = Counter(counts_are_work(7, f"store-{n}").weekday for n in range(4000))
    assert 1 - days.pop(None) / 4000 == pytest.approx(LOOKS_WEEKLY, abs=0.03)
    assert set(days) == set(range(7))
    assert max(days.values()) < 1.4 * min(days.values())


def test_the_same_shop_is_drawn_the_same_and_another_seed_is_not() -> None:
    first = [counts_are_work(42, f"store-{n}") for n in range(50)]
    assert first == [counts_are_work(42, f"store-{n}") for n in range(50)]
    assert first != [counts_are_work(43, f"store-{n}") for n in range(50)]


def test_a_fast_counter_is_as_often_wrong_as_a_slow_one() -> None:
    drawn = [counts_are_work(11, f"store-{n}") for n in range(4000)]
    fast = [rule.wrong for rule in drawn if rule.pairs_an_hour > 300]
    slow = [rule.wrong for rule in drawn if rule.pairs_an_hour <= 300]
    assert mean(fast) == pytest.approx(mean(slow), rel=0.05)


@pytest.mark.parametrize("name", ["", " ", None])
def test_a_shop_needs_a_name(name: str) -> None:
    with pytest.raises(ValueError, match="identity"):
        counts_are_work(42, name)


@pytest.mark.parametrize(
    "numbers", [(0, 0.02, 0), (float("nan"), 0.02, 0), (300, -0.1, 0), (300, 1.1, 0), (300, 0, 7)]
)
def test_an_impossible_way_to_count_is_refused(numbers: tuple) -> None:
    with pytest.raises(ValueError, match="impossible way"):
        CountsAreWork(*numbers)


def test_hours_go_by_the_pairs() -> None:
    assert RULE.hours(0) == 0
    assert RULE.hours(900) == 3
    with pytest.raises(ValueError, match="less than nothing"):
        RULE.hours(-1)


# --- The weekly look ---

SOLD = {(f"style-{n}", "black"): n for n in range(10)}


def test_the_fifth_that_sells_best_is_looked_at_on_one_evening_of_the_week() -> None:
    assert best_shoes(RULE, MONDAY, SOLD) == (("style-9", "black"), ("style-8", "black"))
    for n in range(1, 7):
        assert best_shoes(RULE, MONDAY + n * DAY, SOLD) == ()
    assert best_shoes(RULE, MONDAY + 7 * DAY, SOLD)


def test_who_never_does_it_never_does_it() -> None:
    never = CountsAreWork(300, 0.02, None)
    assert not any(best_shoes(never, MONDAY + n * DAY, SOLD) for n in range(7))


def test_a_shop_with_few_shoes_looks_at_one_at_least() -> None:
    assert best_shoes(RULE, MONDAY, {("a", "red"): 3, ("b", "red"): 1}) == (("a", "red"),)
    assert best_shoes(RULE, MONDAY, {}) == ()


def test_what_sold_nothing_is_none_of_the_best() -> None:
    sold = dict.fromkeys(SOLD, 0) | {("style-3", "black"): 2}
    assert best_shoes(RULE, MONDAY, sold) == (("style-3", "black"),)


def test_two_that_sell_alike_go_by_their_name() -> None:
    alike = {(name, "red"): 4 for name in "dbcae"}
    assert best_shoes(RULE, MONDAY, alike) == (("a", "red"),)
    assert len(alike) * BEST == 1


# --- A count that is wrong ---

SIZES = [f"style/black/{n}" for n in range(20_000)]


def test_one_to_three_of_a_hundred_are_wrong_and_mostly_by_one() -> None:
    found = miscounted(RULE, 42, "store-1", MONDAY, SIZES)
    assert len(found) / len(SIZES) == pytest.approx(0.02, rel=0.15)
    assert set(found.values()) == {-2, -1, 1, 2}
    by_one = mean(abs(wrong) == 1 for wrong in found.values())
    assert by_one == pytest.approx(BY_ONE, abs=0.05)
    assert mean(wrong < 0 for wrong in found.values()) == pytest.approx(OVERLOOKS, abs=0.07)


def test_who_counts_well_is_never_wrong() -> None:
    assert miscounted(CountsAreWork(300, 0.0, 0), 42, "store-1", MONDAY, SIZES) == {}


def test_what_else_is_counted_changes_nothing_for_a_size() -> None:
    whole = miscounted(RULE, 42, "store-1", MONDAY, SIZES)
    some = miscounted(RULE, 42, "store-1", MONDAY, reversed(SIZES[:5000]))
    assert some == {name: wrong for name, wrong in whole.items() if name in set(SIZES[:5000])}
    assert list(some) == sorted(some)


def test_another_day_and_another_shop_are_wrong_about_other_sizes() -> None:
    one = miscounted(RULE, 42, "store-1", MONDAY, SIZES)
    for other in (
        miscounted(RULE, 42, "store-1", MONDAY + DAY, SIZES),
        miscounted(RULE, 42, "store-2", MONDAY, SIZES),
        miscounted(RULE, 43, "store-1", MONDAY, SIZES),
    ):
        assert len(set(one) & set(other)) < 0.1 * len(one)
