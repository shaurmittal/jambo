"""What is left of the wish for last year's model: the draws, and when they count."""

from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.carry_over import (
    CLASSIC_KEEPS,
    CLASSICS,
    FASHION_KEEPS,
    LIVES_DAYS,
    OLD_KEEPS,
    OWNER_RECKONS,
    AgeingSeasons,
    CarryRule,
    Replaced,
    ageing_seasons,
    carry_rule,
    first_season,
    keeps,
    next_versions,
    times_back,
)
from jambo_ml.simulate.world.core_styles import FADES_DAYS, StyleSeasons, core_rule

SEED = 42
SHOPS = [f"store-{n}" for n in range(300)]
FIRST = date(2026, 1, 5)
SPRING = date(2026, 3, 1)
RULE = replace(core_rule(SEED, "store-0"), season_days=120, wanted_after=0.1)
CORE, SEASONAL, FAD = ("core", "black"), ("sandal", "red"), ("clog", "pink")
SEASONS = StyleSeasons(
    RULE,
    core=frozenset({"core"}),
    called_core=frozenset({"core"}),
    begins=dict.fromkeys((CORE, SEASONAL, FAD), SPRING),
)
SHAPES = {CORE: "basic", SEASONAL: "seasonal", FAD: "fad"}


def aged(**changes: object) -> AgeingSeasons:
    settings = {"rule": carry_rule(SEED, "store-0"), "replaced": {}} | changes
    launches = dict.fromkeys(SEASONS.begins, SPRING)
    return ageing_seasons(SEED, "store-0", SEASONS, SHAPES, launches, FIRST, **settings)


def test_every_draw_is_inside_its_range_and_the_same_every_time() -> None:
    for name in SHOPS:
        rule = carry_rule(SEED, name)
        assert rule == carry_rule(SEED, name)
        assert CLASSICS[0] <= rule.classics <= CLASSICS[1]
        assert OWNER_RECKONS[0] <= rule.owner_reckons <= OWNER_RECKONS[1]
        part = keeps(SEED, name, rule, SEASONAL, "seasonal")
        assert part == keeps(SEED, name, rule, SEASONAL, "seasonal")
        assert (
            CLASSIC_KEEPS[0] <= part <= CLASSIC_KEEPS[1]
            or FASHION_KEEPS[0] <= part <= FASHION_KEEPS[1]
        )
    with pytest.raises(ValueError, match="store"):
        carry_rule(SEED, " ")
    with pytest.raises(ValueError, match="carry over"):
        CarryRule(0.5, 1.5)
    with pytest.raises(ValueError, match="next version"):
        Replaced(SPRING, "next", 0.0)


def test_as_many_items_are_classics_as_the_shop_drew() -> None:
    for share in (0.1, 0.7):
        rule = CarryRule(share, 1.0)
        parts = [keeps(SEED, "s", rule, (str(n), "red"), "basic") for n in range(3000)]
        assert sum(part >= CLASSIC_KEEPS[0] for part in parts) / 3000 == pytest.approx(
            share, abs=0.03
        )


def test_a_season_counts_as_back_from_three_weeks_before_it() -> None:
    back = date(2027, 3, 1)
    assert times_back(SPRING, SPRING - timedelta(days=300)) == 0
    assert times_back(SPRING, SPRING) == times_back(SPRING, date(2026, 12, 31)) == 0
    assert times_back(SPRING, back - timedelta(days=FADES_DAYS + 1)) == 0
    assert times_back(SPRING, back - timedelta(days=FADES_DAYS)) == 1
    assert times_back(SPRING, back + timedelta(days=200)) == 1
    assert times_back(SPRING, date(2028, 3, 1)) == 2
    # A season that begins on February 29 begins on the 28th of other years.
    leap = date(2028, 2, 29)
    assert times_back(leap, date(2029, 2, 28) - timedelta(days=FADES_DAYS)) == 1


