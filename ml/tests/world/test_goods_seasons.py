"""The seasons of the trade, the weather in spells, and goods that go out of season.

What goods.py does with prices has tests of its own.
"""

from collections.abc import Callable
from dataclasses import replace
from datetime import date, timedelta
from itertools import pairwise
from math import log
from statistics import correlation, mean, pstdev

import pytest

from jambo_ml.simulate.world.core_styles import CoreRule, StyleSeasons, wanted_now
from jambo_ml.simulate.world.goods import (
    MOVES_DAYS,
    SEASON_SWING,
    STARTS,
    Goods,
    GoodsRule,
    goods_rule,
    in_the_trades_seasons,
    kind_of,
    moved_by,
    usual_start,
)
from jambo_ml.simulate.world.place import (
    SEASON_LEAN,
    PlaceRule,
    fair_weather,
    place_rule,
    season_lean,
    trade,
    warmth,
)

FIRST = date(2026, 1, 5)
REGION = "America/Toronto"
DAYS = [date(2015, 1, 1) + timedelta(days=n) for n in range(4000)]
YEARS = range(2000, 2040)


def beside(values: list[float], apart: int) -> float:
    """How alike two days so far apart are, from -1 to 1."""
    middle, spread = mean(values), pstdev(values)
    pairs = zip(values, values[apart:], strict=False)
    return mean((a - middle) * (b - middle) for a, b in pairs) / spread**2


@pytest.mark.parametrize("what", [warmth, fair_weather])
def test_weather_comes_in_spells(what: Callable[[int, str, date], float]) -> None:
    values = [what(42, REGION, day) for day in DAYS]
    assert 0.65 < beside(values, 1) < 0.9
    assert beside(values, 1) > beside(values, 3) > beside(values, 7)
    assert beside(values, 60) < 0.2


def test_warmth_is_the_day_s_own_and_the_half_year_s() -> None:
    halves: dict[tuple[int, str], list[float]] = {}
    for day in DAYS:
        half = "warm-half" if 4 <= day.month <= 9 else "cold-half"
        year = day.year - (day.month < 4)
        halves.setdefault((year, half), []).append(warmth(42, REGION, day))
    whole = {key: values for key, values in halves.items() if len(values) > 180}
    leans = {key: SEASON_LEAN * season_lean(42, REGION, *key) for key in whole}
    # What is left of a day once its half-year is taken off is as wide as the module says: 1.
    rest = [value - leans[key] for key, values in whole.items() for value in values]
    assert pstdev(rest) == pytest.approx(1, abs=0.1)
    means = [mean(values) for values in whole.values()]
    assert correlation(means, list(leans.values())) > 0.6


def test_fair_weather_is_even_over_the_years() -> None:
    values = [fair_weather(42, REGION, day) for day in DAYS]
    assert -1 <= min(values) < -0.9 and 0.9 < max(values) <= 1
    assert mean(values) == pytest.approx(0, abs=0.08)


def test_a_region_shares_its_weather_and_another_has_its_own() -> None:
    here = [warmth(42, REGION, day) for day in DAYS]
    there = [warmth(42, "America/Los_Angeles", day) for day in DAYS]
    both = mean(a * b for a, b in zip(here, there, strict=True))
    assert abs(both) < 0.25
    assert here[:50] == [warmth(42, REGION, day) for day in DAYS[:50]]


def test_trade_moves_by_the_month_and_never_jumps() -> None:
    values = [trade(42, REGION, day) for day in DAYS]
    assert max(abs(b / a - 1) for a, b in pairwise(values)) < 0.02
    assert mean(values) == pytest.approx(1, abs=0.05)
    assert max(values) > 1.05 and min(values) < 0.95


def test_the_reach_of_a_place() -> None:
    assert all(0.4 <= place_rule(42, f"store-{n}").trade_reach <= 1.6 for n in range(100))
    with pytest.raises(ValueError, match="reach"):
        PlaceRule(-1)
    with pytest.raises(ValueError, match="identity"):
        place_rule(42, " ")


