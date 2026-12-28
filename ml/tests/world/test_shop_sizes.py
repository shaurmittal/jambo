"""Smaller and mid-sized shops with a few of every size, and stores with many suppliers."""

from collections import Counter, defaultdict
from dataclasses import fields, replace
from datetime import date
from functools import cache
from itertools import pairwise
from statistics import mean, median

import pytest

from jambo_ml.simulate.world.business import Store, business
from jambo_ml.simulate.world.catalog import (
    FAR_FEWER,
    FAR_MORE,
    MID_SIZED,
    SMALLER,
    RangeDraw,
    Variant,
    catalog,
    drawn_range,
    sized_range,
)
from jambo_ml.simulate.world.catalog_habits import (
    MANY_SUPPLIERS,
    CatalogHabits,
    catalog_habits,
)

START = date(2026, 1, 5)


@cache
def draws() -> tuple[tuple[Store, RangeDraw], ...]:
    """Many stores as the settings for training make them, without their catalogs."""
    found = []
    for seed in (42, 7, 11, 23):
        for index in range(600):
            store = business(seed, index, floor_requests=(4, 6))
            habits = catalog_habits(seed, store.store_id)
            found.append((store, sized_range(seed, store, habits=habits)))
    return tuple(found)


@cache
def some() -> tuple[tuple[CatalogHabits, RangeDraw, tuple[Variant, ...]], ...]:
    found = []
    for seed in (42, 7, 11, 23):
        for index in range(25):
            store = business(seed, index)
            habits = catalog_habits(seed, store.store_id)
            rows = catalog(seed, store, START, None, own_range=True, habits=habits, shop_sizes=True)
            found.append((habits, sized_range(seed, store, habits=habits), rows))
    return tuple(found)


def test_two_shops_in_three_are_smaller_ones() -> None:
    """The founders said 65% and 35%, and 7 exceptions in 100 on each side."""
    shops = Counter(draw.shop for _, draw in draws())
    usual = shops["smaller"] + shops["mid-sized"]
    assert shops["mid-sized"] / usual == pytest.approx(0.35, abs=0.03)
    far = [draw.styles for _, draw in draws() if draw.shop == "exception"]
    few = sum(styles <= FAR_FEWER[1] for styles in far)
    assert few / len(draws()) == pytest.approx(0.07, abs=0.015)
    assert (len(far) - few) / len(draws()) == pytest.approx(0.07, abs=0.015)


def test_a_shop_has_the_styles_of_its_size() -> None:
    ends = {"smaller": [SMALLER], "mid-sized": [MID_SIZED], "exception": [FAR_FEWER, FAR_MORE]}
    for _, draw in draws():
        assert any(low <= draw.styles <= high for low, high in ends[draw.shop or ""])


def test_a_busy_shop_is_more_often_a_mid_sized_one() -> None:
    sizes = defaultdict(list)
    for store, draw in draws():
        band = (
            "quiet" if store.weekly_visits < 150 else "busy" if store.weekly_visits >= 600 else ""
        )
        if draw.shop != "exception":
            sizes[band].append(draw.shop == "mid-sized")
    assert mean(sizes["quiet"]) < 0.25 < 0.45 < mean(sizes["busy"])


def test_very_quiet_shops_differ_and_none_is_cut() -> None:
    """The 40 weeks that one of every size may last are in the draw, and cut nothing off."""
    assert not any(draw.moved or draw.wanted != draw.styles for _, draw in draws())
    quiet = [draw.styles for _, draw in draws() if draw.weekly_requests < 30]
    assert len(quiet) > 300
    assert Counter(quiet).most_common(1)[0][1] / len(quiet) < 0.07
    assert min(quiet) < 25 and max(quiet) > 150
    others = [draw.styles for _, draw in draws() if draw.weekly_requests >= 30]
    assert mean(n <= 50 for n in quiet) > 2 * mean(n <= 50 for n in others) > 0


def test_the_catalog_carries_the_range() -> None:
    for _, draw, rows in some():
        assert len({row.style_id for row in rows}) == draw.styles


def test_no_size_that_is_on_sale_is_left_out_for_being_shallow() -> None:
    """A line opens with nothing if it launches later, or if it is one of the 12% sold out."""
    empty = on_sale = 0
    for _, _, rows in some():
        now = [row for row in rows if row.launch <= START]
        on_sale += len(now)
        empty += sum(not row.opening_units for row in now)
        assert not any(row.opening_units for row in rows if row.launch > START)
    assert empty / on_sale == pytest.approx(0.12, abs=0.01)


