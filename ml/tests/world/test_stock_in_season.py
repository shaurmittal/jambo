"""What a shop opens with of what is out of season (ml/docs/world/NEW-OPENINGS.md)."""

from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import Variant, catalog, not_spent_cents, stock_in_season
from jambo_ml.simulate.world.core_styles import (
    StyleSeasons,
    core_rule,
    wanted_by_the_owner,
    wanted_now,
)

D = date(2026, 1, 5)
ROWS = catalog(42, business(42, 0), D, styles=12)
ITEMS = sorted({(row.style_id, row.color) for row in ROWS})
HALF = {item: 0.0 if n % 2 else 1.0 for n, item in enumerate(ITEMS)}


def units_of(rows: Sequence[Variant]) -> Counter[int]:
    units: Counter[int] = Counter()
    for row in rows:
        units[row.size_index] += row.opening_units
    return units


def after(units: int, wanted: Mapping[tuple[str, str], float]) -> tuple[Variant, ...]:
    return stock_in_season([replace(row, opening_units=units) for row in ROWS], wanted)


@pytest.mark.parametrize("units", [1, 7])
def test_what_is_not_wanted_at_all_opens_with_nothing(units: int) -> None:
    drawn = tuple(replace(row, opening_units=units) for row in ROWS)
    rows = stock_in_season(drawn, HALF)
    out = [row for row in drawn if HALF[row.style_id, row.color] == 0]
    assert out and len(out) < len(drawn)
    for row in rows:
        assert (row.opening_units == 0) == (HALF[row.style_id, row.color] == 0)
    # Nothing else gets its units. What they cost is still there.
    rest = [row for row in drawn if HALF[row.style_id, row.color]]
    assert units_of(rows) == units_of(rest)
    assert not_spent_cents(drawn, rows) == sum(units * row.cost_cents for row in out)


def test_a_shop_with_old_stock_has_spent_all_of_it() -> None:
    hardly = {item: likes or 0.001 for item, likes in HALF.items()}
    drawn = tuple(replace(row, opening_units=7) for row in ROWS)
    rows = stock_in_season(drawn, hardly)
    assert rows != drawn and units_of(rows) == units_of(drawn)
    assert not_spent_cents(drawn, rows) == 0


def test_what_is_hardly_wanted_keeps_one_of_each_size() -> None:
    hardly = {item: likes or 0.001 for item, likes in HALF.items()}
    rows = after(7, hardly)
    assert {row.opening_units for row in rows if HALF[row.style_id, row.color] == 0} == {1}
    # Where each size is there once, nothing is moved.
    assert after(1, hardly) == tuple(replace(row, opening_units=1) for row in ROWS)


def test_no_line_gets_a_first() -> None:
    empty = {row.variant_id for row in ROWS[::3]}
    rows = [replace(row, opening_units=0 if row.variant_id in empty else 5) for row in ROWS]
    now = stock_in_season(rows, HALF)
    assert all(row.opening_units == 0 for row in now if row.variant_id in empty)


def test_a_new_shop_wants_nothing_that_is_out_of_season() -> None:
    rule = core_rule(42, "store-1")
    begins = {
        ("on", "a"): D - timedelta(20),
        ("soon", "a"): D + timedelta(10),
        ("just over", "a"): D - timedelta(rule.season_days + 5),
        ("far", "a"): D + timedelta(60),
        ("core", "a"): D + timedelta(60),
    }
    seasons = StyleSeasons(rule, frozenset(), frozenset({"core"}), begins)
    old = wanted_by_the_owner(seasons, D)
    new = wanted_by_the_owner(seasons, D, just_opened=True)
    assert old["far", "a"] == pytest.approx(rule.wanted_after)
    assert new["far", "a"] == 0
    assert old["core", "a"] == new["core", "a"] == 1
    for item in (("on", "a"), ("soon", "a"), ("just over", "a")):
        assert new[item] == old[item] == wanted_now(rule, begins[item], D)
        assert new[item] > rule.wanted_after + 0.1
