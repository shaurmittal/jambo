"""The people of a shop: who works when, and who comes and goes (docs/world/PEOPLE.md)."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.people import (
    OWNER,
    STANDS_IN,
    Person,
    Shift,
    Team,
    on_the_floor,
    owner_away,
    people,
    planned,
    team,
    works_today,
)

SEED, SHOP, OPEN = 42, "store-7", 10
MONDAY = date(2026, 1, 5)
YEAR = [MONDAY + timedelta(days=n) for n in range(364)]
# Eight open hours. Saturdays are full in the afternoon, and Sundays the shop is closed.
WEEK = tuple([(1.0, 1, 2, 2, 2, 2, 1, 1)] * 5 + [(2.0, 4, 8, 12, 12, 12, 6, 4)] + [(0.0,) * 8])
CREW = Team(
    hour_costs_cents=2_000,
    paid_hours=100.0,
    family_hours=0.0,
    places=5,
    shift_hours=5,
    plans_well=1.0,
    owner_there=0.5,
    owner_days_off=1,
    sick=0.05,
    covers=0.5,
    leaves_a_year=0.8,
    hires_after_days=30,
)
CALM = replace(CREW, sick=0.0, owner_days_off=0)
STAY = tuple(Person(f"p{n}", n, date.min, None) for n in range(CREW.places))


def drawn(shop: str = SHOP, wages: float = 200_000, **more: float) -> Team:
    given = {"would_pay_cents": wages, "open_hours": 8, "days_open": 6} | more
    return team(SEED, shop, wages_a_week_cents=wages, **given)


def hours(shifts: tuple[Shift, ...], *, owner: bool = False) -> int:
    return sum(one.ends - one.starts for one in shifts if owner or one.person_id != OWNER)


def today(rule: Team, day: date, crew: tuple[Person, ...] = STAY, **more: object) -> tuple:
    return works_today(rule, SEED, SHOP, day, WEEK, crew, open_hour=OPEN, **more)


def test_the_wages_buy_the_hours_that_somebody_works() -> None:
    for n in range(200):
        rule = drawn(f"store-{n}")
        assert rule.paid_hours * rule.hour_costs_cents == pytest.approx(200_000)
        assert drawn(f"store-{n}", 400_000).paid_hours == pytest.approx(2 * rule.paid_hours)
    worked = mean(hours(tuple(map(shift, planned(CALM, SEED, SHOP, day, WEEK)))) for day in YEAR)
    assert worked * 7 == pytest.approx(CREW.paid_hours, rel=0.02)


def shift(span: tuple[int, int]) -> Shift:
    return Shift(OPEN + span[0], OPEN + span[1], "x")


def test_a_shop_that_pays_no_wages_is_run_by_a_family_who_do_not_leave() -> None:
    rule = drawn(wages=0, would_pay_cents=200_000)
    assert rule.paid_hours == 0 < rule.family_hours
    assert rule.leaves_a_year == 0
    crew = people(rule, SEED, SHOP, MONDAY, YEAR[-1])
    assert len(crew) == rule.places and all(one.leaves is None for one in crew)
    # Nobody saves a wage by sending them home.
    for day in YEAR[:14]:
        whole = planned(rule, SEED, SHOP, day, WEEK)
        assert planned(rule, SEED, SHOP, day, WEEK, hours_bps=0) == whole


def test_an_owner_who_plans_well_has_more_people_when_more_come() -> None:
    def per_day(rule: Team, weekday: int) -> float:
        days = [day for day in YEAR if day.weekday() == weekday]
        return mean(sum(b - a for a, b in planned(rule, SEED, SHOP, day, WEEK)) for day in days)

    assert per_day(CALM, 5) > 4 * per_day(CALM, 1)
    flat = replace(CALM, plans_well=0.0)
    assert per_day(flat, 5) == pytest.approx(per_day(flat, 1), rel=0.1)
    assert per_day(CALM, 6) == per_day(flat, 6) == 0  # closed
    # On the fullest day the first shift is where most people come.
    start, end = planned(CALM, SEED, SHOP, date(2026, 1, 10), WEEK)[0]
    assert start <= 3 and end >= 6


def test_the_second_shift_does_not_stand_where_the_first_is_already() -> None:
    level = replace(CALM, plans_well=0.0, shift_hours=4, paid_hours=96.0)
    first, second = planned(level, SEED, SHOP, MONDAY, WEEK)[:2]
    assert {first, second} == {(0, 4), (4, 8)}


def test_fewer_hours_only_ever_take_shifts_away() -> None:
    for day in YEAR[:60]:
        before = Counter(planned(CALM, SEED, SHOP, day, WEEK))
        worked = sum(b - a for a, b in before.elements())
        for bps in (9_000, 6_000, 3_000, 0):
            now = planned(CALM, SEED, SHOP, day, WEEK, hours_bps=bps)
            assert sum(b - a for a, b in now) <= worked + CREW.shift_hours - 3
            whole = [span for span in now if span[1] - span[0] == CREW.shift_hours]
            assert not Counter(whole[:-1]) - before
        assert now == ()


def test_at_every_open_hour_somebody_is_there() -> None:
    for day in YEAR:
        for bps in (10_000, 0):
            shifts = today(CREW, day, hours_bps=bps)
            assert all(on_the_floor(shifts, hour) for hour in range(OPEN, OPEN + 8)), day
            assert all(OPEN <= one.starts < one.ends <= OPEN + 8 for one in shifts)


def test_nobody_is_in_two_places_and_only_those_who_are_there_work() -> None:
    crew = tuple(people(CREW, SEED, SHOP, MONDAY, YEAR[-1]))
    by_id = {one.person_id: one for one in crew}
    for day in YEAR:
        for hour in range(OPEN, OPEN + 8):
            here = [
                one.person_id for one in today(CREW, day, crew) if one.starts <= hour < one.ends
            ]
            assert len(here) == len(set(here))
            assert all(by_id[name].works_on(day) for name in here if name in by_id)


def test_the_owner_fills_the_gaps_and_somebody_stands_in_when_they_are_away() -> None:
    away = [day for day in YEAR if owner_away(SEED, SHOP, day)]
    assert 0 < len(away) < 100
    for day in YEAR:
        who = {one.person_id for one in today(CREW, day, hours_bps=0)}
        assert who == ({STANDS_IN} if day in away else {OWNER})
    # One holiday is one spell and not days here and there.
    begins = sum(day - timedelta(days=1) not in away for day in away)
    assert begins <= 10


def test_a_place_is_empty_for_a_while_when_somebody_leaves() -> None:
    gaps, left = [], 0
    for n in range(300):
        crew = people(CREW, SEED, f"store-{n}", MONDAY, YEAR[-1])
        for place in range(CREW.places):
            run = [one for one in crew if one.place == place]
            assert run[0].begins <= MONDAY and (run[0].leaves is None or run[0].leaves > MONDAY)
            gaps += [(b.begins - a.leaves).days for a, b in zip(run, run[1:], strict=False)]
        left += sum(one.leaves is not None and one.leaves <= YEAR[-1] for one in crew)
    assert mean(gaps) == pytest.approx(CREW.hires_after_days, rel=0.05)
    assert min(gaps) >= CREW.hires_after_days * 0.5 - 1
    # A little below 0.8 a year for each place, because nobody leaves an empty one.
    assert left / 300 / CREW.places == pytest.approx(0.8 / (1 + 0.8 * 30 / 365), rel=0.05)


def test_a_longer_run_has_the_same_people_and_the_same_shifts() -> None:
    short = people(CREW, SEED, SHOP, MONDAY, YEAR[50])
    long = people(CREW, SEED, SHOP, MONDAY, YEAR[-1])
    assert set(short) <= set(long)
    for day in YEAR[:51]:
        assert today(CREW, day, tuple(short)) == today(CREW, day, tuple(long))


def test_one_more_person_changes_no_other_shift() -> None:
    for day in YEAR[:60]:
        more = today(CREW, day, extra=((2, 6),))
        assert set(more) - set(today(CREW, day)) == {Shift(OPEN + 2, OPEN + 6, "extra-1")}


def test_the_sick_are_only_missed_when_nobody_takes_the_shift() -> None:
    def worked(sick: float, covers: float) -> int:
        # Enough people that somebody is at home every day.
        rule = replace(CREW, places=15, sick=sick, covers=covers)
        crew = tuple(Person(f"p{n}", n, date.min, None) for n in range(rule.places))
        days = [day for day in YEAR if not owner_away(SEED, SHOP, day)]
        return sum(hours(today(rule, day, crew)) for day in days)

    whole = worked(0.0, 0.0)
    assert worked(0.2, 0.0) == pytest.approx(0.8 * whole, rel=0.06)
    assert worked(0.2, 1.0) > 0.95 * whole


def test_shops_are_not_alike() -> None:
    crews = [drawn(f"store-{n}") for n in range(300)]
    for name in ("plans_well", "owner_there", "sick", "covers", "leaves_a_year", "shift_hours"):
        assert len({getattr(rule, name) for rule in crews}) > 4, name


@pytest.mark.parametrize(
    "wrong",
    [
        {"paid_hours": -1.0},
        {"paid_hours": 5.0, "family_hours": 5.0},
        {"places": -1},
        {"shift_hours": 0},
        {"sick": 1.5},
        {"owner_days_off": 7},
        {"hires_after_days": 0},
        {"hour_costs_cents": 0},
    ],
)
def test_an_impossible_team_is_refused(wrong: dict[str, float]) -> None:
    with pytest.raises(ValueError, match="impossible team"):
        replace(CREW, **wrong)


def test_what_makes_no_sense_is_refused() -> None:
    with pytest.raises(ValueError, match="identity"):
        drawn(" ")
    with pytest.raises(ValueError, match="impossible shop"):
        drawn(days_open=0)
    with pytest.raises(ValueError, match="impossible hours"):
        planned(CREW, SEED, SHOP, MONDAY, WEEK, hours_bps=10_001)
    with pytest.raises(ValueError, match="nobody ever comes"):
        planned(CREW, SEED, SHOP, MONDAY, ((0.0,) * 8,) * 7)
    with pytest.raises(ValueError, match="impossible shift"):
        Shift(5, 5, "x")
