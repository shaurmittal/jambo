"""Owners who look at the books: when, what they cut, and when the hours come back."""

from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.cuts_hours import (
    Books,
    CutsHours,
    cuts_hours,
    hours_from_now_on,
    looks_tonight,
    with_hours,
)
from jambo_ml.simulate.world.fixed_costs import FixedCosts

D = date(2026, 1, 5)
RULE = CutsHours(look_every_days=30, step_bps=2000, least_bps=5000)


def after(hours: int, earned: int, owed: int = 1000, wages: int = 600) -> int:
    return hours_from_now_on(RULE, hours, Books(earned, owed, wages))


def test_a_loss_takes_a_step_off_down_to_the_least() -> None:
    assert after(10_000, 999) == 8000
    assert after(8000, 999) == 6000
    assert after(6000, 999) == 5000
    assert after(5000, -5000) == 5000


def test_who_breaks_even_changes_nothing() -> None:
    assert after(10_000, 1000) == 10_000
    assert after(6000, 1000) == 6000


def test_hours_come_back_once_the_store_could_have_paid_for_them() -> None:
    # From 60 to 80% of the hours costs a third more wages: 200 on top of 600.
    assert after(6000, 1199) == 6000
    assert after(6000, 1200) == 8000
    # Never over the usual, and the last part of a step costs less.
    assert after(9000, 1066) == 9000
    assert after(9000, 1067) == 10_000
    assert after(10_000, 10**9) == 10_000


def test_who_sends_nobody_home_does_not_hire_them_back_too_soon() -> None:
    """With the same sales a store does not go up and down for ever."""
    hours, seen = 10_000, []
    for _ in range(12):
        wages = 600 * hours // 10_000
        hours = after(hours, earned=850, owed=400 + wages, wages=wages)
        seen.append(hours)
    assert seen == [8000, 6000] + [6000] * 10


def test_a_store_without_staff_has_nothing_to_cut() -> None:
    costs = FixedCosts(500_00, 1, 0, 7, 0, 0.5, 1.0, 0.0, 30)
    assert with_hours(costs, 5000) == costs
    paid = replace(costs, wages_cents=1001)
    assert with_hours(paid, 5000) == replace(costs, wages_cents=500)
    assert with_hours(paid, 10_000) == paid


def test_an_owner_looks_after_each_whole_stretch_of_days() -> None:
    looks = [n for n in range(100) if looks_tonight(RULE, D, D + timedelta(days=n))]
    assert looks == [30, 60, 90]
    never = replace(RULE, look_every_days=None)
    assert not any(looks_tonight(never, D, D + timedelta(days=n)) for n in range(400))


def test_a_store_has_one_answer_and_others_have_their_own() -> None:
    assert cuts_hours(42, "store-1") == cuts_hours(42, "store-1") != cuts_hours(7, "store-1")
    rules = [cuts_hours(seed, f"store-{n}") for seed in (42, 7) for n in range(500)]
    assert mean(rule.look_every_days is None for rule in rules) == pytest.approx(0.3, abs=0.04)
    days = [rule.look_every_days for rule in rules if rule.look_every_days is not None]
    assert (min(days), max(days)) == (28, 91)
    assert mean(days) == pytest.approx(59.5, abs=2.5)
    assert all(500 <= rule.step_bps <= 3000 and 3000 <= rule.least_bps <= 9000 for rule in rules)
    # No part goes with another.
    for name, middle in (("step_bps", 1750), ("least_bps", 6000)):
        often = [getattr(r, name) > middle for r in rules if (r.look_every_days or 99) < 60]
        assert mean(often) == pytest.approx(0.5, abs=0.08)
    deep = [rule.least_bps > 6000 for rule in rules if rule.step_bps > 1750]
    assert mean(deep) == pytest.approx(0.5, abs=0.08)


def test_what_cannot_be_is_refused() -> None:
    for wrong in (
        {"look_every_days": 0},
        {"look_every_days": 2.5},
        {"step_bps": 0},
        {"least_bps": 0},
        {"least_bps": 10_001},
        {"step_bps": 0.5},
    ):
        with pytest.raises(ValueError, match="impossible way"):
            replace(RULE, **wrong)
    with pytest.raises(ValueError, match="impossible books"):
        Books(0, 5, 6)
    for hours in (4999, 10_001):
        with pytest.raises(ValueError, match="impossible hours"):
            after(hours, 0)
    with pytest.raises(ValueError, match="store identity"):
        cuts_hours(42, "")
