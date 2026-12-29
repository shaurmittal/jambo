"""Missed first wishes, apart by the kind of shoe and the part of its season."""

from datetime import date, timedelta

import polars as pl
import pytest

from jambo_ml.simulate.realism.misses_apart import (
    KINDS,
    agrees,
    count,
    kind_on,
    opening_until,
    table,
)
from jambo_ml.simulate.world.core_styles import StyleSeasons, core_rule

BEGINS = date(2026, 3, 1)


def test_the_part_of_a_season_a_wish_falls_into() -> None:
    def on(day: int) -> str:
        return kind_on(BEGINS, 90, BEGINS + timedelta(days=day))

    assert on(0) == on(59) == "seasonal, main weeks"
    assert on(60) == on(89) == "seasonal, last third"
    assert on(-1) == on(90) == "seasonal, out of season"
    # The next year's season is one too.
    assert on(365) == "seasonal, main weeks"
    # Evergreen shoes have no season that anybody waits for.
    assert kind_on(None, 90, BEGINS) == "evergreen"


def test_every_wish_is_counted_once_and_by_its_own_kind() -> None:
    wishes = pl.DataFrame(
        [
            ("a", "boot", BEGINS, "boot"),  # got it
            ("a", "boot", BEGINS, "shoe"),  # took something else
            ("a", "boot", BEGINS + timedelta(days=80), None),  # left with nothing
            ("a", "shoe", BEGINS, None),
            ("a", "shoe", BEGINS, "shoe"),
            ("b", "boot", BEGINS, None),  # evergreen in the other store
        ],
        schema=["store_id", "wanted", "day", "fulfilled_variant"],
        orient="row",
    )
    shoes = pl.DataFrame(
        [("a", "boot", BEGINS, 90), ("a", "shoe", None, 90), ("b", "boot", None, 100)],
        schema={"store_id": str, "wanted": str, "begins": pl.Date, "length": pl.Int64},
        orient="row",
    )
    found = {row[:2]: row[2:] for row in count(wishes, shoes).rows()}
    assert found == {
        ("a", "evergreen"): (2, 1, 1),
        ("a", "seasonal, main weeks"): (2, 1, 0),
        ("a", "seasonal, last third"): (1, 1, 1),
        ("b", "evergreen"): (1, 1, 1),
    }


def test_a_wish_for_an_unknown_shoe_is_an_error() -> None:
    wishes = pl.DataFrame(
        [("a", "boot", BEGINS, None)],
        schema={"store_id": str, "wanted": str, "day": pl.Date, "fulfilled_variant": str},
        orient="row",
    )
    shoes = pl.DataFrame(
        schema={"store_id": str, "wanted": str, "begins": pl.Date, "length": pl.Int64}
    )
    with pytest.raises(ValueError, match="1 wishes"):
        count(wishes, shoes)


def test_the_table_has_every_kind_and_the_sum() -> None:
    counted = pl.DataFrame(
        [("a", "evergreen", 10, 6, 3), ("b", "evergreen", 10, 2, 1)],
        schema=["store_id", "kind", "asked", "missed", "nothing"],
        orient="row",
    )
    lines = table(counted).splitlines()
    assert len(lines) == 2 + len(KINDS) + 1
    assert "| evergreen | 100% | 40% | 40% | 20% | 1 of 2 |" in lines
    assert "| seasonal, last third | 0% | - | - | - | 0 of 0 |" in lines
    assert lines[-1].startswith("| all first wishes | 100% | 40% |")


def test_the_manifest_may_only_have_more_styles_that_never_came() -> None:
    rule = core_rule(42, "store-0")
    seasons = StyleSeasons(rule, frozenset("ab"), frozenset("a"), {})
    recorded = {"core": 2, "called_core": 1, "seasonal": 3, "season_days": rule.season_days}
    assert agrees(seasons, recorded, 5)
    # Two styles were planned for after the run, and one of them is evergreen.
    assert agrees(seasons, recorded | {"core": 3, "seasonal": 4}, 5)
    # Nothing was planned, so there is no third evergreen style.
    assert not agrees(seasons, recorded | {"core": 3, "seasonal": 2}, 5)
    assert not agrees(seasons, recorded | {"core": 1, "seasonal": 4}, 5)
    assert not agrees(seasons, recorded | {"called_core": 2}, 5)
    assert not agrees(seasons, recorded | {"season_days": rule.season_days + 1}, 5)


def test_the_opening_range_ends_on_the_first_day_with_a_steady_start() -> None:
    def store(**options: bool) -> dict:
        return {"first_day": "2026-01-05", "source": {"options": options}}

    assert opening_until(store()) == date(2026, 3, 6)
    assert opening_until(store(steady_start=False)) == date(2026, 3, 6)
    # Then everything is there on day one, and what launches later is a collection.
    assert opening_until(store(steady_start=True)) == date(2026, 1, 5)
