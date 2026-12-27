"""Every store has catalog habits of its own, behind a switch that is off."""

import re
from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import replace
from datetime import date
from functools import cache
from math import log
from pathlib import Path
from random import Random
from statistics import correlation, median

import pytest

from jambo_ml.simulate.world.business import Store, business
from jambo_ml.simulate.world.catalog import (
    Variant,
    _weekly_requests,
    catalog,
    drawn_range,
    usual_range,
)
from jambo_ml.simulate.world.catalog_habits import (
    COLORS,
    COST_LIMITS,
    MARKUP_LIMITS,
    MOST_WEEKS,
    RANGES,
    SUPPLIER_POOL,
    USUAL,
    CatalogHabits,
    believed_appeal,
    catalog_habits,
)
from jambo_ml.simulate.world.lifecycle import lifecycle
from jambo_ml.simulate.world.suppliers import opening_cash_cents, opening_pack_limit

MONDAY = date(2026, 1, 5)
STORES = range(400)
HABITS = [catalog_habits(42, f"store-{i}") for i in STORES]


@cache
def shop(seed: int, index: int) -> Store:
    return business(seed, index, floor_requests=(4, 6), flat_weekends_27=True)


@cache
def rows_of(seed: int, index: int, habits: CatalogHabits | None = None) -> tuple[Variant, ...]:
    """The opening range as the runs for training would have it. None: the store's own habits."""
    store = shop(seed, index)
    own = catalog_habits(seed, store.store_id) if habits is None else habits
    return catalog(seed, store, MONDAY, None, own_range=True, habits=own)


def styles_of(rows: Sequence[Variant]) -> dict[str, list[Variant]]:
    styles: dict[str, list[Variant]] = {}
    for row in rows:
        styles.setdefault(row.style_id, []).append(row)
    return styles


def middle(pair: tuple[float, float]) -> float:
    return sum(pair) / 2


def width(pair: tuple[float, float]) -> float:
    return (pair[1] - pair[0]) / sum(pair)


# --- The draws ---

DRAWN = {
    "cost_middle_cents": [middle(h.cost_cents) for h in HABITS],
    "cost_width": [width(h.cost_cents) for h in HABITS],
    "markup_middle": [middle(h.markup) for h in HABITS],
    "markup_width": [width(h.markup) for h in HABITS],
    "main_ending_share": [h.main_ending_share for h in HABITS if len(h.endings) > 1],
    "whole_from_cents": [h.whole_from_cents for h in HABITS if h.whole_from_cents],
    "cover_weeks": [h.cover_weeks for h in HABITS],
    "traffic_guess": [h.traffic_guess for h in HABITS],
    "eye": [h.eye for h in HABITS],
    "suppliers": [len(h.suppliers or ()) for h in HABITS],
    "colors_most": [h.colors_most for h in HABITS],
}
# What every store has today, or its two ends. An eye that does as much as today's rule is
# measured below, and round prices are new.
TODAY = {
    "cost_middle_cents": (middle(USUAL.cost_cents),),
    "cost_width": (width(USUAL.cost_cents),),
    "markup_middle": (middle(USUAL.markup),),
    "markup_width": (width(USUAL.markup),),
    "cover_weeks": (6, 10),
    "traffic_guess": (1,),
    "suppliers": (4,),
    "colors_most": (3,),
}


@pytest.mark.parametrize("name", RANGES)
def test_a_habit_is_in_its_range_and_takes_many_values(name: str) -> None:
    low, high = RANGES[name]
    drawn = DRAWN[name]
    assert drawn and all(low * 0.999 <= value <= high * 1.001 for value in drawn)
    if name in ("suppliers", "colors_most"):
        assert set(drawn) == set(range(int(low), int(high) + 1))
    else:
        assert len(set(drawn)) > 0.9 * len(drawn)
    # Costs and markups are as far apart today as in few stores with habits.
    least = 0.01 if name.endswith("width") else 0.1
    for today in TODAY.get(name, ()):
        assert low < today < high
        for side in (sum(v <= today for v in drawn), sum(v >= today for v in drawn)):
            assert side > least * len(drawn)


