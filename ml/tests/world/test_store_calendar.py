"""A store's own year and week: seasons, holidays that close it, weekdays, good and bad months."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from math import isfinite, log, prod
from statistics import mean

import pytest

from jambo_ml.simulate.world.business import Store, business
from jambo_ml.simulate.world.calendar import (
    RANGES,
    USUAL_CALENDAR,
    StoreCalendar,
    calendar_factor,
    easter,
    holidays,
    momentum,
    season_factor,
    season_ranges,
    store_calendar,
)
from jambo_ml.simulate.world.demand_habits import USUAL, demand_habits
from jambo_ml.simulate.world.environment import environment
from jambo_ml.simulate.world.scenarios import conditions
from jambo_ml.simulate.world.spells import forget
from jambo_ml.simulate.world.traffic import traffic_day, traffic_rules

DAY = date(2026, 1, 5)
A_DAY = timedelta(days=1)
YEAR = [date(2026, 1, 1) + n * A_DAY for n in range(365)]
# No luck at all, so that only the calendar moves the visits.
CALM = replace(USUAL, closed_chance=0.0, shock_chance=0.0, holiday_factor=1.0, weather_reach=0.0)
STORES = [business(seed, n) for seed in (7, 42) for n in range(300)]
CALENDARS = [
    store_calendar(seed, store)
    for seed, stores in ((7, STORES[:300]), (42, STORES[300:]))
    for store in stores
]
SEASONS = ("christmas", "black_friday", "boxing_week", "back_to_school", "quiet_winter")


def shop(currency: str, segment: str = "footwear", weekend: float = 2.0) -> Store:
    return replace(business(42, 0), currency=currency, segment=segment, weekend_weight=weekend)


US, CANADA = shop("USD"), shop("CAD")


# --- The public dates ---


def test_movable_holidays_fall_on_their_known_dates() -> None:
    assert [easter(y) for y in (2000, 2019, 2024, 2025, 2026, 2027, 2038)] == [
        date(2000, 4, 23),
        date(2019, 4, 21),
        date(2024, 3, 31),
        date(2025, 4, 20),
        date(2026, 4, 5),
        date(2027, 3, 28),
        date(2038, 4, 25),
    ]
    known = {
        ("USD", "thanksgiving"): ((2023, 11, 23), (2024, 11, 28), (2026, 11, 26), (2027, 11, 25)),
        ("CAD", "thanksgiving"): ((2023, 10, 9), (2024, 10, 14), (2026, 10, 12), (2027, 10, 11)),
        ("USD", "spring_monday"): ((2023, 5, 29), (2024, 5, 27), (2026, 5, 25), (2027, 5, 31)),
        ("CAD", "spring_monday"): ((2023, 5, 22), (2024, 5, 20), (2026, 5, 18), (2027, 5, 24)),
        ("USD", "labour_day"): ((2023, 9, 4), (2024, 9, 2), (2026, 9, 7), (2027, 9, 6)),
        ("CAD", "labour_day"): ((2023, 9, 4), (2024, 9, 2), (2026, 9, 7), (2027, 9, 6)),
        ("USD", "national_day"): ((2026, 7, 4),),
        ("CAD", "national_day"): ((2026, 7, 1),),
    }
    for (currency, name), days in known.items():
        for day in days:
            assert holidays(currency, day[0])[date(*day)] == name
    assert len(holidays("USD", 2026)) == len(holidays("CAD", 2026)) == 7


# --- What is drawn ---


def test_every_season_is_drawn_from_its_range_and_can_be_absent() -> None:
    for name in SEASONS:
        values, low_seen, high_seen = [], 0, 0
        for store, calendar in zip(STORES, CALENDARS, strict=True):
            low, high = season_ranges(store)[name]
            value = getattr(calendar, name)
            assert low <= value <= high and low <= 1 <= high
            assert high == 1 or low == 1
            values.append(value)
            far = low if low < 1 else high
            low_seen += value == 1
            high_seen += abs(log(value)) > 0.85 * abs(log(far))
        assert 0.12 < low_seen / len(values) < 0.28, name
        assert high_seen > 30, name
        assert len(set(values)) > 0.7 * len(values), name


def test_countries_and_trades_differ_where_the_calendar_says_so() -> None:
    us, canada = season_ranges(US), season_ranges(CANADA)
    assert us["black_friday"][1] > canada["black_friday"][1] > 1
    assert canada["boxing_week"][1] > us["boxing_week"][1] > 1
    shoes, clothes = (season_ranges(shop("USD", kind)) for kind in ("footwear", "apparel"))
    assert shoes["back_to_school"][1] > clothes["back_to_school"][1] > 1


def test_the_other_habits_are_in_range_and_hold_today() -> None:
    for name, (low, high) in RANGES.items():
        values = [getattr(calendar, name) for calendar in CALENDARS]
        assert low <= min(values) and max(values) <= high, name
        assert low <= getattr(USUAL_CALENDAR, name) <= high, name
        assert min(values) < low + 0.1 * (high - low), name
        assert max(values) > high - 0.1 * (high - low), name
    for name in ("drift", "swing"):
        values = [getattr(calendar, name) for calendar in CALENDARS]
        assert 0.08 < mean(value == 0 for value in values) < 0.25
    drifts = [calendar.drift for calendar in CALENDARS]
    assert mean(drift < 0.2 for drift in drifts) > 0.5  # most a little
    assert mean(drift > 0.5 for drift in drifts) > 0.03  # some a lot


def test_a_calendar_follows_from_the_seed_and_the_store_alone() -> None:
    again = [store_calendar(42, store) for store in reversed(STORES[300:])]
    assert again[::-1] == CALENDARS[300:]
    assert store_calendar(7, US) != store_calendar(42, US)
    assert len(set(CALENDARS)) == len(CALENDARS)


@pytest.mark.parametrize(
    "bad",
    [
        {"christmas": 0},
        {"christmas": float("nan")},
        {"christmas_days": 5},
        {"black_friday": True},
        {"closed_on": ("pancake_day",)},
        {"closed_on": ("christmas", "christmas")},
        {"closed_weekday": 7},
        {"week": (1.0,) * 6},
        {"week": (1.0, 1.0, 1.0, 1.0, 1.0, 1.0, -1.0)},
        {"drift": -0.1},
        {"swing": 3},
        {"level": 0},
    ],
)
def test_impossible_calendars_are_refused(bad: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        replace(USUAL_CALENDAR, **bad)


def test_the_usual_calendar_is_the_same_as_none() -> None:
    for store in STORES[:40]:
        for day in YEAR[::3] + [date(2026, 12, 25), date(2026, 12, 26), date(2026, 7, 4)]:
            plain = conditions(7, store, day)
            assert conditions(7, store, day, calendar=USUAL_CALENDAR) == plain
            assert conditions(7, store, day, calendar=StoreCalendar()) == plain


# --- The seasons ---


def test_the_run_up_to_christmas_is_a_ramp() -> None:
    calendar = replace(USUAL_CALENDAR, christmas=3.0, christmas_days=35)
    days = [date(2026, 11, 1) + n * A_DAY for n in range(54)]  # to 24 December
    factors = [season_factor(calendar, "USD", day) for day in days]
    assert factors == sorted(factors)
    assert factors[0] == 1 and factors[-1] == pytest.approx(3)
    assert max(b / a for a, b in zip(factors, factors[1:], strict=False)) < 1.08
    assert season_factor(calendar, "USD", date(2026, 12, 25)) == 1
    december = mean(factors[30:])
    assert 2.2 < december < 3
    strong = replace(calendar, christmas=4.5, christmas_days=47)
    assert mean(season_factor(strong, "USD", day) for day in days[30:]) > 3


def test_black_friday_boxing_week_school_and_the_quiet_months() -> None:
    def factor(day: date, currency: str = "USD", **strength: float) -> float:
        return season_factor(replace(USUAL_CALENDAR, **strength), currency, day)

    friday = date(2026, 11, 27)
    week = [factor(friday + n * A_DAY, "CAD", black_friday=3.0) for n in range(-6, 7)]
    assert max(week) == week[6] == pytest.approx(3)
    assert week[0] == week[-1] == 1 and week[5] > 1.5 and week[7] > 1.5
    assert factor(friday - A_DAY, "USD", black_friday=3.0) == 1  # their Thanksgiving

    boxing = [factor(date(2026, 12, 25) + n * A_DAY, boxing_week=4.0) for n in range(14)]
    assert boxing[0] == 1 and boxing[1] == pytest.approx(4) and boxing[-1] == 1
    assert boxing[1:] == sorted(boxing[1:], reverse=True)
    assert boxing[7] > 1  # New Year's Day belongs to the week, in the next year

    school = {day: factor(day, back_to_school=2.0) for day in YEAR}
    assert max(school, key=lambda day: school[day]).month == 8
    assert {day.month for day, x in school.items() if x > 1.01} == {7, 8, 9}
    quiet = {day: factor(day, quiet_winter=0.6) for day in YEAR}
    assert min(quiet.values()) == pytest.approx(0.6)
    assert all(quiet[day] < 0.75 for day in YEAR if (1, 15) < (day.month, day.day) < (2, 15))
    assert all(x == 1 for day, x in quiet.items() if 3 < day.month)
    for ramp in (school, quiet):
        values = list(ramp.values())
        assert max(abs(log(b / a)) for a, b in zip(values, values[1:], strict=False)) < 0.08


def test_a_year_keeps_its_visits_but_for_the_part_that_is_said() -> None:
    lifts = []
    for store, calendar in zip(STORES[:60], CALENDARS[:60], strict=True):
        steady = replace(calendar, drift=0.0, swing=0.0)
        visits = [0.0, 0.0]
        for n in range(364):  # whole weeks
            day = date(2026, 1, 1) + n * A_DAY
            for i, given in enumerate((USUAL_CALENDAR, steady)):
                today = conditions(7, store, day, habits=CALM, calendar=given)
                visits[i] += sum(environment(7, store, day, today, seasonal=False).expected_visits)
        assert visits[1] / visits[0] == pytest.approx(calendar.year_factor, rel=0.03)
        lifts.append(calendar.year_factor)
    assert min(lifts) < 1.0 and 1.05 < max(lifts) < 1.6
    assert len(set(lifts)) > 50


# --- Closed days ---


def test_most_stores_close_at_christmas_and_a_few_never_do() -> None:
    closed: Counter[tuple[str, str]] = Counter()
    count = Counter(store.currency for store in STORES)
    for store, calendar in zip(STORES, CALENDARS, strict=True):
        closed.update((store.currency, name) for name in calendar.closed_on)
        assert not calendar.closed_on or "christmas" in calendar.closed_on

    def share(currency: str, name: str) -> float:
        return closed[currency, name] / count[currency]

    for currency in ("USD", "CAD"):
        assert 0.9 < share(currency, "christmas") < 1
        assert 0.6 < share(currency, "new_year") < 0.9
        assert 0.35 < share(currency, "easter") < 0.65
        for name in ("national_day", "labour_day", "spring_monday"):
            assert 0.1 < share(currency, name) < 0.5
    assert share("USD", "thanksgiving") > 0.7
    assert 0.02 < mean(not calendar.closed_on for calendar in CALENDARS) < 0.08


def test_closed_means_shut_for_the_whole_day_and_an_open_holiday_has_the_store_s_factor() -> None:
    habits = replace(CALM, holiday_factor=2.5)
    rules = traffic_rules(42, US.store_id)
    shut = replace(USUAL_CALENDAR, closed_on=("christmas", "thanksgiving", "easter"))
    for day in (date(2026, 12, 25), date(2026, 11, 26), date(2026, 4, 5)):
        today = conditions(42, US, day, habits=habits, calendar=shut)
        assert today.closed
        assert not any(traffic_day(42, US, day, rules, today).expected_visits)
        opened = conditions(
            42, US, day, habits=habits, calendar=replace(shut, closed_on=(), drift=0.1)
        )
        assert not opened.closed and opened.holiday_factor == 2.5
    for day in (date(2026, 10, 12), date(2026, 12, 26), date(2026, 12, 24)):
        today = conditions(42, US, day, habits=habits, calendar=shut)
        assert not today.closed and today.holiday_factor == 1


def test_a_store_can_shut_on_one_day_of_every_week() -> None:
    days = Counter(calendar.closed_weekday for calendar in CALENDARS)
    assert set(days) == {None, 0, 6}
    assert 0.7 < days[None] / len(CALENDARS) < 0.9
    for store, calendar in zip(STORES[:80], CALENDARS[:80], strict=True):
        for n in range(21):
            day = DAY + n * A_DAY
            if day.weekday() == calendar.closed_weekday:
                assert conditions(7, store, day, habits=CALM, calendar=calendar).closed


# --- The week ---


def test_a_week_keeps_its_visits_and_its_weekend() -> None:
    for store, calendar in zip(STORES, CALENDARS, strict=True):
        base = [1.0] * 5 + [store.weekend_weight] * 2
        per_day = [b * f for b, f in zip(base, calendar.week, strict=True)]
        assert sum(per_day) == pytest.approx(sum(base))
        if calendar.closed_weekday is not None:
            assert calendar.week[calendar.closed_weekday] == 0
            continue
        assert mean(calendar.week[:5]) == pytest.approx(1)
        assert mean(calendar.week[5:]) == pytest.approx(1)
        if store.weekend_weight == 1:  # like any other day, and so is each of the two
            assert calendar.week[5] == calendar.week[6] == 1


def test_weekdays_and_the_two_weekend_days_differ_in_most_stores() -> None:
    whole = [c.week for c in CALENDARS if c.closed_weekday is None]
    spread = [max(week[:5]) / min(week[:5]) for week in whole]
    assert 0.1 < mean(x == 1 for x in spread) < 0.22  # today's week stays possible
    assert mean(x > 1.2 for x in spread) > 0.4
    assert max(spread) < 4
    weekend = [week[5] / week[6] for week in whole if week[5] != week[6]]
    assert mean(x > 1 for x in weekend) > 0.6 and min(weekend) < 0.9


# --- Good and bad months ---


def weekly(seed: int, name: str, calendar: StoreCalendar, weeks: int) -> list[float]:
    return [
        mean(momentum(seed, name, DAY + timedelta(days=7 * w + d), calendar) for d in range(7))
        for w in range(weeks)
    ]


def carries_over(values: list[float]) -> float:
    middle = mean(values)
    gaps = [value - middle for value in values]
    return sum(a * b for a, b in zip(gaps, gaps[1:], strict=False)) / sum(g * g for g in gaps)


def test_a_good_week_is_followed_by_a_good_week() -> None:
    swing = replace(USUAL_CALENDAR, swing=0.4)
    assert mean(carries_over(weekly(s, "store-1", swing, 52)) for s in range(40)) > 0.5
    assert set(weekly(1, "store-1", USUAL_CALENDAR, 52)) == {1.0}


def test_some_stores_grow_and_some_fade_over_a_year() -> None:
    drift = replace(USUAL_CALENDAR, drift=0.7)
    change = [
        momentum(s, "a", date(2026, 12, 20), drift) / momentum(s, "a", date(2026, 1, 10), drift)
        for s in range(300)
    ]
    assert mean(x > 1.2 for x in change) > 0.2 and mean(x < 1 / 1.2 for x in change) > 0.2
    assert all(0.2 < x < 5 for x in change)
    # A year is one steady slope or two, not a jump.
    days = [momentum(3, "a", day, drift) for day in YEAR]
    assert max(abs(log(b / a)) for a, b in zip(days, days[1:], strict=False)) < 0.01


def test_over_many_stores_and_years_momentum_does_not_move_the_level() -> None:
    both = replace(USUAL_CALENDAR, drift=0.7, swing=0.6)
    for start in (DAY, DAY + timedelta(days=9000)):
        values = [
            momentum(seed, "a", start + timedelta(days=n), both)
            for seed in range(400)
            for n in range(0, 3000, 150)
        ]
        assert mean(values) == pytest.approx(1, abs=0.03)


def test_momentum_turns_on_no_grid() -> None:
    swing = replace(USUAL_CALENDAR, swing=0.4)
    turns = []
    for seed in range(60):
        logs = [log(momentum(seed, "a", day, swing)) for day in YEAR]
        steps = [b - a for a, b in zip(logs, logs[1:], strict=False)]
        jumps = [abs(b - a) for a, b in zip(steps, steps[1:], strict=False)]
        turns += [YEAR[n + 1].toordinal() for n, jump in enumerate(jumps) if jump > 0.005]
    assert len(turns) > 300
    for step in (7, 14, 28):
        phases = Counter(turn % step for turn in turns)
        assert max(phases.values()) < len(turns) / step + 5 * (len(turns) / step) ** 0.5


# --- What has to hold whatever is drawn ---


def test_whatever_is_drawn_no_day_is_impossible_and_the_order_does_not_matter() -> None:
    def answer(seed: int, store: Store, calendar: StoreCalendar, day: date) -> tuple[object, ...]:
        habits = demand_habits(seed, store.store_id)
        today = conditions(seed, store, day, habits=habits, calendar=calendar)
        rules = traffic_rules(seed, store.store_id)
        return today, traffic_day(seed, store, day, rules, today).expected_visits

    asked = [
        (7, store, calendar, day)
        for store, calendar in zip(STORES[:25], CALENDARS[:25], strict=True)
        for day in YEAR[::6]
    ]
    first = [answer(*question) for question in asked]
    for (_, store, calendar, day), (today, visits) in zip(asked, first, strict=True):
        assert all(isfinite(x) and x >= 0 for x in visits)  # type: ignore[attr-defined]
        assert len(visits) == store.close_hour - store.open_hour  # type: ignore[arg-type]
        assert today.closed == (not any(visits)) or not today.closed  # type: ignore[attr-defined]
        if calendar.closes(store.currency, day):
            assert today.closed and not any(visits)  # type: ignore[attr-defined, call-overload]
    forget()
    assert [answer(*question) for question in reversed(asked)][::-1] == first


def test_the_factor_is_its_parts() -> None:
    calendar = CALENDARS[3]
    for day in YEAR[::20]:
        parts = (
            calendar.level,
            calendar.week[day.weekday()],
            season_factor(calendar, STORES[3].currency, day),
            momentum(7, STORES[3].store_id, day, calendar),
        )
        assert calendar_factor(7, STORES[3], day, calendar) == pytest.approx(prod(parts))