def test_what_comes_in_autumn_is_for_the_cold_and_core_for_all_year() -> None:
    def kind(launch: date, core: bool = False) -> str:
        return kind_of(42, "s", "style-1", core, launch, FIRST)

    assert kind(date(2026, 9, 1)) == "cold"
    assert kind(date(2026, 3, 1)) == "warm"
    assert kind(date(2026, 9, 1), core=True) == "all_year"
    opening = [kind_of(42, "s", f"style-{n}", False, FIRST, FIRST) for n in range(2000)]
    assert opening.count("cold") / 2000 == pytest.approx(0.5, abs=0.04)


@pytest.mark.parametrize("kind", ["cold", "warm"])
def test_the_whole_trade_has_one_calendar(kind: str) -> None:
    middle, apart = STARTS[kind]
    starts = [
        usual_start(42, f"store-{shop}", (f"style-{n}", "red"), kind, 2026).timetuple().tm_yday
        for shop in range(30)
        for n in range(30)
    ]
    assert min(starts) >= middle - apart and max(starts) <= middle + apart + 1
    assert mean(starts) == pytest.approx(middle, abs=2)


def test_warm_weeks_before_it_bring_the_boots_later_and_the_sandals_sooner() -> None:
    boots, sandals, autumns, springs = [], [], [], []
    for year in range(1900, 2100):
        cold, warm = date(year, 9, 7), date(year, 3, 15)
        boots.append(moved_by(42, REGION, "cold", cold))
        sandals.append(moved_by(42, REGION, "warm", warm))
        autumns.append(mean(warmth(42, REGION, cold - timedelta(days=n)) for n in range(18, 48)))
        springs.append(mean(warmth(42, REGION, warm - timedelta(days=n)) for n in range(18, 48)))
    assert correlation(boots, autumns) > 0.99
    assert correlation(sandals, springs) < -0.99
    assert pstdev(boots) == pytest.approx(MOVES_DAYS, rel=0.15)
    assert pstdev(sandals) == pytest.approx(MOVES_DAYS, rel=0.15)


@pytest.mark.parametrize(
    ("name", "half", "month"), [("boot", "cold-half", 9), ("sandal", "warm-half", 3)]
)
def test_nobody_knows_the_coming_season(name: str, half: str, month: int) -> None:
    goods = some_goods(rule=GoodsRule(2.2, 1.2, weather=0.3, a_year_later=1.0))
    rule = CoreRule(0.4, 0.0, 0.2, 120, 0.5, 0.3, 0.8)
    item = name, "red"
    seasons = StyleSeasons(rule, frozenset(), frozenset(), {item: goods.begins[item]})
    before, coming = [], []
    for year in range(1900, 2100):
        days = [date(year, month, 1) - timedelta(days=30 - n) for n in range(60)]
        before.append(
            mean(log(goods.draws(day)[item] * goods.wishes(seasons, day)[item]) for day in days)
        )
        coming.append(season_lean(42, REGION, year, half))
    assert abs(correlation(before, coming)) < 0.2  # chance alone gives 0.07


def test_a_season_shows_little_by_little_and_wears_off() -> None:
    goods = some_goods(rule=GoodsRule(2.2, 1.2, weather=0.0, a_year_later=1.0))
    days = [date(2027, 1, 1) + timedelta(days=n) for n in range(1500)]
    for name in ("boot", "sandal"):
        values = [log(goods.draws(day)[name, "red"]) for day in days]
        assert max(abs(b - a) for a, b in pairwise(values)) < 0.02
        assert pstdev(values) > 0.02


def some_goods(**changes: object) -> Goods:
    items = {("boot", "red"): FIRST, ("sandal", "red"): FIRST, ("shoe", "red"): FIRST}
    begins = {("boot", "red"): date(2025, 9, 7), ("sandal", "red"): date(2026, 3, 15)}
    goods = Goods(
        seed=42,
        region=REGION,
        rule=GoodsRule(elasticity=2.2, bargain=1.2, weather=0.3, a_year_later=0.5),
        kinds={"boot": "cold", "sandal": "warm", "shoe": "all_year"},
        launches=items,
        begins=begins | {("shoe", "red"): FIRST},
        costs=dict.fromkeys(("boot", "sandal", "shoe"), 5000),
        tags=dict.fromkeys(("boot", "sandal", "shoe"), 10000),
        prices_matter=False,
    )
    return replace(goods, **changes)