def test_what_was_always_there_is_new_in_the_season_that_is_on_or_was_last() -> None:
    # Its season is on: this is the one in which it is new.
    assert first_season(date(2025, 12, 1), 120, FIRST, FIRST) == date(2025, 12, 1)
    # It is over. What lies there is left over from it.
    assert first_season(date(2025, 6, 1), 120, FIRST, FIRST) == date(2025, 6, 1)
    assert first_season(date(2025, 1, 20), 120, FIRST, FIRST) == date(2025, 1, 20)
    # Whatever came in the run is new on the day it came.
    assert first_season(SPRING, 120, SPRING, FIRST) == SPRING


def test_a_seasonal_shoe_is_wanted_less_each_time_its_season_is_back() -> None:
    seasons = aged()
    part = seasons.keeps[SEASONAL]
    assert part < 1
    for day in (SPRING, SPRING + timedelta(days=100), date(2026, 10, 1)):
        assert seasons.aged(day) == {}
        assert seasons.wishes(day) == SEASONS.wishes(day)
    in_1, in_2 = date(2027, 4, 1), date(2028, 4, 1)
    assert SEASONS.wishes(in_1)[SEASONAL] == 1.0
    assert seasons.wishes(in_1)[SEASONAL] == pytest.approx(part)
    assert seasons.wishes(in_2)[SEASONAL] == pytest.approx(part**2)
    # Out of its season it is both.
    late = date(2027, 10, 1)
    assert seasons.wishes(late)[SEASONAL] == pytest.approx(part * RULE.wanted_after)


def test_a_core_shoe_loses_nothing_and_a_fad_nothing_on_top_of_its_own_decline() -> None:
    seasons = aged()
    for year in range(2026, 2032):
        day = date(year, 4, 1)
        assert CORE not in seasons.wishes(day) and CORE not in seasons.aged(day)
        assert seasons.wishes(day)[FAD] == SEASONS.wishes(day)[FAD]


def test_a_core_shoe_is_wanted_less_from_the_day_of_its_next_version_on() -> None:
    day = date(2026, 9, 1)
    seasons = aged(rule=None, replaced={"core": Replaced(day, "next", 0.4)})
    assert CORE not in seasons.wishes(day - timedelta(days=1))
    assert seasons.wishes(day)[CORE] == seasons.wishes(date(2029, 1, 1))[CORE] == 0.4
    # Without carry_over nothing happens to the others.
    assert seasons.wishes(date(2027, 4, 1))[SEASONAL] == 1.0


def shop(styles: int, *, brands: int = 3) -> tuple[frozenset[str], dict[str, str], dict[str, date]]:
    """20 styles that were always there, and one new one every 20 days."""
    names = [f"style-{n:03}" for n in range(styles)]
    launches = {
        name: FIRST if n < 20 else FIRST + timedelta(days=20 * (n - 17))
        for n, name in enumerate(names)
    }
    core = frozenset(name for n, name in enumerate(names) if n % 2)
    return core, {name: f"brand-{n % brands}" for n, name in enumerate(names)}, launches


def test_a_next_version_is_a_new_core_shoe_of_the_same_brand() -> None:
    core, brands, launches = shop(80)
    shares = []
    for name in SHOPS[:100]:
        found = next_versions(SEED, name, core, brands, launches, FIRST, FIRST)
        assert found == next_versions(SEED, name, core, brands, launches, FIRST, FIRST)
        for old, new in found.items():
            assert {old, new.by} <= core and brands[old] == brands[new.by]
            assert new.day == launches[new.by] > FIRST
            assert OLD_KEEPS[0] <= new.keeps <= OLD_KEEPS[1]
            assert launches[old] == FIRST or (new.day - launches[old]).days >= LIVES_DAYS
        assert len({new.by for new in found.values()}) == len(found)
        shares.append(len(found) / 30)
    assert min(shares) < 0.1 < 0.4 < max(shares)


def test_what_comes_later_changes_no_next_version_before_it() -> None:
    for name in SHOPS[:50]:
        short = next_versions(SEED, name, *shop(40), FIRST, FIRST)
        long = next_versions(SEED, name, *shop(80), FIRST, FIRST)
        assert short == {old: new for old, new in long.items() if new.by in shop(40)[1]}
