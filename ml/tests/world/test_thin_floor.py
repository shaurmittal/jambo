"""Sales that go with the hours on the floor, and hours that somebody has to be paid for."""

from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.people import OWNER, STANDS_IN, Shift
from jambo_ml.simulate.world.thin_floor import (
    GOES_WITH_HOURS,
    LEAST,
    OWNER_CAN,
    ThinFloor,
    cover_hours,
    owner_can,
    thin_floor,
    usual_hours,
    won_with,
)

MONDAY = date(2026, 1, 5)


def week(*shifts: Shift, days: int = 7) -> dict[date, tuple[Shift, ...]]:
    return {MONDAY + timedelta(days=n): shifts for n in range(days)}


def test_a_usual_day_wins_as_many_and_fewer_hours_win_fewer() -> None:
    rule = ThinFloor(goes_with_hours=0.4)
    assert won_with(rule, 20, 20) == 1
    assert won_with(rule, 18, 20) == pytest.approx(0.9**0.4)
    assert won_with(rule, 10, 20) < won_with(rule, 15, 20) < 1 < won_with(rule, 25, 20)
    # Each further hour adds less than the one before it.
    first, second = (won_with(rule, 20 + n, 20) - won_with(rule, 15 + n, 20) for n in (5, 10))
    assert second < first
    assert won_with(rule, 0, 20) == LEAST


def test_there_are_shops_where_hours_hardly_matter() -> None:
    assert won_with(ThinFloor(goes_with_hours=0.0), 1, 20) == 1


def test_shops_differ_within_the_ranges() -> None:
    drawn = [thin_floor(42, f"store-{n}").goes_with_hours for n in range(400)]
    least, most, _ = GOES_WITH_HOURS
    assert least <= min(drawn) < 0.05
    assert 0.43 < max(drawn) <= most
    assert mean(drawn) == pytest.approx(sum(GOES_WITH_HOURS) / 3, abs=0.02)
    can = [owner_can(42, f"store-{n}") for n in range(400)]
    assert OWNER_CAN[0] <= min(can) < max(can) <= OWNER_CAN[1]
    with pytest.raises(ValueError, match="missing store identity"):
        thin_floor(42, "")


def test_the_usual_hours_are_those_of_each_day_of_the_week() -> None:
    days = week(Shift(10, 18, OWNER), days=5)
    days[MONDAY + timedelta(days=7)] = (Shift(10, 14, OWNER),)
    assert usual_hours(days) == (6, 8, 8, 8, 8, 0, 0)


def test_a_stand_in_and_the_owners_too_many_hours_have_to_be_found() -> None:
    assert cover_hours(week(Shift(10, 18, OWNER)), can=56) == 0
    assert cover_hours(week(Shift(10, 18, OWNER)), can=50) == 6
    assert cover_hours(week(Shift(10, 18, STANDS_IN), days=2), can=50) == 16
    # Those of the staff are in the wages.
    assert cover_hours(week(Shift(10, 18, "person-01-1")), can=0) == 0
    assert cover_hours({}, can=50) == 0
