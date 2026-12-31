"""The sizes in which shoes and clothes really come."""

from collections import Counter
from dataclasses import replace
from datetime import date
from itertools import pairwise
from math import log
from statistics import mean

import pytest

from jambo_ml.simulate.world.business import Store, business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import prepare
from jambo_ml.simulate.world.demand_habits import USUAL
from jambo_ml.simulate.world.lifecycle import size_lean
from jambo_ml.simulate.world.next_size import next_size, sizes_beside
from jambo_ml.simulate.world.shopper import preferences
from jambo_ml.simulate.world.size_runs import (
    FOR_WHOM,
    SIZES,
    WHOLE_ONLY,
    WIDE,
    WIDE_FEET,
    WIDE_SHOPS,
    SizeRun,
    SizeRuns,
    always_there,
    comes_in,
    in_its_run,
    owners_guess,
    size_runs,
    sizes_next_to,
    with_size_runs,
)
from jambo_ml.simulate.world.wrong_rings import all_alike

FIRST = date(2026, 1, 5)
SHOPS = [business(42, n) for n in range(600)]
SHOES = [shop for shop in SHOPS if shop.segment == "footwear"]
OPENING = {"styles": None, "own_range": True, "shop_sizes": True, "steady_start": True}


def a_shop(*names: str) -> tuple[Store, SizeRuns]:
    """The first shoe shop that sells for these."""
    for shop in SHOES:
        runs = size_runs(42, shop)
        if tuple(run.name for run in runs.runs) == names:
            return shop, runs
    raise AssertionError(f"no shop for {names}")


def test_the_sizes_are_those_of_the_trade() -> None:
    assert SIZES["footwear"]["mens"][:3] == ("7", "7.5", "8")
    assert SIZES["footwear"]["mens"][-3:] == ("12", "13", "14")
    assert SIZES["footwear"]["womens"][-3:] == ("9.5", "10", "11")
    assert SIZES["footwear"]["kids"][3:7] == ("12.5", "13", "13.5", "1")
    assert not any(".5" in size for run in SIZES["apparel"].values() for size in run)


def test_no_shop_wants_every_size_equally() -> None:
    for shop in SHOPS:
        for run in size_runs(42, shop).runs:
            ends, best = (run.wanted[0], run.wanted[-1]), max(run.wanted)
            assert min(ends) < best / 2
            assert best not in ends


def test_whole_sizes_go_up_to_the_middle_and_down_after_it() -> None:
    for shop in SHOPS:
        for run in size_runs(42, shop).runs:
            whole = [w for w, size in zip(run.wanted, run.sizes, strict=True) if ".5" not in size]
            if run.name.startswith("kids"):
                continue  # 13.5 is a half size, and the run goes on with 1
            turns = [b > a for a, b in pairwise(whole)]
            assert turns == sorted(turns, reverse=True)


def test_shops_differ_in_whom_they_sell_to_and_in_their_middle() -> None:
    found = Counter(
        tuple(run.name for run in size_runs(42, shop).runs if WIDE not in run.name)
        for shop in SHOES
    )
    for names, share in FOR_WHOM["footwear"].items():
        assert found[names] / len(SHOES) == pytest.approx(share, abs=0.06)
    best = {
        max(zip(run.wanted, run.sizes, strict=True))[1]
        for shop in SHOES
        for run in size_runs(42, shop).runs
        if run.name == "mens"
    }
    assert {"9", "10", "11"} <= best


def test_some_shoe_shops_carry_wide_fits_and_never_for_children() -> None:
    grown_ups = [
        size_runs(42, shop)
        for shop in SHOES
        if {run.name for run in size_runs(42, shop).runs} != {"kids"}
    ]
    wide = [runs for runs in grown_ups if runs.wide_styles]
    assert len(wide) / len(grown_ups) == pytest.approx(WIDE_SHOPS, abs=0.07)
    for runs in grown_ups:
        names = {run.name for run in runs.runs}
        assert "kids-wide" not in names
        trade = dict(zip((run.name for run in runs.runs), runs.trade, strict=True))
        for name in names:
            if name.endswith(WIDE):
                usual = trade[name.removesuffix(WIDE)]
                least, most = WIDE_FEET
                assert least <= trade[name] / (trade[name] + usual) <= most
        assert bool(runs.wide_styles) == any(name.endswith(WIDE) for name in names)


def test_the_list_has_an_empty_place_between_two_runs() -> None:
    _, runs = a_shop("mens", "womens")
    assert runs.labels[13] == "" and runs.weights[13] == 0
    assert runs.labels[12:15] == ("mens-14", "", "womens-5")
    assert sum(runs.weights) == pytest.approx(1)
    assert len(runs.labels) == len(runs.weights) == 13 + 1 + 12
    assert runs.places("womens") == range(14, 26)
    with pytest.raises(ValueError, match="no kids"):
        runs.places("kids")


