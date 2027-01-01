"""An owner with only so much time in an evening (docs/world/OWNER-EVENINGS.md)."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.owner_evenings import (
    FIRST,
    Due,
    OwnerEvenings,
    looked_at,
    minutes_tonight,
    order_of_tasks,
    owner_evenings,
    quiet_minutes,
    shares,
    uses_quiet,
)
from jambo_ml.simulate.world.worn_out import OFFICE_HOURS

RULE = OwnerEvenings(
    minutes=100,
    tired=0.5,
    full_day=0.4,
    first="the money",
    sticks_to_it=0.8,
    looks=1.0,
    orders=10.0,
    tags=1.0,
    checks=3.0,
    pays=2.0,
    counts=1.0,
    reminded_after=7,
)


def minutes(floor: float = 0, sold: int = 0, away: bool = False) -> float:
    return minutes_tonight(RULE, on_the_floor=floor, sold=sold, most_sold=20, away=away)


def test_an_evening_is_shorter_after_a_long_day_and_shorter_still_after_a_full_one() -> None:
    assert minutes() == minutes(sold=20) == 100  # who was not there is not tired
    assert minutes(floor=5) == 75
    assert minutes(floor=10) == minutes(floor=14) == 50
    assert minutes(floor=10, sold=20) == pytest.approx(30)
    assert minutes(away=True) == 0


def test_the_first_job_does_not_take_the_whole_evening_while_others_wait() -> None:
    needs = {"pay": 500.0, "check": 5.0, "stock": 500.0}
    found = shares(RULE, 100, needs, ("stock", "pay", "check"))
    # 80 of 100, 16 of the 20 left, 3.2 of the 4 left. What is over goes to the first again.
    assert found == pytest.approx({"stock": 80.8, "pay": 16.0, "check": 3.2})
    assert sum(found.values()) == pytest.approx(100)


def test_nobody_spends_time_on_what_is_not_there() -> None:
    needs = {"pay": 4.0, "check": 0.0, "stock": 95.0}
    assert shares(RULE, 100, needs, ("stock", "pay", "check")) == pytest.approx(needs)
    assert sum(shares(RULE, 100, {}, ("stock", "pay", "check")).values()) == 0


def test_what_sells_and_what_has_waited_comes_first() -> None:
    due = {
        "slow": Due(0, 0, "x"),
        "hit": Due(20, 0, "x"),
        "waits": Due(0, 40, "y"),
        "usual": Due(3, 1, "y"),
    }
    # The hit costs a look and an order to x, the other a look and an order to y.
    assert looked_at(RULE, due, 22) == (("waits", "hit"), 22)
    assert looked_at(RULE, due, 24) == (("waits", "hit", "usual", "slow"), 24)
    assert looked_at(RULE, due, 11) == (("waits",), 11)
    assert looked_at(RULE, due, 10) == ((), 0)


def test_each_owner_has_an_order_of_their_own() -> None:
    owners = Counter(owner_evenings(42, f"store-{n}").first for n in range(3_000))
    assert {name: n / 3_000 for name, n in owners.items()} == pytest.approx(FIRST, abs=0.03)
    days = [date(2026, 1, 5) + timedelta(days=n) for n in range(60)]
    for first, orders in (("the money", 1), ("the stock", 1), ("as it comes", 6)):
        rule = replace(RULE, first=first)
        assert len({order_of_tasks(rule, 42, "store-7", day) for day in days}) == orders


def test_what_makes_no_sense_is_refused() -> None:
    with pytest.raises(ValueError, match="identity"):
        owner_evenings(42, "")
    with pytest.raises(ValueError, match="impossible day"):
        minutes_tonight(RULE, on_the_floor=1, sold=3, most_sold=2, away=False)
    for wrong in (
        {"minutes": -1},
        {"tired": 1.1},
        {"first": "nothing"},
        {"looks": 0},
        {"sticks_to_it": 0},
        {"reminded_after": 0},
    ):
        with pytest.raises(ValueError, match="impossible evenings"):
            replace(RULE, **wrong)


def quiet(sold: int, everybody: float = 20, share: float = 0.5) -> float:
    return quiet_minutes(share, on_the_floor=10, all_hours=everybody, sold=sold, minutes_each=12)


def test_a_quiet_day_leaves_time_at_the_counter_and_a_full_one_none() -> None:
    assert quiet(0) == 300
    assert quiet(0) > quiet(10) > quiet(40) > quiet(100) == 0
    assert quiet_minutes(0.5, on_the_floor=0, all_hours=20, sold=3, minutes_each=12) == 0


def test_fewer_people_on_the_floor_leave_the_owner_less_of_it() -> None:
    assert quiet(15, everybody=10) < quiet(15, everybody=20)


def test_the_office_hours_are_about_those_that_tire_an_owner() -> None:
    """Two rules of this world count them, so they should not be far apart."""
    shares = [uses_quiet(42, f"s{n}") for n in range(300)]
    assert all(0.1 <= share <= 0.5 for share in shares)
    # 38 hours a week on the floor, half of them quiet.
    week = [38 * 0.5 * share for share in shares]
    low, high = OFFICE_HOURS
    assert low - 3 < min(week) and max(week) < high


def test_an_impossible_day_at_the_counter_is_refused() -> None:
    with pytest.raises(ValueError, match="impossible day"):
        quiet_minutes(0.5, on_the_floor=10, all_hours=8, sold=0, minutes_each=12)