def test_warm_days_sell_sandals_and_not_boots_and_leave_the_others_alone() -> None:
    goods = some_goods(rule=GoodsRule(2.2, 1.2, weather=0.3, a_year_later=1.0))
    days = [date(2026, 1, 5) + timedelta(days=n) for n in range(80)]
    for one, two in pairwise(days):
        warmer = warmth(42, REGION, two) - warmth(42, REGION, one)
        if two == date(2026, 7, 1):
            continue
        before, after = goods.draws(one), goods.draws(two)
        for name, way in (("boot", -1), ("sandal", 1)):
            item = name, "red"
            assert log(after[item] / before[item]) == pytest.approx(way * 0.3 * warmer, abs=0.02)
        assert before["shoe", "red"] == after["shoe", "red"] == 1


def test_a_warm_half_year_is_bad_for_boots_and_good_for_sandals() -> None:
    goods = some_goods(rule=GoodsRule(2.2, 1.2, weather=0.0, a_year_later=1.0))
    for year in range(2026, 2040):
        winter = log(goods.draws(date(year, 1, 10))["boot", "red"])
        summer = log(goods.draws(date(year, 7, 10))["sandal", "red"])
        cold, warm = (
            season_lean(42, REGION, *half)
            for half in ((year - 1, "cold-half"), (year, "warm-half"))
        )
        assert winter == pytest.approx(-SEASON_SWING * cold)
        assert summer == pytest.approx(SEASON_SWING * warm)


def test_a_season_that_comes_late_is_wanted_late() -> None:
    goods = some_goods()
    rule = CoreRule(0.4, 0.0, 0.2, 120, 0.5, 0.3, 0.8)
    item = "boot", "red"
    seasons = StyleSeasons(rule, frozenset(), frozenset(), {item: goods.begins[item]})
    moved = set()
    for year in range(2026, 2036):
        late = moved_by(42, REGION, "cold", date(year, 9, 7))
        day = date(year, 9, 1)  # on the way into the season, where a day counts
        moved.add(late)
        usual = wanted_now(rule, goods.begins[item], day - timedelta(days=late))
        assert goods.wishes(seasons, day)[item] == usual
    assert len(moved) > 3


def test_last_year_s_boot_is_wanted_less() -> None:
    fresh = some_goods(rule=GoodsRule(2.2, 1.2, weather=0.0, a_year_later=1.0))
    ages = some_goods(rule=GoodsRule(2.2, 1.2, weather=0.0, a_year_later=0.5))

    def left(day: date, name: str) -> float:
        return ages.draws(day)[name, "red"] / fresh.draws(day)[name, "red"]

    assert left(date(2025, 12, 1), "boot") == 1  # in its first season
    assert left(date(2027, 3, 6), "boot") == pytest.approx(0.5, abs=0.02)
    assert left(date(2027, 3, 6), "shoe") == 1


def test_only_goods_of_a_season_are_wanted_by_the_season() -> None:
    goods = some_goods()
    rule = CoreRule(0.4, 0.0, 0.2, 120, 0.5, 0.3, 0.8)
    begins = {item: day for item, day in goods.begins.items() if item[0] != "shoe"}
    core = frozenset({"shoe"})
    seasons = StyleSeasons(rule=rule, core=core, called_core=core, begins=begins)
    october = goods.wishes(seasons, date(2026, 10, 20))
    may = goods.wishes(seasons, date(2026, 5, 1))
    assert october["boot", "red"] > may["boot", "red"]
    assert may["sandal", "red"] > october["sandal", "red"]
    assert ("shoe", "red") not in october
    launches = dict.fromkeys(goods.launches, FIRST)
    moved = in_the_trades_seasons(42, "s", seasons, launches, FIRST)
    assert "shoe" not in {style for style, _ in moved.begins}
    for item, day in moved.begins.items():
        kind = kind_of(42, "s", item[0], False, FIRST, FIRST)
        assert day == usual_start(42, "s", item, kind, 2025)
    # What comes later keeps the day it comes.
    later = {item: date(2026, 9, 1) for item in goods.launches}
    assert in_the_trades_seasons(42, "s", seasons, later, FIRST).begins == seasons.begins


def test_impossible_ways_with_goods_are_refused() -> None:
    with pytest.raises(ValueError, match="impossible way"):
        GoodsRule(2.2, 1.2, weather=-1, a_year_later=0.5)
    with pytest.raises(ValueError, match="identity"):
        goods_rule(42, " ")
