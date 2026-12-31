"""Collections that come when the trade delivers, and goods whose season is the trade's."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.collections import (
    DELIVERIES,
    DELIVERY_SPREAD,
    FOR_THE_COLD_FROM,
    CollectionRule,
    _whole_styles,
    collection_rule,
    collections_in_run,
)
from jambo_ml.simulate.world.core_styles import CoreRule, StyleSeasons
from jambo_ml.simulate.world.goods import (
    STARTS,
    in_the_trades_seasons,
    kind_of,
    kinds_of,
    usual_start,
)

FIRST = date(2026, 1, 5)
SHOPS = [f"store-{n}" for n in range(300)]
RULE = CoreRule(0.4, 0.0, 0.2, 120, 0.5, 0.3, 0.8)


def rule(a_year: int) -> CollectionRule:
    return CollectionRule(a_year, 0.5, 100, 60)


def of_a_year(shop: str, a_year: int, for_the_cold: float = 0.5, styles: int = 80) -> dict:
    """The collections from March to February, whole."""
    found = collections_in_run(
        42,
        shop,
        rule(a_year),
        styles,
        date(2026, 1, 5),
        900,
        steady_start=True,
        when_the_trade_delivers=True,
        for_the_cold=for_the_cold,
    )
    return {one.day: one.styles for one in found if one.day.year == 2027}


def is_cold(day: date) -> bool:
    return day.timetuple().tm_yday >= FOR_THE_COLD_FROM


@pytest.mark.parametrize("a_year", [2, 4, 6])
def test_collections_come_when_the_trade_delivers(a_year: int) -> None:
    for shop in SHOPS[:60]:
        days = [day.timetuple().tm_yday for day in of_a_year(shop, a_year)]
        apart = [day - usual for day, (usual, _) in zip(days, DELIVERIES[a_year], strict=True)]
        assert len(set(apart)) == 1 and abs(apart[0]) <= DELIVERY_SPREAD
    first = {next(iter(of_a_year(shop, a_year))) for shop in SHOPS[:60]}
    assert len(first) > 10


def test_who_has_one_a_year_has_it_in_spring_or_in_autumn() -> None:
    mild = [next(iter(of_a_year(shop, 1, 0.2))) for shop in SHOPS]
    hard = [next(iter(of_a_year(shop, 1, 0.65))) for shop in SHOPS]
    assert mean(map(is_cold, mild)) == pytest.approx(0.2, abs=0.08)
    assert mean(map(is_cold, hard)) == pytest.approx(0.65, abs=0.08)


@pytest.mark.parametrize("a_year", [1, 2, 4, 6])
@pytest.mark.parametrize("for_the_cold", [0.0, 0.2, 0.5, 0.65, 1.0])
def test_a_year_brings_as_many_styles_as_before(a_year: int, for_the_cold: float) -> None:
    for styles in (3, 17, 80, 81):
        found = of_a_year("store-1", a_year, for_the_cold, styles)
        assert sum(found.values()) == round(styles * 0.5)
        if a_year > 1:
            cold = sum(number for day, number in found.items() if is_cold(day))
            assert cold == pytest.approx(for_the_cold * round(styles * 0.5), abs=2)


def test_the_large_ones_are_for_spring_and_autumn() -> None:
    found = list(of_a_year("store-1", 4, 0.5, 120).values())
    assert found == [20, 10, 20, 10]


def test_every_year_is_alike_and_a_run_begins_like_a_longer_one() -> None:
    def run(days: int) -> tuple:
        return collections_in_run(
            42, "store-1", rule(4), 80, FIRST, days, when_the_trade_delivers=True
        )

    assert run(900)[: len(run(300))] == run(300)
    by_year = Counter((one.day.month, one.day.day, one.styles) for one in run(1095))
    assert max(by_year.values()) >= 2 and len(by_year) == 4


def test_a_wrong_part_for_the_cold_is_refused() -> None:
    for part in (-0.1, 1.1, float("nan")):
        with pytest.raises(ValueError, match="for the cold"):
            of_a_year("store-1", 2, part)


def test_the_catalog_takes_its_collections_from_it() -> None:
    changed = 0
    for number in range(40):
        shop = business(42, number)
        if collection_rule(42, shop.store_id).a_year < 2:
            continue
        usual = catalog(42, shop, FIRST, days=480, collections=True)
        trade = catalog(42, shop, FIRST, days=480, collections=True, when_the_trade_delivers=True)
        later = {row.launch for row in trade if row.announced}
        near = [
            min(abs(day.timetuple().tm_yday - drop) for drop, _ in DELIVERIES[6] + DELIVERIES[4])
            for day in later
        ]
        assert max(near) <= DELIVERY_SPREAD
        assert [row for row in usual if not row.announced and row.launch == FIRST] == [
            row for row in trade if not row.announced and row.launch == FIRST
        ]
        changed += usual != trade
    assert changed > 10
    with pytest.raises(ValueError, match="about collections"):
        catalog(42, business(42, 0), FIRST, when_the_trade_delivers=True)


def seasons_of(launches: dict[tuple[str, str], date], **more: bool) -> StyleSeasons:
    core = frozenset({"core"})
    return in_the_trades_seasons(
        42, "s", StyleSeasons(RULE, core, core, dict(launches)), launches, FIRST, **more
    )


def off(day: date, kind: str) -> int:
    return abs((day.timetuple().tm_yday - STARTS[kind][0] + 182) % 365 - 182)


def test_all_colours_of_a_style_are_for_the_same() -> None:
    launches = {(f"style-{n}", "red"): date(2025, 11, 6) for n in range(400)}
    launches |= {(f"style-{n}", "blue"): FIRST for n in range(400)}
    kinds = kinds_of(42, "s", frozenset(), launches, FIRST)
    for (style, _), begins in seasons_of(launches).begins.items():
        assert off(begins, kinds[style]) <= STARTS[kinds[style]][1] + 1


def test_what_a_shop_had_before_the_run_is_for_either_season_whenever_it_came() -> None:
    launches = {(f"style-{n}", "red"): date(2025, 11, 6) for n in range(1000)}
    kinds = list(kinds_of(42, "s", frozenset(), launches, FIRST).values())
    assert kinds.count("cold") / 1000 == pytest.approx(0.5, abs=0.05)
    later = {item: date(2026, 11, 6) for item in launches}
    assert set(kinds_of(42, "s", frozenset(), later, FIRST).values()) == {"cold"}


def test_a_colour_that_comes_in_the_other_half_of_the_year_keeps_the_season_of_its_style() -> None:
    launches = {("boot", "red"): date(2026, 9, 6), ("boot", "blue"): date(2027, 3, 20)}
    begins = seasons_of(launches).begins
    assert begins["boot", "red"] == date(2026, 9, 6)
    assert off(begins["boot", "blue"], "cold") <= STARTS["cold"][1] + 1


def test_what_comes_later_has_the_season_of_the_trade() -> None:
    days = [FIRST - timedelta(days=90), FIRST, *(FIRST + timedelta(days=30 * n) for n in range(24))]
    launches = {(f"style-{n}", "red"): day for n, day in enumerate(days)}
    launches["core", "red"] = date(2026, 12, 20)
    begins = seasons_of(launches, all_of_them=True).begins
    assert begins["core", "red"] == date(2026, 12, 20)
    for item, launch in launches.items():
        if item[0] == "core":
            continue
        kind = kind_of(42, "s", item[0], False, launch, FIRST)
        assert off(begins[item], kind) <= STARTS[kind][1] + 1
        if launch != FIRST:
            around = [usual_start(42, "s", item, kind, launch.year + n) for n in (-1, 0, 1)]
            assert abs(begins[item] - launch) == min(abs(day - launch) for day in around)
    # Without it each of them has its own day still.
    alone = seasons_of(launches).begins
    assert alone["style-5", "red"] == launches["style-5", "red"]


def test_a_shop_without_seasons_has_goods_for_all_year() -> None:
    assert set(kinds_of(42, "s", None, {("a", "red"): FIRST}, FIRST).values()) == {"all_year"}
    assert replace(rule(2), a_year=0).a_year == 0
    nothing = collections_in_run(42, "s", rule(0), 80, FIRST, 480, when_the_trade_delivers=True)
    assert nothing == ()


def test_a_colour_that_comes_late_joins_the_season_that_is_nearest() -> None:
    boot = ("boot", "red"), ("boot", "blue")
    launches = dict(zip(boot, (date(2026, 11, 6), date(2027, 2, 1)), strict=True))
    assert seasons_of(launches).begins[boot[1]].year == 2026
    launches[boot[1]] = date(2027, 5, 1)
    assert seasons_of(launches).begins[boot[1]].year == 2027


def test_styles_left_over_go_where_most_was_cut_off() -> None:
    assert _whole_styles(10, [0.45, 0.05, 0.5]) == [5, 0, 5]
    assert _whole_styles(7, [0.1, 0.2, 0.7]) == [1, 1, 5]
    assert _whole_styles(0, [0.5, 0.5]) == [0, 0]


def test_a_collection_of_nothing_is_none() -> None:
    assert len(of_a_year("store-1", 2, 0.0)) == 1
    assert 0 not in of_a_year("store-1", 6, 0.5, 6).values()


def test_the_catalog_follows_the_part_for_the_cold() -> None:
    def cold(part: float) -> float:
        found = []
        for number in range(25):
            rows = catalog(
                42,
                business(42, number),
                FIRST,
                days=365,
                collections=True,
                when_the_trade_delivers=True,
                for_the_cold=part,
            )
            found += [is_cold(row.launch) for row in rows if row.launch > date(2026, 3, 15)]
        return mean(found)

    assert cold(0.9) > cold(0.2) + 0.2
