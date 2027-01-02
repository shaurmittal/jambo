"""The months of a shop by its place, and winters that differ (PLACE-YEAR.md, WINTERS.md)."""

from dataclasses import replace
from datetime import date, timedelta
from statistics import mean, median

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.calendar import holidays, months_of, season_factor, store_calendar
from jambo_ml.simulate.world.place import season_lean
from jambo_ml.simulate.world.place_year import (
    HARD,
    MILD,
    month_factor,
    place_year,
    usual_months,
)
from jambo_ml.simulate.world.season_view import season_view
from jambo_ml.simulate.world.winters import (
    SEASON,
    how_a_style_feels,
    snow_factor,
    winter_of,
)

STORES = [(seed, business(seed, index)) for seed in range(12) for index in range(20)]
TORONTO = "America/Toronto"


def test_the_founders_months_are_those_of_a_middling_shop() -> None:
    assert usual_months(0, "USD") == pytest.approx(MILD, rel=0.001)
    assert usual_months(1, "CAD") == pytest.approx(HARD, rel=0.001)
    years = [place_year(seed, store, 1.0) for seed, store in STORES]
    for month in (0, 1, 3, 6, 11):
        middle = median(year.months[month] for year in years)
        assert middle == pytest.approx(years[0].usual[month], rel=0.08)


def test_february_goes_by_the_country() -> None:
    usa, canada = usual_months(0.5, "USD"), usual_months(0.5, "CAD")
    assert usa[1] / usa[0] > 1.1
    assert canada[1] / canada[0] < 1


def test_shops_differ_and_a_few_stand_at_a_campus() -> None:
    years = [place_year(seed, store, 0.5) for seed, store in STORES]
    ratio = sorted(year.months[11] / year.months[0] for year in years)
    assert ratio[len(ratio) // 10] < 1.6 < 2.4 < ratio[-len(ratio) // 10]
    campus = [year for year in years if year.campus]
    assert 0.03 < len(campus) / len(years) < 0.15
    assert all(year.months[6] < year.months[8] for year in campus)
    for (_, store), year in zip(STORES, years, strict=True):
        assert year.campus != "three terms" or store.currency == "CAD"
        assert year.sells_for != "running" or store.segment == "footwear"
        assert year.sells_for != "occasions" or store.segment != "footwear"


def test_the_holidays_and_the_months_together_are_the_months() -> None:
    for seed, store in STORES[:80]:
        year = place_year(seed, store, 0.7)
        plain, calendar = store_calendar(seed, store), store_calendar(seed, store, year)
        found = months_of(calendar, store.currency)
        level = mean(found)
        for month in range(12):
            assert found[month] / level == pytest.approx(year.months[month], rel=0.02)
        # Its holidays, its week and its visits of a year are as they were.
        assert calendar.year_factor == plain.year_factor
        same = replace(calendar, months=None, usual_months=None, level=plain.level)
        assert same == plain


def test_it_goes_evenly_from_month_to_month() -> None:
    months = tuple(float(n) for n in range(1, 13))
    assert month_factor(months, date(2026, 3, 15)) == pytest.approx(3)
    assert 3 < month_factor(months, date(2026, 3, 31)) < 4
    assert month_factor(months, date(2026, 12, 31)) < 12  # on its way to January
    day = date(2026, 1, 1)
    steps = [month_factor((1.0, 1.2) * 6, day + timedelta(days=n)) for n in range(365)]
    assert max(abs(a - b) for a, b in zip(steps, steps[1:], strict=False)) < 0.01


def test_an_owner_knows_the_town_and_their_shop_as_well_as_they_see() -> None:
    far, near = [], []
    for seed, store in STORES:
        calendar = store_calendar(seed, store, place_year(seed, store, 0.7))
        view = season_view(seed, store, calendar)
        if view is None:
            continue
        truth = months_of(calendar, store.currency)
        seen = months_of(view.believed, store.currency)
        level = mean(seen) / mean(truth)
        off = mean(abs(s / level / t - 1) for s, t in zip(seen, truth, strict=True))
        (near if view.sight > 0.6 else far if view.sight < 0.3 else []).append(off)
    assert mean(near) < 0.8 * mean(far)
    assert mean(far) < 0.35


def test_a_late_winter_is_a_warm_one_and_comes_one_year_in_five() -> None:
    late = []
    for seed in range(600):
        winter = winter_of(seed, TORONTO, 2026)
        late.append(winter.first.year == 2027)
        assert date(2026, 10, 19) <= winter.first <= date(2027, 2, 5)
        assert late[-1] == (season_lean(seed, TORONTO, 2026, "cold-half") > 0.84)
    assert 0.15 < mean(late) < 0.25


def winters_by_kind(feels: float) -> dict[bool, list[float]]:
    found: dict[bool, list[float]] = {True: [], False: []}
    for seed in range(300):
        late = winter_of(seed, TORONTO, 2026).first.year == 2027
        days = [date(2026, 9, 7) + timedelta(days=n) for n in range(SEASON)]
        found[late].append(mean(snow_factor(seed, TORONTO, day, feels) for day in days))
    return found


def test_a_normal_winter_adds_no_trade_and_a_late_one_loses_some() -> None:
    found = winters_by_kind(1.0)
    assert mean(found[False]) == pytest.approx(1, abs=0.04)
    assert mean(found[True]) < 0.95


def test_the_first_snow_brings_what_the_founder_said() -> None:
    for seed in range(200):
        winter = winter_of(seed, TORONTO, 2026)
        before = snow_factor(seed, TORONTO, date(2026, 10, 1), 1.0)
        assert 2 <= snow_factor(seed, TORONTO, winter.first, 1.0) / before <= 4.001
        after = winter.first + timedelta(days=40)
        assert snow_factor(seed, TORONTO, after, 1.0) == pytest.approx(before)
        if winter.first.year == 2027:
            less = snow_factor(seed, TORONTO, date(2026, 12, 20), 1.0) / before
            assert 0.4 <= less <= 0.6


def test_a_style_feels_it_by_itself_and_less_where_it_rains() -> None:
    hard = [how_a_style_feels(1, "store-1", f"style-{n}", 1.0) for n in range(200)]
    mild = [how_a_style_feels(1, "store-1", f"style-{n}", 0.0) for n in range(200)]
    assert min(hard) < 0.3 < 0.9 < max(hard) <= 1
    assert all(m == pytest.approx(0.7 * h) for m, h in zip(mild, hard, strict=True))
    assert snow_factor(1, TORONTO, date(2026, 12, 1), 0.0) == 1


def test_a_shop_has_as_many_visits_a_year_as_without() -> None:
    days = [date(2026, 1, 1) + timedelta(days=n) for n in range(365)]
    for seed, store in STORES[:40]:
        calendar = store_calendar(seed, store, place_year(seed, store, 0.7))
        shut = holidays(store.currency, 2026)
        open_days = [day for day in days if shut.get(day) not in calendar.closed_on]
        seasons = sum(season_factor(calendar, store.currency, day) for day in open_days) / 365
        assert calendar.level * seasons == pytest.approx(calendar.year_factor)
