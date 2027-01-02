"""How much new a shop takes in, by how much of its range wears out."""

from dataclasses import replace
from datetime import date, timedelta
from functools import partial
from statistics import mean

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.carry_over import CarryRule, carry_rule
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.collections import A_YEAR, LessNew, collection_rule, collections_in_run
from jambo_ml.simulate.world.core_styles import CoreRule, core_rule
from jambo_ml.simulate.world.keeps_up import (
    KEEPS_UP,
    LETS_GO_DAYS,
    NOTHING,
    RUNS_DOWN,
    TOO_LITTLE,
    KeepsUp,
    buys_again,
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


def buying_again(shop: str) -> KeepsUp:
    return keeps_up(42, shop, core_rule(42, shop), carry_rule(42, shop), ends=True)


def test_nobody_lets_the_range_run_down_for_ever(ways: dict) -> None:
    left, parts, days = 0, [], []
    for shop, way in ways.items():
        later, less = buying_again(shop), buys_again(42, shop, buying_again(shop), MONDAY)
        assert KEEPS_UP[0] <= later.replaces <= KEEPS_UP[1]
        if way.replaces >= KEEPS_UP[0]:
            assert later == way and less is None
            continue
        left += 1
        # Until then it takes in what it did, and after that what it would have all along.
        assert less.part * later.replaces == pytest.approx(way.replaces)
        parts.append(less.part)
        days.append((less.until - MONDAY).days)
    assert left / len(ways) == pytest.approx(RUNS_DOWN, abs=0.02)
    assert mean(part == 0 for part in parts) == pytest.approx(NOTHING, abs=0.08)
    assert min(days) >= 0 and LETS_GO_DAYS[0] < max(days) <= LETS_GO_DAYS[1]
    # The run begins on any day of the time that it lasts.
    assert mean(days) == pytest.approx(sum(LETS_GO_DAYS) / 4, rel=0.1)
    # Later is another day, and nothing else.
    one = next(shop for shop, way in ways.items() if way.replaces < KEEPS_UP[0])
    moved = buys_again(42, one, buying_again(one), MONDAY + timedelta(days=50))
    assert moved.until == buys_again(42, one, buying_again(one), MONDAY).until + timedelta(days=50)


def test_less_comes_until_that_day_and_then_all_of_it() -> None:
    until = MONDAY + timedelta(days=400)
    for trade in (False, True):
        for shop in SHOPS[:40]:
            rule = buying_again(shop).rule
            brings = partial(
                collections_in_run,
                *(42, shop, rule, 120, MONDAY, 1456),
                when_the_trade_delivers=trade,
            )
            usual = {one.day: one.styles for one in brings()}
            for part in (0.0, 0.3):
                found = {one.day: one.styles for one in brings(less=LessNew(until, part))}
                wanted = {d: round(n * part) if d < until else n for d, n in usual.items()}
                assert found == {d: n for d, n in wanted.items() if n}
    with pytest.raises(ValueError, match="impossible part"):
        LessNew(until, 1.1)


def test_a_range_gets_its_new_styles_back() -> None:
    store = business(42, 5)
    less = LessNew(MONDAY + timedelta(days=500), 0.0)
    find = partial(catalog, 42, store, MONDAY, 60, days=1456, collections=True)
    usual, found = (
        {(row.style_id, row.color): row.launch for row in find(less_new=one)}
        for one in (None, less)
    )
    first, later = {d for d in usual.values()}, {d for d in found.values()}
    assert {d for d in later if d >= less.until} == {d for d in first if d >= less.until} != set()
    assert any(MONDAY + timedelta(days=60) < d < less.until for d in first)
    assert not any(MONDAY + timedelta(days=60) < d < less.until for d in later)
    with pytest.raises(ValueError, match="less_new is about"):
        catalog(42, store, MONDAY, 60, days=100, less_new=less)
