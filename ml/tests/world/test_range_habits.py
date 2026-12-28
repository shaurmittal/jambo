"""Two habits about the range: styles that run small or large, and a range that pulls people in."""

from collections import defaultdict
from dataclasses import replace
from datetime import date, timedelta
from math import log
from statistics import mean, pstdev

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.choice import Offers, prepare
from jambo_ml.simulate.world.demand_habits import RANGES, USUAL, DemandHabits
from jambo_ml.simulate.world.lifecycle import range_appeal, size_lean
from jambo_ml.simulate.world.shopper import Preferences

DAY = date(2026, 1, 5)
STORE = business(42, 0)
ROWS = catalog(42, STORE, DAY, None)
P = Preferences(0.3, 2, 0.5, 0.2)
LEANING = replace(USUAL, size_lean=RANGES["size_lean"][1])
PULLING = replace(USUAL, range_pull=0.5)
SIZES = len(STORE.size_weights)


def offers(day: date, habits: DemandHabits = USUAL, **more: object) -> Offers:
    return prepare(42, STORE, day, ROWS, P, trends=True, habits=habits, **more)  # type: ignore[arg-type]


def scores(menu: Offers) -> dict[str, float]:
    """How wanted each variant is among the shoppers of its size."""
    found = {}
    for size in menu.menus:
        steps = zip(size.ids, size.cumulative, (0.0, *size.cumulative), strict=False)
        found |= {vid: high - low for vid, high, low in steps}
    return found


# --- Styles that run small or large ---


def test_a_lean_moves_the_style_a_size_wants_and_not_how_much_the_size_buys() -> None:
    for n in range(0, 300, 30):
        day = DAY + timedelta(days=n)
        plain, leaning = offers(day), offers(day, LEANING)
        assert leaning.sizes == plain.sizes
        for a, b in zip(plain.menus, leaning.menus, strict=True):
            assert a.ids == b.ids
            assert a.conversion == pytest.approx(b.conversion)
        assert scores(plain) != scores(leaning)


def test_sizes_of_one_style_no_longer_sell_in_one_mix() -> None:
    def spread(habits: DemandHabits) -> float:
        """How far the ratio between two sizes goes up and down from style to style."""
        found = scores(offers(DAY, habits))
        ratios = []
        for v in ROWS:
            next_up = replace(v, size_index=v.size_index + 1)
            ids = [w for w in ROWS if (w.style_id, w.color) == (v.style_id, v.color)]
            other = next((w for w in ids if w.size_index == next_up.size_index), None)
            if v.launch <= DAY and other is not None:
                ratios.append(log(found[v.variant_id] / found[other.variant_id]))
        return pstdev(ratios)

    # Today every style and colour has the same score in all its sizes.
    assert spread(USUAL) == pytest.approx(0, abs=1e-9)
    assert spread(replace(USUAL, size_lean=0.2)) < spread(LEANING)
    assert spread(LEANING) > 0.15


def test_a_style_runs_small_in_all_its_colours_and_as_often_as_large() -> None:
    def slope(style: str, color: str) -> float:
        v = replace(ROWS[0], style_id=style, color=color)
        ends = [size_lean(42, replace(v, size_index=i), 7) for i in (0, 6)]
        return ends[1] - ends[0]

    black = [slope(f"style-{n}", "black") for n in range(800)]
    blue = [slope(f"style-{n}", "blue") for n in range(800)]
    assert black != blue
    assert mean(a * b > 0 for a, b in zip(black, blue, strict=True)) > 0.65
    assert mean(x > 0 for x in black) == pytest.approx(0.5, abs=0.06)


def test_a_lean_is_the_same_on_every_day_and_in_every_order() -> None:
    first = {v.variant_id: size_lean(42, v, SIZES) for v in ROWS}
    from jambo_ml.simulate.world import lifecycle as code

    code._leans.cache_clear()
    assert {v.variant_id: size_lean(42, v, SIZES) for v in reversed(ROWS)} == first
    assert {v.variant_id: size_lean(7, v, SIZES) for v in ROWS} != first
    # Price and stock have nothing to do with it.
    changed: Variant = replace(ROWS[0], opening_units=99, price_cents=1)
    assert size_lean(42, changed, SIZES) == first[ROWS[0].variant_id]


# --- A range that pulls people in ---


def grown_day() -> date:
    return max(v.launch for v in ROWS)


def test_a_wider_range_wins_more_of_the_visitors_and_less_and_less() -> None:
    opening = range_appeal(42, STORE, ROWS, DAY, PULLING)
    then = range_appeal(42, STORE, ROWS, grown_day(), PULLING)
    first = offers(DAY, PULLING, opening=opening)
    for a, b in zip(offers(DAY).menus, first.menus, strict=True):
        assert a.conversion == pytest.approx(b.conversion)  # the opening range is today's
    grown = offers(grown_day(), PULLING, opening=opening)
    pulls = defaultdict(list)
    for i, (a, b) in enumerate(zip(offers(grown_day()).menus, grown.menus, strict=True)):
        assert a.cumulative == b.cumulative  # who buys what is as it was
        times = then[i] / opening[i]
        assert times >= 1 and b.conversion >= a.conversion
        assert b.conversion == pytest.approx(a.conversion * times / (0.5 + 0.5 * times))
        assert b.conversion < 2 * a.conversion  # never more than 1 / (1 - 0.5)
        pulls[times > 1].append(b.conversion / a.conversion)
    assert pulls[True] and min(pulls[True]) > 1


def test_a_shrinking_range_loses_visitors() -> None:
    opening = range_appeal(42, STORE, ROWS, DAY, PULLING)
    half = [v for v in ROWS if int(v.style_id.split("-")[1]) % 2]
    whole = prepare(42, STORE, DAY, ROWS, P, trends=True, habits=PULLING, opening=opening)
    less = prepare(42, STORE, DAY, half, P, trends=True, habits=PULLING, opening=opening)
    for a, b in zip(whole.menus, less.menus, strict=True):
        assert b.conversion < a.conversion


def test_the_pull_does_not_look_at_the_shelf_or_the_prices() -> None:
    # Two buying rules that meet the same shoppers still do.
    opening = range_appeal(42, STORE, ROWS, DAY, PULLING)
    empty = [replace(v, opening_units=0) for v in ROWS]
    assert range_appeal(42, STORE, empty, DAY, PULLING) == opening
    day = grown_day()
    more = {"habits": PULLING, "opening": opening, "price_replay": True, "trends": True}
    full = prepare(42, STORE, day, ROWS, P, **more)  # type: ignore[arg-type]
    assert prepare(42, STORE, day, empty, P, **more) == full  # type: ignore[arg-type]
    deals = {v.variant_id: 2000 for v in ROWS[::3] if v.launch <= day}
    sale = prepare(42, STORE, day, ROWS, P, discounts=deals, **more)  # type: ignore[arg-type]
    for a, b in zip(full.menus, sale.menus, strict=True):
        assert b.conversion >= a.conversion  # everybody who asked before still asks


def test_without_an_opening_range_there_is_no_pull() -> None:
    day = grown_day()
    assert replace(offers(day, PULLING), habits=USUAL) == offers(day)
    with pytest.raises(ValueError):
        offers(day, PULLING, opening=(1.0,))