def test_a_store_with_a_year_of_stock_keeps_one_of_every_size() -> None:
    """The limit on the opening stock takes from the deep lines and empties none."""
    quiet = 0
    for index in range(40):
        store = business(42, index, floor_requests=(4, 6))
        habits = replace(catalog_habits(42, store.store_id), cover_weeks=90.0, traffic_guess=1.0)
        if sized_range(42, store, habits=habits).weekly_requests > 60:
            continue
        rows = catalog(42, store, START, None, own_range=True, habits=habits, shop_sizes=True)
        now = [row for row in rows if row.launch <= START]
        assert mean(not row.opening_units for row in now) < 0.2
        quiet += 1
    assert quiet > 5


def test_no_store_opens_with_more_than_a_year_of_sales() -> None:
    for seed in (42, 7, 11, 23):
        for index in range(40):
            store = business(seed, index, floor_requests=(4, 6))
            habits = catalog_habits(seed, store.store_id)
            draw = sized_range(seed, store, habits=habits)
            if draw.weekly_requests < 30:
                rows = catalog(
                    seed, store, START, None, own_range=True, habits=habits, shop_sizes=True
                )
                units = sum(row.opening_units for row in rows)
                assert units <= 55 * draw.weekly_requests


def test_a_weak_eye_still_moves_some_of_the_second_pairs() -> None:
    """In every store, and not all of them in one and none in the next."""
    for index in range(12):
        store = business(42, index)
        habits = replace(catalog_habits(42, store.store_id), eye=0.3)
        rule = {"own_range": True, "shop_sizes": True, "habits": habits}
        plain = catalog(42, store, START, None, **rule, informed_opening=False)
        moved = catalog(42, store, START, None, **rule)
        lost = [
            after.opening_units == 1
            for before, after in zip(plain, moved, strict=True)
            if before.opening_units == 2
        ]
        if len(lost) > 60:
            assert 0.1 < mean(lost) < 0.4


def best_and_normal(rows: tuple[Variant, ...]) -> tuple[float, float]:
    """Units of the deepest item in its three best sizes, and of the middle size of the store."""
    items = defaultdict(list)
    for row in rows:
        if row.opening_units:
            items[row.style_id, row.color].append(row.opening_units)
    best = max(mean(sorted(units)[-3:]) for units in items.values() if len(units) > 2)
    return best, median(unit for units in items.values() for unit in units)


def test_the_shop_we_asked_is_among_these_stores() -> None:
    """Two of a normal shoe, and 15 of its best seller in the three best sizes."""
    found = [best_and_normal(rows) for *_, rows in some()]
    bests, normals = zip(*found, strict=True)
    assert min(normals) < 2 < max(normals)
    assert min(bests) < 15 < max(bests)
    ratios = [best / normal for best, normal in found]
    assert mean(ratio > 7.5 for ratio in ratios) > 0.03


def test_an_owner_with_a_good_eye_buys_more_of_what_they_believe_in() -> None:
    ratios = defaultdict(list)
    for habits, _, rows in some():
        best, normal = best_and_normal(rows)
        assert habits.eye is not None
        ratios["good" if habits.eye > 0.6 else "poor" if habits.eye < 0.3 else ""].append(
            best / normal
        )
    assert median(ratios["good"]) > 1.4 * median(ratios["poor"])


def test_the_stock_of_all_stores_is_about_what_it_was() -> None:
    before = after = 0
    for seed in (42, 7, 11, 23):
        for index in range(25):
            store = business(seed, index)
            habits = catalog_habits(seed, store.store_id)
            usual = catalog(seed, store, START, None, own_range=True, habits=habits)
            before += sum(row.opening_units for row in usual)
    after = sum(row.opening_units for *_, rows in some() for row in rows)
    assert after == pytest.approx(before, rel=0.2)


def test_moving_stock_to_the_favourites_adds_and_loses_nothing() -> None:
    for index in range(10):
        store = business(42, index)
        rule = {"own_range": True, "shop_sizes": True}
        plain = catalog(42, store, START, None, **rule, informed_opening=False)
        moved = catalog(42, store, START, None, **rule)
        by_size = [Counter(), Counter()]
        for counter, rows in zip(by_size, (plain, moved), strict=True):
            for row in rows:
                counter[row.size_index] += row.opening_units
        assert by_size[0] == by_size[1]
        assert all(
            bool(a.opening_units) == bool(b.opening_units)
            for a, b in zip(plain, moved, strict=True)
        )