def test_nobody_buys_much_more_than_a_year_of_stock() -> None:
    """Weeks of what will really be asked for: the cover, times the guess of the traffic."""
    drawn = [catalog_habits(seed, f"store-{i}") for seed in range(10) for i in range(400)]
    weeks = [habits.cover_weeks * habits.traffic_guess for habits in drawn]
    assert max(weeks) <= MOST_WEEKS * 1.001
    assert 0.02 < sum(n > 40 for n in weeks) / len(weeks) < 0.06
    # No heap of stores at the cap: the guess is drawn below it, and not cut off at it.
    assert sum(n > MOST_WEEKS * 0.98 for n in weeks) / len(weeks) < 0.005
    # The deepest buyers can still be wrong both ways.
    deep = [habits.traffic_guess for habits in drawn if habits.cover_weeks > 35]
    assert min(deep) < 0.6 and max(deep) > 1.3


def test_every_range_is_drawn() -> None:
    assert set(DRAWN) == set(RANGES)


def test_the_ends_of_costs_and_markups_stay_inside_limits_that_hold_todays() -> None:
    for name, limits in (("cost_cents", COST_LIMITS), ("markup", MARKUP_LIMITS)):
        today = getattr(USUAL, name)
        assert limits[0] <= today[0] < today[1] <= limits[1]
        for habits in HABITS:
            low, high = getattr(habits, name)
            assert limits[0] <= low < high <= limits[1]
    # A width of today's is allowed around today's middle, so today's range is one of them.
    assert middle(USUAL.cost_cents) * (1 - width(USUAL.cost_cents)) >= COST_LIMITS[0]


def test_stores_price_in_ways_of_their_own() -> None:
    ways = Counter(
        "raw" if not h.endings else "one" if len(h.endings) == 1 else "mix" for h in HABITS
    )
    assert min(ways.values()) > 0.1 * len(HABITS) and len(ways) == 3
    assert {h.endings[0] for h in HABITS if h.endings} == {99, 95, 0, 50}
    assert all(len(set(h.endings)) == len(h.endings) for h in HABITS)
    whole = [h for h in HABITS if h.whole_from_cents]
    assert 0.2 * len(HABITS) < len(whole) < 0.6 * len(HABITS)
    assert {h.whole_step_cents for h in whole} == {500, 1000}
    # A store with today's raw numbers has them for dear goods too.
    assert all(h.endings for h in whole)


def test_habits_follow_from_the_seed_and_the_store_alone() -> None:
    again = [catalog_habits(42, f"store-{i}") for i in reversed(STORES)]
    assert again[::-1] == HABITS
    assert len(set(HABITS)) == len(HABITS)
    assert catalog_habits(7, "store-0") != HABITS[0]
    # How far apart the store's styles are is told and not drawn.
    assert catalog_habits(42, "store-0", appeal_spread=1.8) == replace(HABITS[0], appeal_spread=1.8)
    with pytest.raises(ValueError, match="store"):
        catalog_habits(42, " ")


@pytest.mark.parametrize(
    "wrong",
    [
        {"cost_cents": (0, 100)},
        {"cost_cents": (500, 400)},
        {"cost_cents": (500.0, 600.0)},
        {"markup": (0.9, 2.0)},
        {"markup": (2.0, 1.5)},
        {"endings": (100,)},
        {"endings": (99, 99)},
        {"endings": (True,)},
        {"main_ending_share": 1.2},
        {"whole_from_cents": 0},
        {"whole_step_cents": 0},
        {"cover_weeks": 0},
        {"cover_weeks": float("nan")},
        {"traffic_guess": 0},
        {"traffic_guess": float("inf")},
        {"eye": 1.1},
        {"eye": -0.1},
        {"appeal_spread": -1},
        {"suppliers": ()},
        {"suppliers": (("", 1.0),)},
        {"suppliers": (("supplier-1", 0.5), ("supplier-1", 0.5))},
        {"suppliers": (("supplier-1", 0.0),)},
        {"colors_most": 0},
        {"colors_most": len(COLORS) + 1},
    ],
)
def test_habits_that_make_no_sense_are_refused(wrong: dict[str, object]) -> None:
    with pytest.raises(ValueError, match="impossible catalog habit"):
        CatalogHabits(**wrong)


def test_a_supplier_may_have_next_to_nothing() -> None:
    """Shares are drawn, and in millions of stores one will be tiny. It is no reason to stop."""
    shares = (("supplier-1", 1.0), ("supplier-2", 1e-12))
    rows = catalog(42, shop(42, 0), MONDAY, 50, habits=CatalogHabits(suppliers=shares))
    assert {row.supplier_id for row in rows} == {"supplier-1"}


