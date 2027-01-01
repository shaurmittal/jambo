"""A shoe that is not new any more is less range, and keeps nobody from the others."""

from dataclasses import replace
from datetime import date, timedelta
from functools import partial

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.carry_over import AgeingSeasons, Replaced
from jambo_ml.simulate.world.catalog import Variant
from jambo_ml.simulate.world.choice import Offers, prepare
from jambo_ml.simulate.world.core_styles import StyleSeasons, core_rule
from jambo_ml.simulate.world.demand_habits import demand_habits
from jambo_ml.simulate.world.goods import Goods, goods_rule
from jambo_ml.simulate.world.lifecycle import range_appeal
from jambo_ml.simulate.world.shopper import Preferences
from jambo_ml.simulate.world.supplier_stock import still_wanted, supplier_stock
from jambo_ml.simulate.world.worn_range import left_of_range

FIRST = date(2026, 1, 5)
TODAY = date(2027, 10, 20)
STORE = replace(business(42, 0), size_weights=(1.0,))
HABITS = replace(demand_habits(42, STORE.store_id), range_pull=0.4, size_lean=0.0)
POLICY = Preferences(0.1, 0, 0.75, 0.5)


def _row(style: str, launch: date, units: int = 3) -> Variant:
    return Variant(STORE.store_id, style, "c", 0, "9", "b", launch, 5_000, 11_000, units)


NEW = tuple(_row(f"new-{n}", TODAY - timedelta(days=5)) for n in range(4))
OLD = tuple(_row(f"old-{n}", FIRST) for n in range(12))


def _goods(rows: tuple[Variant, ...], worn: bool, keeps: float = 0.05) -> Goods:
    """Shoes for the cold. After a year an old one is wanted as much as keeps says."""
    launches = {(row.style_id, row.color): row.launch for row in rows}
    return Goods(
        seed=42,
        region=STORE.timezone,
        rule=replace(goods_rule(42, STORE.store_id), a_year_later=keeps, weather=0.0),
        kinds={style: "cold" for style, _ in launches},
        launches=launches,
        begins={
            item: date(2024, 9, 1) if day == FIRST else date(2027, 9, 1)
            for item, day in launches.items()
        },
        costs={row.style_id: row.cost_cents for row in rows},
        tags={row.style_id: row.price_cents for row in rows},
        worn_range=worn,
    )


def _asks(rows: tuple[Variant, ...], worn: bool, opening: tuple[float, ...]) -> Offers:
    """The menu of today, with the age where this setting puts it."""
    goods = _goods(rows, worn)
    left = left_of_range(42, rows, goods.left(TODAY), None, TODAY) if worn else None
    return prepare(
        42,
        STORE,
        TODAY,
        rows,
        POLICY,
        trends=False,
        habits=HABITS,
        opening=opening,
        wishes=left,
        draws=goods.draws(TODAY),
        left=left,
    )


def _chance(rows: tuple[Variant, ...], worn: bool, opening: tuple[float, ...]) -> float:
    return _asks(rows, worn, opening).menus[0].conversion


NEW_ALONE = range_appeal(42, STORE, NEW, TODAY, HABITS)


def test_an_old_pair_keeps_nobody_from_the_new_ones() -> None:
    # As it was: twelve dead shoes beside the four new ones, and most of the shoppers are gone.
    assert _chance((*NEW, *OLD), False, NEW_ALONE) < 0.7 * _chance(NEW, False, NEW_ALONE)
    # Now they add what little is left of them, and take nothing.
    alone, beside = (_chance(rows, True, NEW_ALONE) for rows in (NEW, (*NEW, *OLD)))
    assert alone <= beside < 1.05 * alone


def test_a_worn_range_brings_fewer_and_a_renewed_one_more() -> None:
    fresh = range_appeal(42, STORE, OLD, FIRST, HABITS)
    worn = _chance(OLD, True, fresh)
    assert worn < 0.9 * _chance(NEW, True, NEW_ALONE)
    assert _chance((*OLD, *NEW), True, fresh) > 1.2 * worn


