"""An owner who also goes by what a size sold in the year before (docs/world/YEAR-MEMORY.md)."""

from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.buying import Buyer, Line, plan
from jambo_ml.simulate.world.calendar import USUAL_CALENDAR
from jambo_ml.simulate.world.habits import USUAL
from jambo_ml.simulate.world.merchant import Snapshot, Terms, decide
from jambo_ml.simulate.world.season_view import SeasonView
from jambo_ml.simulate.world.year_memory import (
    NEVER_LOOKS,
    WEEKS,
    Before,
    YearMemory,
    what_it_sold_before,
    year_memory,
)

D = date(2027, 3, 1)
OWNERS = [year_memory(seed, f"s{n}") for seed in range(8) for n in range(250)]


def test_most_owners_look_and_each_in_their_own_way() -> None:
    assert mean(rule.weeks is None for rule in OWNERS) == pytest.approx(NEVER_LOOKS, abs=0.03)
    weeks = [rule.weeks for rule in OWNERS if rule.weeks is not None]
    low, high = WEEKS
    assert low <= min(weeks) < low * 1.03 and high * 0.97 < max(weeks) <= high
    assert mean(weeks) == pytest.approx((low + high) / 2, rel=0.03)
    assert year_memory(1, "s") == year_memory(1, "s") != year_memory(2, "s")
    with pytest.raises(ValueError, match="missing"):
        year_memory(1, " ")
    for wrong in (0, -1, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="impossible memory"):
            YearMemory(wrong)


def test_it_counts_as_much_as_was_seen_and_never_more_than_the_owner_says() -> None:
    rule = YearMemory(8.0)
    assert what_it_sold_before(rule, sold=30, evenings=300, days=320) == Before(30, 300, 320, 56)
    assert what_it_sold_before(rule, sold=1, evenings=10, days=320) == Before(1, 10, 320, 10)
    # Never there, or nothing remembered: there is nothing to go by.
    assert what_it_sold_before(rule, sold=0, evenings=0, days=320) is None
    assert what_it_sold_before(YearMemory(None), sold=30, evenings=300, days=320) is None
    for wrong in ((-1, 1, 1), (1, -1, 1), (1, 3, 2)):
        with pytest.raises(ValueError, match="impossible year"):
            what_it_sold_before(rule, sold=wrong[0], evenings=wrong[1], days=wrong[2])


def target(sold: int, before: Before | None, *, days: int = 28, **more: object) -> int:
    """What the owner orders of a size that is gone. They look every evening and forget nothing."""
    seen = Snapshot("s/a/black/8", D, 0, 0, sold, 3, 10**9, days, None)
    terms = Terms(5_000, lead_days=27)
    told = {"review_days": 1, "skip_probability": 0.0, "keep_stocked": False} | more
    return decide(4, seen, terms, before=before, **told).order_units


def test_a_lucky_month_and_an_unlucky_one_count_for_less() -> None:
    usual = Before(sold=13, evenings=364, days=364, counts_as=84)  # one in four weeks
    assert target(1, None) == target(1, usual) == 1
    assert target(8, None) == 8
    # Eight in 28 days and one in each of three times 28 days: 11 in 112 days, so 2.75 in 28.
    assert target(8, usual) == 3
    # None in a month is not none at all.
    assert target(0, None) == 0
    assert target(0, replace(usual, sold=52)) == 3
    # Nothing was sold in the whole year before, so the eight are taken for less too.
    assert target(8, replace(usual, sold=0)) == 2


def test_it_is_the_sum_of_what_was_seen_to_the_last_unit() -> None:
    for sold in range(0, 9):
        for before in (Before(5, 50, 60, 50), Before(7, 91, 120, 30), Before(0, 1, 1, 1)):
            pace = (sold + before.sold * before.counts_as / before.evenings) / (
                28 + before.counts_as
            )
            found = target(sold, before)
            assert found - 1 < 28 * pace + 1e-9 and found >= 28 * pace - 1e-9


def test_a_margin_for_what_sells_all_year() -> None:
    """An isolated sale gets none. One of a size that sold all last year is not isolated."""
    own = {"adaptive": True, "habits": replace(USUAL, cover_pct=100, margin_pct=100)}
    once_a_month = Before(sold=13, evenings=364, days=364, counts_as=56)  # two in 56 days
    assert target(1, None, **own) == 1
    # Three in 84 days: one in 28, and its root on top, rounded up.
    assert target(1, once_a_month, **own) == 2
    assert target(0, once_a_month, **own) == target(0, once_a_month) == 1
    assert target(3, None, **own) == 5
    assert target(1, replace(once_a_month, sold=12), **own) == 1


def test_the_year_before_is_not_taken_for_the_month_that_was(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Who sees the seasons knows that a year has every month in it, and the last weeks one."""
    asked: list[tuple[date, int, int]] = []

    def percent(_: SeasonView, day: date, days_seen: int, days_ahead: int) -> int:
        asked.append((day, days_seen, days_ahead))
        return 100 if days_seen < 60 else 200

    monkeypatch.setattr(SeasonView, "percent", percent)
    view = SeasonView("USD", USUAL_CALENDAR, 0.9)
    before = Before(sold=13, evenings=364, days=364, counts_as=84)
    assert target(4, None, seasons=view) == 4
    asked.clear()
    # Four in 28 days as it is, and twice three in 84: ten in 112, so 2.5 in 28.
    assert target(4, before, seasons=view) == 3
    assert sorted(asked) == [(D, 28, 28), (D, 364 + 28, 28)]


def test_nobody_gets_anything_else_for_a_year() -> None:
    with pytest.raises(ValueError, match="invalid policy"):
        target(1, (1, 1, 1, 1))  # type: ignore[arg-type]


def test_a_refill_goes_by_it_and_a_first_buy_does_not() -> None:
    policy = Buyer(1, 0.0, 1, 0, launch_buffer_days=14)
    usual = Before(sold=13, evenings=364, days=364, counts_as=84)

    def bought(**told: object) -> int:
        seen = Snapshot("s/a/black/8", D, 0, 0, told.pop("sold"), 3, 10**9, 28, None)
        line = Line(seen, Terms(5_000, lead_days=27), **told)
        found = plan(4, "s", D, [line], policy, cash_cents=10**9, due_cents=0, reserved_cents=0)
        return sum(order.units for order in found.orders)

    assert (bought(sold=8), bought(sold=8, before=usual)) == (8, 3)
    launch = {"sold": 0, "announced_launch": D + timedelta(days=10)}
    assert bought(**launch) == bought(**launch, before=usual) == 1