def test_a_catalog_takes_habits_and_nothing_else() -> None:
    with pytest.raises(ValueError, match="habits"):
        catalog(42, shop(42, 0), MONDAY, habits=None)


def test_the_usual_habits_give_todays_catalog() -> None:
    assert CatalogHabits() == USUAL
    for index in range(12):
        store = shop(42, index)
        usual = catalog(42, store, MONDAY, None, days=365, collections=True)
        assert usual == catalog(42, store, MONDAY, None, days=365, collections=True, habits=USUAL)


# --- Prices ---


def test_some_stores_are_cheap_and_some_are_dear() -> None:
    def spread(usual: bool) -> float:
        prices = sorted(
            median(row.price_cents for row in rows_of(42, i, USUAL if usual else None))
            for i in STORES
        )
        return prices[len(prices) * 9 // 10] / prices[len(prices) // 10]

    # Today's stores differ too, by the luck of the few styles that a small one has.
    assert spread(usual=True) < 2.5
    assert spread(usual=False) > 5


def test_a_style_costs_and_sells_for_what_suits_the_store() -> None:
    for i, habits in enumerate(HABITS):
        for rows in styles_of(rows_of(42, i)).values():
            cost, price = rows[0].cost_cents, rows[0].price_cents
            assert {(row.cost_cents, row.price_cents) for row in rows} == {(cost, price)}
            assert type(cost) is int and type(price) is int
            assert habits.cost_cents[0] <= cost <= habits.cost_cents[1]
            assert price > cost
            # A price is moved to the nearest point, which is half a dollar or half a step away,
            # or one point up where the nearest would not be more than the cost.
            room = habits.whole_step_cents if habits.whole_from_cents else 100
            low, high = habits.markup
            assert low * cost - room <= price <= high * cost + room


def ending_shares(index: int) -> Counter[int]:
    prices = [rows[0].price_cents for rows in styles_of(rows_of(42, index)).values()]
    counts = Counter(price % 100 for price in prices)
    return Counter({ending: n / len(prices) for ending, n in counts.items()})


def test_prices_end_the_way_the_store_likes() -> None:
    seen = Counter()
    for i, habits in enumerate(HABITS):
        shares = ending_shares(i)
        if not habits.endings:
            seen["raw"] += 1
            continue
        assert set(shares) <= {*habits.endings, 0}
        if habits.whole_from_cents is None and len(habits.endings) == 1:
            assert shares == {habits.endings[0]: 1}
            seen["one"] += 1
    assert min(seen["raw"], seen["one"]) > 30
    # Over all the styles of the stores of each kind.
    raw = [i for i in STORES if not HABITS[i].endings]
    points = sum(sum(ending_shares(i)[e] for e in (99, 95, 0)) for i in raw) / len(raw)
    assert points < 0.08
    mixed = [i for i in STORES if len(HABITS[i].endings) > 1 and not HABITS[i].whole_from_cents]
    for i in mixed:
        if len(styles_of(rows_of(42, i))) >= 30:
            main = ending_shares(i)[HABITS[i].endings[0]]
            assert main == pytest.approx(HABITS[i].main_ending_share, abs=0.25)


def test_dear_goods_have_whole_prices_where_the_store_does_that() -> None:
    dear = 0
    for i, habits in enumerate(HABITS):
        if habits.whole_from_cents is None:
            continue
        for rows in styles_of(rows_of(42, i)).values():
            price = rows[0].price_cents
            if price >= habits.whole_from_cents + habits.whole_step_cents:
                assert price % habits.whole_step_cents == 0
                dear += 1
    assert dear > 200


def test_only_the_list_price_is_rounded() -> None:
    for i in range(60):
        raw = replace(HABITS[i], endings=(), whole_from_cents=None)
        if raw == HABITS[i]:
            continue
        for a, b in zip(rows_of(42, i), rows_of(42, i, raw), strict=True):
            assert replace(a, price_cents=b.price_cents) == b


# --- The opening stock ---


def opening_and_demand(habits: CatalogHabits | None) -> float:
    stock, demand = [], []
    for seed in (42, 7):
        for i in range(200):
            units = sum(row.opening_units for row in rows_of(seed, i, habits))
            stock.append(log(max(1, units)))
            demand.append(log(_weekly_requests(seed, shop(seed, i))))
    return correlation(stock, demand)


def test_the_opening_stock_gives_the_hidden_demand_away_much_less() -> None:
    assert opening_and_demand(USUAL) > 0.95
    assert opening_and_demand(None) < 0.88


def test_a_store_opens_with_the_weeks_it_wants_of_the_shoppers_it_expects() -> None:
    ratios = []
    for i, habits in enumerate(HABITS):
        weekly = _weekly_requests(42, shop(42, i))
        expected = weekly * habits.traffic_guess * habits.cover_weeks
        if len(styles_of(rows_of(42, i))) >= 12:
            ratios.append(sum(row.opening_units for row in rows_of(42, i)) / expected)
    assert len(ratios) > 100
    # The same luck as today: a few deep and shallow styles, and sizes that are empty.
    assert 0.85 < median(ratios) < 1.15
    assert sum(0.5 < ratio < 1.7 for ratio in ratios) > 0.9 * len(ratios)


def test_the_number_of_styles_follows_what_the_owner_expects() -> None:
    from dataclasses import astuple

    for rule in (drawn_range, usual_range):
        for i, habits in enumerate(HABITS):
            store = shop(42, i)
            usual, own = rule(42, store), rule(42, store, habits=habits)
            assert usual == rule(42, store, habits=USUAL)
            # What will really come is what the manifest has under this name.
            assert own.weekly_requests == usual.weekly_requests and own.factor == usual.factor
            expected = replace(store, weekly_visits=store.weekly_visits * habits.traffic_guess)
            assert astuple(own)[1:] == astuple(rule(42, expected))[1:]
            if habits.traffic_guess > 1:
                assert own.styles >= usual.styles
            else:
                assert own.styles <= usual.styles


def test_the_catalog_and_the_two_rules_agree_on_the_number_of_styles() -> None:
    differs = 0
    for i, habits in enumerate(HABITS):
        store = shop(42, i)
        rows = catalog(42, store, MONDAY, None, habits=habits)
        assert len(styles_of(rows)) == usual_range(42, store, habits=habits).styles
        drawn = drawn_range(42, store, habits=habits).styles
        assert len(styles_of(rows_of(42, i))) == drawn
        differs += drawn != drawn_range(42, store).styles
    assert differs > 300
    # A number of styles that the caller gives is not the owner's to guess.
    assert len(styles_of(catalog(42, shop(42, 0), MONDAY, 24, habits=HABITS[0]))) == 24


def styles_and_demand(habits: CatalogHabits | None) -> float:
    styles, demand = [], []
    for seed in (42, 7):
        for i in range(200):
            styles.append(log(len(styles_of(rows_of(seed, i, habits)))))
            demand.append(log(_weekly_requests(seed, shop(seed, i))))
    return correlation(styles, demand)


def test_the_number_of_styles_gives_a_little_less_of_the_hidden_demand_away() -> None:
    # Only a little: the range grows with the square root of the traffic, and the guess with it.
    assert styles_and_demand(None) < styles_and_demand(USUAL) - 0.01


def within_store(habits: CatalogHabits) -> float:
    """How far opening units per style and colour go with hidden appeal, inside a store."""
    found = []
    for i in range(120):
        units: Counter[tuple[str, str]] = Counter()
        for row in rows_of(42, i, habits):
            if row.launch <= MONDAY:
                units[row.style_id, row.color] += row.opening_units
        if len(units) < 10:
            continue
        appeal = [log(lifecycle(42, f"store-{i}", *key).appeal) for key in units]
        found.append(correlation([log(1 + n) for n in units.values()], appeal))
    assert len(found) > 50
    return sum(found) / len(found)


def test_a_better_eye_puts_more_of_the_opening_stock_where_it_will_sell() -> None:
    today = within_store(USUAL)
    none, half, good = (
        within_store(replace(USUAL, eye=eye)) for eye in (0.0, 0.5, RANGES["eye"][1])
    )
    assert abs(none) < 0.1
    assert none + 0.1 < half < good - 0.1
    # What every store has today is one of the strengths a store can draw.
    assert none + 0.1 < today < good - 0.05


def test_an_eye_moves_stock_and_makes_none() -> None:
    for i in range(60):
        blind = rows_of(42, i, replace(HABITS[i], eye=0.0))
        seeing = rows_of(42, i, replace(HABITS[i], eye=0.9))
        moved: Counter[str] = Counter()
        for a, b in zip(blind, seeing, strict=True):
            assert replace(a, opening_units=b.opening_units) == b
            assert bool(a.opening_units) == bool(b.opening_units)
            moved[a.size] += b.opening_units - a.opening_units
        assert not any(moved.values())
        # An owner who does not look at the styles, whatever their eye, moves nothing.
        store = shop(42, i)
        blind_buy = catalog(42, store, MONDAY, None, own_range=True, informed_opening=False)
        no_eye = replace(USUAL, eye=0.0)
        assert catalog(42, store, MONDAY, None, own_range=True, habits=no_eye) == blind_buy


# --- What the owner believes ---


def belief_and_appeal(eye: float, spread: float = 1.1, seed: int = 42) -> float:
    believed, true = [], []
    for n in range(3_000):
        key = seed, f"store-{n % 60}", f"style-{n}", COLORS[n % len(COLORS)]
        believed.append(log(believed_appeal(*key, eye, spread=spread)))
        true.append(log(lifecycle(*key, spread=spread).appeal))
    return correlation(believed, true)


@pytest.mark.parametrize("spread", [0.4, 1.1, 1.8])
def test_a_better_eye_judges_styles_better_and_no_eye_knows_nothing(spread: float) -> None:
    found = [belief_and_appeal(eye, spread) for eye in (0, 0.25, 0.5, 0.75, 0.9, 1)]
    assert abs(found[0]) < 0.05
    assert all(b > a + 0.05 for a, b in zip(found, found[1:], strict=False))
    # The eye is this correlation, so it says how good it is.
    assert found == pytest.approx([0, 0.25, 0.5, 0.75, 0.9, 1], abs=0.05)


def test_beliefs_are_as_far_apart_as_the_styles_of_the_store() -> None:
    from statistics import stdev

    for spread in (0.4, 1.1, 1.8):
        for eye in (0, 0.5, 0.9):
            believed = [
                log(believed_appeal(7, "store-1", f"style-{n}", "blue", eye, spread=spread))
                for n in range(2_000)
            ]
            assert stdev(believed) == pytest.approx(spread, rel=0.1)
            assert median(believed) == pytest.approx(0, abs=0.12 * spread)


def test_a_belief_is_the_same_whenever_it_is_asked_and_the_stores_own() -> None:
    key = 42, "store-1", "style-3", "black"
    asked = believed_appeal(*key, 0.5)
    believed_appeal(42, "store-2", "style-3", "black", 0.5)
    assert believed_appeal(*key, 0.5) == asked > 0
    others = {
        believed_appeal(42, f"store-{s}", f"style-{n}", c, 0.5)
        for s in range(4)
        for n in range(4)
        for c in ("black", "blue")
    }
    assert len(others) == 32
    for eye in (-0.1, 1.1, float("nan")):
        with pytest.raises(ValueError, match="eye"):
            believed_appeal(*key, eye)


# --- Suppliers and colours ---


def test_a_run_has_many_suppliers_and_a_store_a_few_of_its_own() -> None:
    everyone: Counter[str] = Counter()
    lead = []
    for i, habits in enumerate(HABITS):
        names = [name for name, _ in habits.suppliers]
        assert len(set(names)) == len(names)
        assert sum(share for _, share in habits.suppliers) == pytest.approx(1)
        everyone.update(names)
        styles = styles_of(rows_of(42, i))
        used = Counter(rows[0].supplier_id for rows in styles.values())
        assert all(len({row.supplier_id for row in rows}) == 1 for rows in styles.values())
        assert used.keys() <= set(names)
        if len(styles) >= 20 and len(names) >= 3:
            lead.append(max(used.values()) / len(styles) * len(names))
    assert all(re.fullmatch(r"supplier-(0|[1-9]\d*)", name) for name in everyone)
    assert set(everyone) == {f"supplier-{n}" for n in range(SUPPLIER_POOL)}
    # Nobody serves every store, and all serve several.
    assert 5 < min(everyone.values()) and max(everyone.values()) < len(HABITS) / 4
    # The largest supplier has clearly more than an even share of the styles.
    assert len(lead) > 30 and median(lead) > 1.4


def test_a_style_goes_to_a_supplier_as_often_as_the_shares_say() -> None:
    shares = (("supplier-7", 0.7), ("supplier-30", 0.2), ("supplier-2", 0.1))
    rows = catalog(42, shop(42, 0), MONDAY, 3_000, habits=replace(USUAL, suppliers=shares))
    used = Counter(rows[0].supplier_id for rows in styles_of(rows).values())
    assert {name: n / 3_000 for name, n in used.items()} == pytest.approx(dict(shares), abs=0.03)


def test_a_store_has_its_own_number_of_colours_from_a_longer_list() -> None:
    assert {"black", "blue", "sand"} < set(COLORS)
    assert all(re.fullmatch(r"[a-z]+", color) for color in COLORS)
    seen: set[str] = set()
    for i, habits in enumerate(HABITS):
        counts = [len({row.color for row in rows}) for rows in styles_of(rows_of(42, i)).values()]
        assert max(counts) <= habits.colors_most
        seen |= {row.color for row in rows_of(42, i)}
        if len(counts) >= 25:
            assert set(counts) == set(range(1, habits.colors_most + 1))
    assert seen == set(COLORS)


# --- Together ---


def test_everything_else_about_a_style_is_as_it_was() -> None:
    """The same luck: the sizes of a style and its launch do not move."""
    for i in range(60):
        usual, own = rows_of(42, i, USUAL), rows_of(42, i, replace(HABITS[i], colors_most=None))
        # The same styles, and then more or fewer of them by what the owner expects.
        both = min(len(usual), len(own))
        assert both > 0 and (len(usual) != len(own)) <= (HABITS[i].traffic_guess != 1)
        for a, b in zip(usual[:both], own[:both], strict=True):
            changed = {
                "supplier_id": a.supplier_id,
                "cost_cents": a.cost_cents,
                "price_cents": a.price_cents,
                "opening_units": a.opening_units,
            }
            assert replace(b, **changed) == a


def test_the_rules_of_a_catalog_hold_whatever_a_store_draws() -> None:
    added = checked = 0
    for seed in range(40):
        for index in range(50):
            store = shop(seed, index)
            habits = catalog_habits(seed, store.store_id)
            asked = {"own_range": True, "days": 365, "collections": True, "habits": habits}
            rows = catalog(seed, store, MONDAY, None, **asked)
            opening = rows_of.__wrapped__(seed, index)
            assert rows[: len(opening)] == opening
            names = list(styles_of(rows))
            assert names == [f"style-{n}" for n in range(len(names))]
            assert len(styles_of(opening)) == drawn_range(seed, store, habits=habits).styles
            assert len({row.variant_id for row in rows}) == len(rows)
            for row in rows:
                assert type(row.cost_cents) is int and type(row.price_cents) is int
                assert 0 < row.cost_cents < row.price_cents
                assert type(row.opening_units) is int and row.opening_units >= 0
                assert row.launch <= MONDAY or row.opening_units == 0
                assert row.variant_id.count("/") == 3
            # What a style of a collection costs, and who sells it, suits the store as well.
            low, high = habits.cost_cents
            suppliers = {name for name, _ in habits.suppliers}
            for row in rows[len(opening) :]:
                assert low <= row.cost_cents <= high and row.supplier_id in suppliers
                if len(habits.endings) == 1 and habits.whole_from_cents is None:
                    assert row.price_cents % 100 == habits.endings[0]
                added += 1
            cash = opening_cash_cents(opening)
            assert type(cash) is int and cash >= 0
            assert opening_pack_limit(opening, MONDAY, cash_cents=cash) >= 1
            checked += 1
    assert checked == 2_000 and added > 10_000


def test_a_catalog_does_not_depend_on_what_was_asked_before() -> None:
    order = list(range(30))
    first = {i: rows_of.__wrapped__(7, i) for i in order}
    Random(1).shuffle(order)
    assert {i: rows_of.__wrapped__(7, i) for i in order} == first


GUIDE = Path(__file__).parents[2] / "docs/world/CATALOG-HABITS.md"


def test_the_guide_has_every_range_as_the_code_has_it() -> None:
    text = GUIDE.read_text(encoding="utf-8")
    listed = defaultdict(set)
    for name, low, high in re.findall(r"`(\w+)`\) \| [^|]* \| ([\d,.]+) to ([\d,.]+) \|", text):
        listed[name].add((float(low.replace(",", "")), float(high.replace(",", ""))))
    assert {name: {tuple(map(float, ends))} for name, ends in RANGES.items()} == listed
