"""How much new a shop takes in, by how much of its range wears out."""

from dataclasses import replace
from datetime import date
from statistics import mean

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.carry_over import CarryRule, carry_rule
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.collections import A_YEAR, collection_rule
from jambo_ml.simulate.world.core_styles import CoreRule, core_rule
from jambo_ml.simulate.world.keeps_up import (
    KEEPS_UP,
    NOTHING,
    RUNS_DOWN,
    TOO_LITTLE,
    KeepsUp,
    keeps_up,
    wears_out,
)

SHOPS = [f"store-{n}" for n in range(3000)]
MONDAY = date(2026, 1, 5)


def way_of(shop: str, seed: int = 42) -> KeepsUp:
    return keeps_up(seed, shop, core_rule(seed, shop), carry_rule(seed, shop))


@pytest.fixture(scope="module")
def ways() -> dict[str, KeepsUp]:
    return {shop: way_of(shop) for shop in SHOPS}


def with_core(share: float) -> CoreRule:
    return replace(core_rule(42, "store-1"), core_share=share)


def test_more_wears_out_where_less_sells_all_year_and_less_comes_back() -> None:
    some, many = CarryRule(0.1, 0.7), CarryRule(0.7, 0.7)
    shares = [0.1, 0.4, 0.8]
    for carry in (some, many):
        gone = [wears_out(with_core(share), carry) for share in shares]
        assert gone == sorted(gone, reverse=True)
        assert 0 < gone[-1] < gone[0] < 0.65
    assert all(wears_out(with_core(s), some) > wears_out(with_core(s), many) for s in shares)
    # Nothing goes with a season: only what brands stop. Or everything does, and no classic.
    assert wears_out(with_core(1.0), some) == pytest.approx(0.08)
    assert wears_out(with_core(0.0), CarryRule(1e-9, 0.7)) == pytest.approx(0.65)


def test_most_replace_about_what_wears_out_and_a_few_do_not(ways: dict) -> None:
    low = [way for way in ways.values() if way.replaces < KEEPS_UP[0]]
    assert len(low) / len(ways) == pytest.approx(RUNS_DOWN, abs=0.02)
    nothing = [way for way in low if way.replaces == 0]
    assert len(nothing) / len(low) == pytest.approx(NOTHING, abs=0.08)
    assert all(TOO_LITTLE[0] <= w.replaces <= TOO_LITTLE[1] for w in low if w.replaces)
    others = [way.replaces for way in ways.values() if way.replaces >= KEEPS_UP[0]]
    assert max(others) <= KEEPS_UP[1]
    assert mean(others) == pytest.approx(mean(KEEPS_UP), abs=0.02)


def test_what_comes_is_that_part_of_what_wears_out(ways: dict) -> None:
    for shop, way in ways.items():
        assert way.wears_out == wears_out(core_rule(42, shop), carry_rule(42, shop))
        assert way.rule.renewed_share == min(1.0, way.replaces * way.wears_out)
        assert (way.rule.a_year == 0) == (way.replaces == 0)


def test_the_dates_are_those_of_before_and_nobody_else_s_number_moves(ways: dict) -> None:
    now_has_some = 0
    for shop, way in ways.items():
        was = collection_rule(42, shop)
        assert (way.rule.first_day_of_year, way.rule.notice_days) == (
            was.first_day_of_year,
            was.notice_days,
        )
        if was.a_year and way.replaces:
            assert way.rule.a_year == was.a_year
        now_has_some += bool(way.rule.a_year and not was.a_year)
    assert now_has_some > 400
    got = {way.rule.a_year for shop, way in ways.items() if not collection_rule(42, shop).a_year}
    assert got == set(A_YEAR)


def test_it_is_one_draw_for_a_shop() -> None:
    assert way_of("store-3") == way_of("store-3")
    assert way_of("store-3", seed=7).replaces != way_of("store-3").replaces
    with pytest.raises(ValueError, match="store"):
        way_of(" ")
    with pytest.raises(ValueError, match="keep up"):
        KeepsUp(1.2, 1.0, collection_rule(42, "store-1"))


def test_a_range_gets_what_it_is_told_and_keeps_its_opening() -> None:
    shop = business(42, 3)
    opening = catalog(42, shop, MONDAY, 40)
    for share, a_year in ((0.25, 2), (0.5, 4)):
        rule = replace(collection_rule(42, shop.store_id), renewed_share=share, a_year=a_year)
        rows = catalog(42, shop, MONDAY, 40, days=60 + 365, collections=True, renews=rule)
        assert rows[: len(opening)] == opening
        new = {row.style_id for row in rows[len(opening) :] if row.launch.year == 2026}
        assert len(new) >= 0.6 * share * 40
        assert len(new) <= share * 40
    none = replace(collection_rule(42, shop.store_id), a_year=0)
    assert catalog(42, shop, MONDAY, 40, days=400, collections=True, renews=none) == opening


def test_without_it_the_shop_s_own_draw_holds() -> None:
    shop = business(42, 3)
    asked = {"days": 400, "collections": True}
    assert catalog(42, shop, MONDAY, 40, **asked) == catalog(
        42, shop, MONDAY, 40, renews=collection_rule(42, shop.store_id), **asked
    )
    with pytest.raises(ValueError, match="collections"):
        catalog(42, shop, MONDAY, 40, renews=collection_rule(42, shop.store_id))