def test_a_shopper_still_finds_the_old_shoe_as_much_less_wanted() -> None:
    # Next to each other the shoes stand as they did, so who asks asks for the same ones.
    shares = []
    for worn in (False, True):
        scores = dict(_asks((*NEW, *OLD), worn, NEW_ALONE).menus[0].wanted())
        shares.append({name: score / sum(scores.values()) for name, score in scores.items()})
    assert shares[0] == pytest.approx(shares[1])
    of_the_old = sum(part for name, part in shares[1].items() if "old" in name)
    assert 0 < of_the_old < 0.3


def test_each_loss_is_counted_once() -> None:
    rows = (*NEW, *OLD)
    with_it, without = _goods(rows, True), _goods(rows, False)
    left = with_it.left(TODAY)
    assert set(left) == {(row.style_id, row.color) for row in OLD}
    assert left == without.left(TODAY) == with_it.aged(TODAY)
    draws = with_it.draws(TODAY)
    for item, all_of_it in without.draws(TODAY).items():
        assert draws[item] * left.get(item, 1.0) == pytest.approx(all_of_it)
    begins = with_it.begins
    seasons = StyleSeasons(core_rule(42, STORE.store_id), frozenset(), frozenset(), begins)
    wishes = without.wishes(seasons, TODAY)
    for item, wanted in with_it.wishes(seasons, TODAY).items():
        assert wanted == pytest.approx(wishes[item] * left.get(item, 1.0))


def test_an_item_has_the_larger_of_its_age_and_of_being_last_years_model() -> None:
    items = [(row.style_id, row.color) for row in OLD]
    begins = dict.fromkeys(items, FIRST)
    core = StyleSeasons(core_rule(42, STORE.store_id), frozenset({"old-2"}), frozenset(), begins)
    last_years = AgeingSeasons(
        core.rule,
        core.core,
        core.called_core,
        core.begins,
        keeps=dict(zip(items, (0.1, 0.9), strict=False)),
        new_in=begins,
        replaced={"old-2": Replaced(date(2027, 1, 1), "new-0", 0.6)},
    )
    goods = _goods(OLD, True, keeps=0.5)
    goods = replace(goods, last_years=last_years, kinds=goods.kinds | {"old-2": "all_year"})
    left, by_age = goods.left(TODAY), goods._age(items[0], TODAY)
    assert 0.1 < by_age < 0.6
    assert [left[item] for item in items[:4]] == [0.1, by_age, 0.6, by_age]
    # An all-year shoe that nothing took the place of is as good as new.
    alone = replace(goods, last_years=replace(last_years, replaced={}))
    assert items[2] not in alone.left(TODAY)


def test_a_stopped_shoe_has_the_larger_of_its_two_losses() -> None:
    stock_of = {"b": supplier_stock(42, "b")}
    day = date(2028, 1, 1)
    stopped = {(r.style_id, r.color): still_wanted(42, stock_of["b"], r, day) for r in OLD}
    gone = [item for item, part in stopped.items() if 0.05 < part < 0.95]
    assert gone
    for aged in (0.96, 0.04):
        found = left_of_range(42, OLD, dict.fromkeys(gone, aged), stock_of, day)
        assert all(found[item] == min(aged, stopped[item]) for item in gone)
    # Without suppliers that stop a shoe there is its age alone, and what is new is left out.
    assert left_of_range(42, OLD, {("a", "c"): 1.0, ("b", "c"): 0.4}, None, day) == {
        ("b", "c"): 0.4
    }


def test_what_is_left_makes_a_range_smaller_and_nothing_else_does() -> None:
    whole = partial(range_appeal, 42, STORE, OLD, TODAY, HABITS)
    assert whole(left={}) == whole()
    half = {(row.style_id, row.color): 0.5 for row in OLD}
    assert whole(left=half) == pytest.approx(tuple(size / 2 for size in whole()))