def test_a_style_has_the_sizes_of_one_run() -> None:
    shop, runs = a_shop("mens", "womens", "kids")
    labels = runs.labels
    whole = []
    for number in range(2000):
        sizes = [labels[place] for place in comes_in(42, shop.store_id, runs, number)]
        assert len({size.split("-")[0] for size in sizes}) == 1
        whole.append(not any(".5" in size for size in sizes))
    assert mean(whole) == pytest.approx(WHOLE_ONLY, abs=0.03)


def test_the_first_styles_leave_no_run_and_no_size_without_a_shoe() -> None:
    for shop in SHOPS:
        runs = size_runs(42, shop)
        kinds = len({run.name.removesuffix(WIDE) for run in runs.runs})
        there = {n for style in range(kinds) for n in comes_in(42, shop.store_id, runs, style)}
        assert there == {n for n, label in enumerate(runs.labels) if label}


def test_styles_fall_on_the_runs_as_the_trade_does() -> None:
    shop, runs = a_shop("mens", "womens")
    mens = runs.places("mens")
    share = mean(comes_in(42, shop.store_id, runs, n)[0] in mens for n in range(2, 4000))
    assert share == pytest.approx(runs.trade[0], abs=0.03)


def test_a_wide_style_comes_in_the_usual_width_too() -> None:
    shop, runs = a_shop("mens", "womens", "mens-wide", "womens-wide")
    wide = 0
    for number in range(2, 3000):
        labels = [runs.labels[place] for place in comes_in(42, shop.store_id, runs, number)]
        usual = {label for label in labels if not label.endswith(WIDE)}
        assert usual
        if others := {label.removesuffix(WIDE) for label in labels if label.endswith(WIDE)}:
            assert others == usual
            wide += 1
    assert wide / 2998 == pytest.approx(runs.wide_styles, abs=0.04)


def test_the_owner_is_a_little_wrong_and_knows_what_they_sell() -> None:
    off, wrong = [], []
    for shop in SHOPS[:200]:
        runs = size_runs(42, shop)
        guess = owners_guess(42, shop.store_id, runs)
        assert sum(guess) == pytest.approx(1)
        for run, share in zip(runs.runs, runs.trade, strict=True):
            assert sum(guess[place] for place in runs.places(run.name)) == pytest.approx(share)
        assert all((a > 0) == (b > 0) for a, b in zip(guess, runs.weights, strict=True))
        off.append(sum(abs(a - b) for a, b in zip(guess, runs.weights, strict=True)) / 2)
        for run in runs.runs:
            thought = [guess[place] for place in runs.places(run.name)]
            wrong.append(thought.index(max(thought)) - run.wanted.index(max(run.wanted)))
    assert 0.03 < mean(off) < 0.3
    assert min(wrong) < 0 < max(wrong)
    assert mean(wrong) == pytest.approx(0, abs=0.25)


def test_the_best_sizes_are_always_there() -> None:
    assert always_there("apparel", [0.1, 0.2, 0.4, 0.2, 0.1]) == [True] * 5
    shoes = [place / 100 for place in range(1, 14)]
    assert always_there("footwear", shoes) == [False] * 6 + [True] * 7


def test_a_place_in_its_own_run() -> None:
    weights = (0.2, 0.3, 0.0, 0.1, 0.3, 0.1)
    assert [in_its_run(weights, place) for place in (0, 1, 3, 5)] == [
        (0, 2),
        (1, 2),
        (0, 3),
        (2, 3),
    ]
    assert in_its_run((0.5, 0.5), 1) == (1, 2)
    for place in (2, 6, -1):
        with pytest.raises(ValueError, match="no such size"):
            in_its_run(weights, place)


def test_a_men_s_shoe_has_no_women_s_size_beside_it() -> None:
    shop, runs = a_shop("mens", "womens", "mens-wide", "womens-wide")
    rows = catalog(42, with_size_runs(42, shop), FIRST, own_sizes=True, **OPENING)
    for name, beside in sizes_beside(rows).items():
        own = name.rpartition("/")[2]
        for other in (beside.below, beside.above):
            if other:
                size = other.rpartition("/")[2]
                assert size.split("-")[0] == own.split("-")[0]
                assert size.endswith(WIDE) == own.endswith(WIDE)


@pytest.mark.parametrize("number", range(8))
def test_a_shop_opens_with_as_much_as_without_the_runs(number: int) -> None:
    shop = SHOPS[number]
    before = catalog(42, shop, FIRST, **OPENING)
    after = catalog(42, with_size_runs(42, shop), FIRST, own_sizes=True, **OPENING)

    def pairs(rows: tuple) -> int:
        return sum(row.opening_units for row in rows)

    assert pairs(after) == pytest.approx(pairs(before), rel=0.25)
    assert len({row.variant_id for row in after}) == len(after)
    assert all(row.size and "/" not in row.size for row in after)


