"""What a till files a style under, the weeks before school, and how hard the winters are."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.climate import (
    FOR_THE_COLD,
    MINDS_IT,
    WINTERS,
    Climate,
    climate,
    labor_day,
    school_begins,
)
from jambo_ml.simulate.world.departments import (
    ALL_YEAR,
    HEIGHT_BEFORE,
    MISFILED,
    NO_DEPARTMENT,
    OF_A_SEASON,
    UNFILED,
    Departments,
    department_of,
    departments,
    filed_under,
    school_draw,
)

SHOPS = [business(42, n) for n in range(600)]
YEAR = [date(2026, 1, 1) + timedelta(days=n) for n in range(365)]
STYLES = [f"style-{n}" for n in range(3000)]


def shop_in(timezone: str, segment: str = "footwear") -> list:
    return [shop for shop in SHOPS if shop.timezone == timezone and shop.segment == segment]


def test_toronto_has_harder_winters_than_los_angeles() -> None:
    of = {zone: [climate(42, shop) for shop in SHOPS if shop.timezone == zone] for zone in WINTERS}
    for zone, (low, high) in WINTERS.items():
        assert all(low <= one.winter <= high for one in of[zone])
    toronto, angeles = of["America/Toronto"], of["America/Los_Angeles"]
    assert min(one.for_the_cold for one in toronto) > max(one.for_the_cold for one in angeles)
    assert min(one.minds_it for one in toronto) > max(one.minds_it for one in angeles)
    east = [one.winter for one in of["America/New_York"]]
    assert max(east) - min(east) > 0.7


def test_a_middling_shop_minds_the_weather_as_much_as_before() -> None:
    assert Climate(0.5).minds_it == pytest.approx(1)
    assert (Climate(0).for_the_cold, Climate(1).for_the_cold) == pytest.approx(FOR_THE_COLD)
    assert (Climate(0).minds_it, Climate(1).minds_it) == pytest.approx(MINDS_IT)
    for wrong in (-0.1, 1.1, float("nan")):
        with pytest.raises(ValueError, match="impossible winter"):
            Climate(wrong)


def test_an_unknown_region_is_refused() -> None:
    shop = replace(SHOPS[0], timezone="Europe/Paris")
    with pytest.raises(ValueError, match="winters"):
        climate(42, shop)
    with pytest.raises(ValueError, match="school"):
        school_begins(42, shop, 2026)


def test_labor_day_is_the_first_monday_of_september() -> None:
    assert [labor_day(year) for year in (2025, 2026, 2027, 2031)] == [
        date(2025, 9, 1),
        date(2026, 9, 7),
        date(2027, 9, 6),
        date(2031, 9, 1),
    ]


def test_school_begins_on_one_day_in_canada_and_on_many_in_the_united_states() -> None:
    canada = {school_begins(42, shop, 2026) for shop in SHOPS if shop.currency == "CAD"}
    assert canada == {date(2026, 9, 8)}
    states = {school_begins(42, shop, 2026) for shop in SHOPS if shop.currency == "USD"}
    assert min(states) < date(2026, 8, 10) and max(states) >= date(2026, 9, 7)
    assert len(states) > 15
    for year in range(2025, 2032):
        for shop in SHOPS[:100]:
            day = school_begins(42, shop, year)
            assert day.weekday() < 5 and day != labor_day(year)


def test_goods_of_a_season_are_in_the_department_of_that_season() -> None:
    for shop in SHOPS[:50]:
        rule = departments(42, shop)
        for kind in ("cold", "warm"):
            found = {department_of(42, shop, rule, style, kind) for style in STYLES[:20]}
            assert found == {OF_A_SEASON[shop.segment, kind]}


def test_the_others_follow_the_mix_of_the_shop() -> None:
    shop = shop_in("America/New_York")[0]
    rule = departments(42, shop)
    assert set(rule.mix) == set(ALL_YEAR["footwear"])
    found = Counter(department_of(42, shop, rule, style, "all_year") for style in STYLES)
    for name, share in rule.mix.items():
        assert found[name] / len(STYLES) == pytest.approx(share, abs=0.03)
    athletic = [departments(42, shop).mix["athletic"] for shop in shop_in("America/New_York")]
    assert min(athletic) < 0.2 and max(athletic) > 0.5


def test_the_clerk_leaves_some_out_and_gets_some_wrong() -> None:
    for shop in SHOPS[:12]:
        rule = departments(42, shop)
        assert UNFILED[0] <= rule.unfiled <= UNFILED[1]
        assert MISFILED[0] <= rule.misfiled <= MISFILED[1]
        truly = [department_of(42, shop, rule, style, "all_year") for style in STYLES]
        typed = [
            filed_under(42, shop, rule, style, true)
            for style, true in zip(STYLES, truly, strict=True)
        ]
        none = mean(name == NO_DEPARTMENT for name in typed)
        wrong = mean(a not in (b, NO_DEPARTMENT) for a, b in zip(typed, truly, strict=True))
        assert none == pytest.approx(rule.unfiled, abs=0.02)
        assert wrong == pytest.approx(rule.misfiled, abs=0.02)
        own = {*ALL_YEAR[shop.segment], *(OF_A_SEASON[shop.segment, k] for k in ("cold", "warm"))}
        assert set(typed) <= own | {NO_DEPARTMENT}


def test_school_moves_the_wish_and_brings_nobody() -> None:
    for shop in SHOPS[:40]:
        rule = departments(42, shop)
        for name in rule.mix:
            draws = [school_draw(42, shop, rule, name, day) for day in YEAR]
            assert mean(draws) == pytest.approx(1, abs=0.005)
        children = [school_draw(42, shop, rule, "dress", day, for_children=True) for day in YEAR]
        assert mean(children) == pytest.approx(1, abs=0.01)


def test_the_height_lies_before_the_first_day_of_school() -> None:
    for shop in SHOPS[:60]:
        rule = departments(42, shop)
        name = "athletic" if shop.segment == "footwear" else "bottoms"
        draws = {day: school_draw(42, shop, rule, name, day) for day in YEAR}
        best = max(draws, key=draws.__getitem__)
        if rule.for_school[name] > 1.01:
            assert (school_begins(42, shop, 2026) - best).days == HEIGHT_BEFORE
        # It comes slowly and goes fast.
        if rule.for_school[name] > 1.01:
            assert draws[best - timedelta(days=21)] > draws[best + timedelta(days=21)]
        assert draws[best] / draws[date(2026, 2, 1)] == pytest.approx(rule.for_school[name])


def test_a_wrong_department_is_never_the_right_one() -> None:
    for shop in SHOPS[:10]:
        rule = replace(departments(42, shop), unfiled=0.0, misfiled=1.0)
        for truly in rule.mix:
            assert truly not in {filed_under(42, shop, rule, style, truly) for style in STYLES[:99]}


def test_children_s_goods_feel_school_most_whatever_the_department() -> None:
    for shop in SHOPS[:40]:
        rule = departments(42, shop)
        height = school_begins(42, shop, 2026) - timedelta(days=HEIGHT_BEFORE)
        quiet = date(2026, 2, 1)
        for name in ("dress", "basics"):
            high, low = (
                school_draw(42, shop, rule, name, day, for_children=True) for day in (height, quiet)
            )
            assert high / low == pytest.approx(rule.for_children)
        assert rule.for_children > 1.7


def test_boots_and_dress_shoes_know_no_school() -> None:
    shop = shop_in("America/Toronto")[0]
    rule = departments(42, shop)
    for name in ("boots", "sandals", "dress"):
        assert {school_draw(42, shop, rule, name, day) for day in YEAR} == {1.0}


def test_impossible_departments_are_refused() -> None:
    rule = departments(42, SHOPS[0])
    wrong = (
        {"mix": {"tops": 0.5}},
        {"unfiled": -0.1},
        {"unfiled": 0.6, "misfiled": 0.6},
        {"for_school": {"tops": 0.9}},
        {"for_children": 0.5},
        {"for_children": float("inf")},
    )
    for change in wrong:
        with pytest.raises(ValueError, match="impossible departments"):
            replace(rule, **change)
    assert isinstance(rule, Departments)
