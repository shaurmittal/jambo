"""People who leave when their hours are cut, and an owner who wears out."""

from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.people import Person
from jambo_ml.simulate.world.worn_out import (
    PATIENT_WEEKS,
    TiredOwner,
    falls_ill,
    needed,
    somebody_new,
    tired_owner,
    wants_to_leave,
    without,
    worn,
)

DAY = date(2026, 3, 2)
LONG = 7 * PATIENT_WEEKS[1]


def gone_within(lost: float, days: int) -> float:
    """Of 300 people, how many have gone after so many days with so much less."""
    gone = 0
    for n in range(300):
        gone += any(
            wants_to_leave(7, "s", f"p{n}", DAY + timedelta(d), lost=lost, for_days=d)
            for d in range(days)
        )
    return gone / 300


def test_who_loses_little_stays_and_who_loses_much_goes() -> None:
    assert gone_within(0.09, 180) == 0
    assert gone_within(0.3, 180) < gone_within(0.6, 180)
    assert gone_within(0.6, 180) > 0.7


def test_nobody_goes_in_the_first_week() -> None:
    assert gone_within(1.0, 7) == 0


def test_an_owner_keeps_up_about_50_to_60_hours_with_the_office() -> None:
    hours = [tired_owner(7, f"s{n}").floor_hours for n in range(300)]
    assert all(31 <= one <= 61 for one in hours)
    assert 40 < sum(hours) / len(hours) < 52


def test_worn_out_goes_from_nothing_to_all() -> None:
    rule = TiredOwner(floor_hours=45, worse=0.2, slips=1.5, ill_a_week=0.1)
    assert [worn(rule, h) for h in (20, 45)] == [0, 0]
    assert 0 < worn(rule, 54) < worn(rule, 60) < 1
    assert worn(rule, 90) == 1
    days = [DAY + timedelta(n) for n in range(2000)]
    assert not any(falls_ill(rule, 7, "s", day, 0.0) for day in days)
    ill = sum(falls_ill(rule, 7, "s", day, 1.0) > 0 for day in days)
    assert ill / (2000 / 7) == pytest.approx(0.1, abs=0.04)


def test_somebody_new_has_the_place_until_the_next_one_would_have_come() -> None:
    old = Person("person-01-1", 0, DAY - timedelta(100), DAY + timedelta(200))
    after = Person("person-01-2", 0, DAY + timedelta(230), None)
    people, who = without((old, after), "person-01-1", DAY)
    assert who is old and not people[0].works_on(DAY)
    people = somebody_new(people, 0, 2, DAY, 20)
    assert people[-1].begins == DAY + timedelta(20)
    assert people[-1].leaves == after.begins
    # When the next one is nearly there nobody else is looked for.
    assert somebody_new(people[:2], 0, 2, DAY + timedelta(220), 20) == people[:2]


def test_half_the_hours_need_half_the_people() -> None:
    assert [needed(4, bps) for bps in (10_000, 5_000, 2_600, 0)] == [4, 2, 2, 0]
