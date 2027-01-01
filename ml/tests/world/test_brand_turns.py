"""Brands that get worse or better for good (world/brand_turns.py)."""

from datetime import date
from statistics import mean

import pytest

from jambo_ml.simulate.world.brand_turns import (
    FOR_THE_WORSE,
    IN_A_YEAR,
    TIMES,
    Turn,
    as_it_is_now,
    turns,
)
from jambo_ml.simulate.world.supplier_habits import supplier_habits
from jambo_ml.simulate.world.supplier_kinds import SupplierKind, supplier_kind

FIRST, LAST = date(2026, 1, 5), date(2028, 1, 2)
NAMES = [f"supplier-{n}" for n in range(3000)]


def kind_of(name: str) -> SupplierKind:
    return supplier_kind(1, name, supplier_habits(1, name))


def one_that(worse: bool) -> tuple[str, Turn]:
    for name in NAMES:
        found = turns(1, name, FIRST, LAST)
        if len(found) == 1 and (found[0].times > 1) == worse:
            return name, found[0]
    raise AssertionError("no such brand")


def test_a_fifth_of_the_brands_turn_in_a_year_and_most_for_the_worse() -> None:
    year = [turns(1, name, date(2026, 12, 31), date(2027, 12, 31)) for name in NAMES]
    assert mean(len(found) for found in year) == pytest.approx(IN_A_YEAR, abs=0.025)
    times = [turn.times for found in year for turn in found]
    assert mean(t > 1 for t in times) == pytest.approx(FOR_THE_WORSE, abs=0.06)
    assert all(TIMES[0] <= max(t, 1 / t) <= TIMES[1] for t in times)
    assert len({turn.day.month for found in year for turn in found}) == 12


def test_a_longer_run_has_the_same_turns_and_then_more() -> None:
    for name in NAMES[:300]:
        long = turns(1, name, FIRST, LAST)
        middle = date(2026, 9, 1)
        assert turns(1, name, FIRST, middle) == tuple(t for t in long if t.day <= middle)


def test_what_was_before_the_run_is_not_told() -> None:
    name, turn = one_that(worse=True)
    assert turns(1, name, turn.day, LAST) == ()
    assert as_it_is_now(kind_of(name), 1, name, turn.day, LAST) == kind_of(name)


def test_nothing_moves_before_the_day_and_it_lasts_from_then_on() -> None:
    name, turn = one_that(worse=True)
    kind = kind_of(name)
    eve = date.fromordinal(turn.day.toordinal() - 1)
    assert as_it_is_now(kind, 1, name, FIRST, eve) is kind
    after = as_it_is_now(kind, 1, name, FIRST, turn.day)
    assert after != kind and after == as_it_is_now(kind, 1, name, FIRST, LAST)


@pytest.mark.parametrize("worse", [True, False])
def test_late_short_and_never_go_together(worse: bool) -> None:
    name, _ = one_that(worse)
    before, after = kind_of(name), as_it_is_now(kind_of(name), 1, name, FIRST, LAST)
    for part in ("late_probability", "trouble_probability", "cancel_probability"):
        old, new = getattr(before.habits, part), getattr(after.habits, part)
        assert (new > old) == worse and 0 < new < 1
    assert before.short_boxes is None or (after.short_boxes > before.short_boxes) == worse


def test_nothing_else_of_a_brand_moves() -> None:
    name, _ = one_that(worse=True)
    before, after = kind_of(name), as_it_is_now(kind_of(name), 1, name, FIRST, LAST)
    assert before.kind == after.kind
    moved = {
        part
        for part in before.habits.__slots__
        if getattr(before.habits, part) != getattr(after.habits, part)
    }
    assert moved == {"late_probability", "trouble_probability", "cancel_probability"}


def test_the_odds_go_by_the_turn() -> None:
    name, turn = one_that(worse=False)
    before, after = kind_of(name), as_it_is_now(kind_of(name), 1, name, FIRST, LAST)
    old, new = before.habits.trouble_probability, after.habits.trouble_probability
    assert new / (1 - new) == pytest.approx(turn.times * old / (1 - old))


def test_two_turns_add_up() -> None:
    name = next(n for n in NAMES if len(turns(1, n, FIRST, LAST)) == 2)
    first, second = turns(1, name, FIRST, LAST)
    old = kind_of(name).habits.trouble_probability
    new = as_it_is_now(kind_of(name), 1, name, FIRST, LAST).habits.trouble_probability
    assert new / (1 - new) == pytest.approx(first.times * second.times * old / (1 - old))


def test_every_brand_stays_possible() -> None:
    for name in NAMES[:800]:
        as_it_is_now(kind_of(name), 1, name, FIRST, date(2036, 1, 1))


@pytest.mark.parametrize("times", [0, -1.0, float("nan"), float("inf"), True])
def test_an_impossible_turn_is_refused(times: object) -> None:
    with pytest.raises(ValueError):
        Turn(FIRST, times)
    with pytest.raises(ValueError):
        turns(1, " ", FIRST, LAST)