def test_later_collections_leave_the_opening_range_alone() -> None:
    store = business(42, 3)
    rule = {"own_range": True, "shop_sizes": True}
    opening = catalog(42, store, START, None, **rule)
    runs = [catalog(42, store, START, None, **rule, days=n, collections=True) for n in (100, 400)]
    assert all(run[: len(opening)] == opening for run in runs)
    for shorter, longer in pairwise(runs):
        assert set(shorter) <= set(longer)


def test_every_draw_has_a_stream_of_its_own() -> None:
    """Were two of them one draw, an exception would always lie at the same end."""
    far = [draw.wanted for _, draw in draws() if FAR_MORE[0] < draw.wanted]
    assert min(far) < 185 and max(far) > 275
    few = [draw.wanted for _, draw in draws() if draw.wanted < FAR_FEWER[1]]
    assert min(few) < 18 and max(few) > 44
    within = [draw.wanted for _, draw in draws() if draw.shop == "mid-sized"]
    assert min(within) < 90 and max(within) > 160


def test_two_stores_do_not_draw_the_same_range() -> None:
    base = business(42, 1)
    alike = {
        sized_range(42, replace(base, store_id=f"store-{index}")).wanted for index in range(60)
    }
    assert len(alike) > 30


def test_it_is_off_unless_it_is_asked_for() -> None:
    store = business(42, 3)
    usual = catalog(42, store, START, None, own_range=True)
    assert usual == catalog(42, store, START, None, own_range=True, shop_sizes=False)
    assert drawn_range(42, store).shop is None
    with pytest.raises(ValueError, match="needs own_range"):
        catalog(42, store, START, None, shop_sizes=True)
    with pytest.raises(ValueError, match="must be a boolean"):
        catalog(42, store, START, None, own_range=True, shop_sizes=1)


def test_many_suppliers_change_nothing_else_of_a_store() -> None:
    names = [field.name for field in fields(CatalogHabits) if field.name != "suppliers"]
    for index in range(20):
        few = catalog_habits(42, f"store-{index}")
        many = catalog_habits(42, f"store-{index}", many_suppliers=True)
        assert all(getattr(few, name) == getattr(many, name) for name in names)
    with pytest.raises(ValueError, match="must be a boolean"):
        catalog_habits(42, "store-1", many_suppliers=1)


def test_how_many_suppliers_a_store_has() -> None:
    """A shop with 30 to 40 is inside, and its ten main ones bring about what the owner said."""
    counts, main = [], []
    for seed in (42, 7, 11, 23):
        for index in range(200):
            suppliers = catalog_habits(seed, f"store-{index}", many_suppliers=True).suppliers
            assert suppliers is not None
            counts.append(len(suppliers))
            assert len({name for name, _ in suppliers}) == len(suppliers)
            if 30 <= len(suppliers) <= 40:
                main.append(sum(sorted((share for _, share in suppliers), reverse=True)[:10]))
    assert (min(counts), max(counts)) == MANY_SUPPLIERS
    assert 5 <= median(counts) <= 11
    assert 0.5 < mean(main) < 0.7


def test_two_stores_seldom_share_most_of_their_suppliers() -> None:
    stores = [
        {name for name, _ in catalog_habits(42, f"store-{n}", many_suppliers=True).suppliers or ()}
        for n in range(200)
    ]
    large = [names for names in stores if len(names) >= 20]
    pairs = [(one, other) for one in large for other in large if one is not other]
    assert mean(len(one & other) / len(one) for one, other in pairs) < 0.2


def test_the_number_of_many_suppliers_is_a_draw_of_its_own() -> None:
    few, many = [], []
    for index in range(300):
        name = f"store-{index}"
        few.append(len(catalog_habits(42, name).suppliers or ()))
        many.append(len(catalog_habits(42, name, many_suppliers=True).suppliers or ()))
    low = median(count for count, usual in zip(many, few, strict=True) if usual <= 3)
    high = median(count for count, usual in zip(many, few, strict=True) if usual > 3)
    assert 0.6 < low / high < 1.7
