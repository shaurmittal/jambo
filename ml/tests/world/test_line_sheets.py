"""More shoes are shown than taken, and the owner picks (world/line_sheets.py)."""

from dataclasses import replace
from datetime import date
from math import log
from statistics import mean

import pytest

from jambo_ml.simulate.world.business import Store, business
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.catalog_habits import USUAL, believed_appeal
from jambo_ml.simulate.world.lifecycle import lifecycle
from jambo_ml.simulate.world.line_sheets import (
    FOR_EACH_PLACE,
    LineSheets,
    line_sheets,
    names_for,
    place_of,
    taken,
)

START = date(2026, 1, 5)
THREE = LineSheets(3)


def shop(index: int = 1) -> Store:
    return business(42, index)


def ranged(sheets: LineSheets | None, *, eye: float = 0.6, index: int = 1, **told: object):  # noqa: ANN201
    told = {"days": 400, "collections": True} | told
    habits = replace(USUAL, eye=eye)
    return catalog(42, shop(index), START, 20, habits=habits, sheets=sheets, **told)


def appeal(row: Variant) -> float:
    return log(lifecycle(42, row.store_id, row.style_id, row.color).appeal)


def test_shops_have_two_to_four_to_choose_from_and_keep_it() -> None:
    found = {line_sheets(1, f"shop-{n}").each for n in range(200)}
    assert found == set(range(FOR_EACH_PLACE[0], FOR_EACH_PLACE[1] + 1))
    assert line_sheets(1, "shop-1") == line_sheets(1, "shop-1")
    with pytest.raises(ValueError):
        line_sheets(1, " ")


def test_each_shoe_has_a_name_and_a_place() -> None:
    assert names_for(THREE, 12) == ("style-12", "style-12b", "style-12c")
    assert {place_of(name) for name in names_for(THREE, 12)} == {12}
    for wrong in ("style-", "shoe-1", "style-b"):
        with pytest.raises(ValueError):
            place_of(wrong)


def test_the_owner_takes_what_they_believe_in_unless_told_otherwise() -> None:
    believed = {"style-1": 0.5, "style-1b": 2.0, "style-1c": 1.0}
    assert taken(believed) == "style-1b"
    assert taken(believed, ("style-9", "style-1c")) == "style-1c"
    with pytest.raises(ValueError, match="only one"):
        taken(believed, ("style-1", "style-1c"))
    with pytest.raises(ValueError, match="nothing"):
        taken({})


def test_without_it_the_range_is_the_one_it_was() -> None:
    assert ranged(None) == ranged(LineSheets(1))
    passed: list[Variant] = []
    ranged(None, passed=passed)
    assert passed == []


def test_one_shoe_is_taken_for_every_place_and_the_others_are_passed_over() -> None:
    passed: list[Variant] = []
    rows = ranged(THREE, passed=passed)
    places = [place_of(name) for name in {row.style_id for row in rows}]
    assert sorted(places) == list(range(len(places)))
    left = {row.style_id for row in passed}
    later = [place for place in places if place >= 20]
    assert later and len(left) == 2 * len(later)
    assert not left & {row.style_id for row in rows}
    assert all(row.launch > START and not row.opening_units for row in passed)


def test_the_shoes_for_one_place_are_different_shoes() -> None:
    passed: list[Variant] = []
    ranged(THREE, passed=passed)
    shown: dict[int, dict[str, int]] = {}
    for row in passed:
        shown.setdefault(place_of(row.style_id), {})[row.style_id] = row.cost_cents
    assert all(len(set(costs.values())) == 2 for costs in shown.values())


def test_a_shoe_is_the_same_whoever_takes_it() -> None:
    passed: list[Variant] = []
    ranged(THREE, passed=passed)
    other = passed[0].style_id
    now_passed: list[Variant] = []
    rows = ranged(THREE, passed=now_passed, instead=(other,))
    was = [row for row in passed if row.style_id == other]
    assert [row for row in rows if row.style_id == other] == was
    # Only that place moves.
    rest = {row for row in ranged(THREE) if place_of(row.style_id) != place_of(other)}
    assert {row for row in rows if place_of(row.style_id) != place_of(other)} == rest


def test_what_nobody_shows_is_refused() -> None:
    for wrong in ("style-3b", "style-900", "style-25z"):  # 3 is of the opening range
        with pytest.raises(ValueError, match="none of the collections"):
            ranged(THREE, instead=(wrong,))


def test_a_longer_run_picks_the_same() -> None:
    long = [row for row in ranged(THREE, days=800)]
    assert set(ranged(THREE)) <= set(long)


def test_an_owner_goes_by_belief_and_a_good_eye_finds_better_shoes() -> None:
    def liked(eye: float) -> float:
        return mean(
            appeal(row) for index in range(12) for row in ranged(THREE, eye=eye, index=index)
        )

    blind, good = liked(0.0), liked(0.9)
    assert abs(blind) < 0.25 and good > blind + 0.4
    passed: list[Variant] = []
    rows = ranged(THREE, passed=passed)

    def believed(rows: list[Variant], name: str) -> float:
        row = next(row for row in rows if row.style_id == name)
        return believed_appeal(42, row.store_id, name, row.color, 0.6)

    mine = {place_of(row.style_id): believed(rows, row.style_id) for row in rows}
    for name in {row.style_id for row in passed}:
        assert believed(passed, name) <= mine[place_of(name)]


def test_what_was_there_was_picked_as_well_as_what_is_new() -> None:
    """Otherwise every shop would get better with the years, only because somebody chooses."""
    old, new = [], []
    for index in range(40):
        for row in ranged(THREE, eye=0.9, index=index):
            (old if place_of(row.style_id) < 20 else new).append(appeal(row))
    assert mean(old) > 0.4 and abs(mean(old) - mean(new)) < 0.15


def test_it_makes_no_range_deeper_or_wider() -> None:
    """Who picks by all colours takes those with one of them, and has fewer shoes."""

    def colors(sheets: LineSheets | None) -> float:
        shops = [ranged(sheets, index=index) for index in range(40)]
        return mean(len({(row.style_id, row.color) for row in rows}) for rows in shops)

    assert colors(LineSheets(4)) == pytest.approx(colors(None), rel=0.05)


@pytest.mark.parametrize("each", [0, 27, 2.0, True])
def test_an_impossible_number_is_refused(each: object) -> None:
    with pytest.raises(ValueError):
        LineSheets(each)