def test_the_cut_of_a_style_goes_by_its_own_run() -> None:
    shop, _ = a_shop("mens", "womens")
    rows = catalog(42, with_size_runs(42, shop), FIRST, own_sizes=True, **OPENING)
    row = next(row for row in rows if row.size == "womens-5")
    assert size_lean(42, row, 12, 0) == size_lean(42, replace(row, size_index=0), 12)


def test_shoppers_lean_by_the_run_and_not_by_the_whole_list() -> None:
    shop, runs = a_shop("mens", "womens")
    shop = with_size_runs(42, shop)
    rows = catalog(42, shop, FIRST, own_sizes=True, **OPENING)
    about = 42, shop, FIRST, rows, preferences(42, shop)
    plain = prepare(*about, habits=replace(USUAL, size_lean=0.0))
    leaning = prepare(*about, habits=replace(USUAL, size_lean=0.5))
    wanted = {
        name: (score, dict(leaning.menus[place].wanted())[name])
        for place, menu in enumerate(plain.menus)
        for name, score in menu.wanted()
    }
    seen = 0
    for row in rows:
        if row.launch <= FIRST and row.size.startswith("womens"):
            before, after = wanted[row.variant_id]
            place = row.size_index - runs.places("womens").start
            assert log(after / before) == pytest.approx(0.5 * size_lean(42, row, 12, place))
            seen += 1
    assert seen


def test_the_catalog_wants_the_shop_with_its_runs() -> None:
    with pytest.raises(ValueError, match="size count mismatch"):
        catalog(42, SHOPS[0], FIRST, own_sizes=True, **OPENING)
    with pytest.raises(ValueError, match="own_sizes must be"):
        catalog(42, SHOPS[0], FIRST, own_sizes=1, **OPENING)


def test_impossible_runs_are_refused() -> None:
    run = SizeRun("mens", ("9", "10"), (0.5, 0.5))
    for wrong in ({"wanted": (0.5, 0.6)}, {"wanted": (1.0, 0.0)}, {"sizes": ("9", "9")}):
        with pytest.raises(ValueError, match="impossible run"):
            replace(run, **wrong)
    for runs, trade in (((), ()), ((run, run), (0.5, 0.5)), ((run,), (0.9,))):
        with pytest.raises(ValueError, match="impossible runs"):
            SizeRuns(runs, trade)


def test_the_next_size_of_a_whole_size_shoe_is_a_whole_size_away() -> None:
    whole = {0: "mens-7", 2: "mens-8", 4: "mens-9", 11: "mens-13", 12: "mens-14"}
    wide = {14: "mens-7-wide", 16: "mens-8-wide"}
    next_to = sizes_next_to(whole | wide)
    assert next_to[2] == (0, 4)
    assert next_to[0] == (None, 2)
    assert next_to[4] == (2, None)
    assert next_to[11] == (None, 12)
    assert next_to[12] == (11, None)  # and no wide 7
    assert next_to[14] == (None, 16)
    halves = {0: "mens-7", 1: "mens-7.5", 3: "mens-8.5", 5: "mens-9.5"}
    assert sizes_next_to(halves) == {0: (None, 1), 1: (0, None), 3: (None, None), 5: (None, None)}
    # As it was, a size that is left out stays left out.
    assert sizes_next_to({0: "6", 2: "8", 3: "9"}) == {0: (None, None), 2: (None, 3), 3: (2, None)}
    assert sizes_next_to({0: "mens-S", 2: "mens-L"}) == {0: (None, None), 2: (None, None)}


def test_shoppers_and_tills_know_the_next_size_of_every_shoe() -> None:
    shop, _ = a_shop("mens", "womens")
    shop = with_size_runs(42, shop)
    rows = {row.variant_id: row for row in catalog(42, shop, FIRST, own_sizes=True, **OPENING)}
    beside, alike = sizes_beside(list(rows.values())), all_alike(list(rows.values()))
    halves = {row.style_id for row in rows.values() if ".5" in row.size}
    alone = []
    for name, row in rows.items():
        found = {other for other in (beside[name].below, beside[name].above) if other}
        assert set(alike[name].beside) == found
        if row.style_id not in halves:
            alone.append(not found)
        for other in found:
            assert rows[other].size.split("-")[0] == row.size.split("-")[0]
    # The shop leaves out a size here and there, so a few have none beside them.
    assert len(alone) > 100 and mean(alone) < 0.15


def test_more_people_take_half_a_size_than_a_whole_one() -> None:
    shops = SHOES
    whole = [next_size(42, shop) for shop in shops]
    half = [next_size(42, shop, half_sizes=True) for shop in shops]
    assert all(a.takes_it < b.takes_it and a.up == b.up for a, b in zip(whole, half, strict=True))
