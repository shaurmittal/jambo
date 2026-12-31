"""A shop that can run out of room, with tight_space (ml/docs/world/TIGHT-SPACE.md).

The world has the draws (world/tight_space.py). These tests hold the runtime to its part: nothing
changes in a shop that has room, what is there and not found is told apart from what is not there,
the pair stays where it is, and the room does not grow with the stock that a shop is given.
"""

from collections import Counter
from dataclasses import dataclass, field, replace
from datetime import UTC, date, datetime
from functools import lru_cache
from pathlib import Path

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.interfaces import Request
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.inventory.checkout import checkout
from jambo_ml.simulate.inventory.ledger import Inventory
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, run_to_disk

SEED = 42
MONDAY = date(2026, 1, 5)
DAYS = 45
TIGHT = replace(EVERYTHING, tight_space=True)
TRIPLED = replace(TIGHT, stock_multiplier=3.0)
HAS_ROOM = 0  # opens far below its room, and stays there with three times the stock
CRAMPED = (5, 10)  # over from the first day with three times the stock


@lru_cache(maxsize=64)
def lived(index: int, options: WorldOptions) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, DAYS, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def room_of(index: int, options: WorldOptions, days: int = 30) -> dict[str, float]:
    return world_store(SEED, index, MONDAY, days, options).source["resolved"]["tight_space"]


def test_it_is_off_by_default_and_then_whatever_is_there_is_found() -> None:
    assert WorldOptions().tight_space is False
    assert EVERYTHING.tight_space is False
    scenario = world_store(SEED, CRAMPED[0], MONDAY, 30, replace(TRIPLED, tight_space=False))
    assert scenario.stockroom is None
    assert "tight_space" not in scenario.source["resolved"]
    assert lived(CRAMPED[0], replace(TRIPLED, tight_space=False)).hidden.not_found == ()


@pytest.mark.parametrize("index", (HAS_ROOM, *CRAMPED))
def test_a_shop_that_has_room_is_the_same_with_the_setting(index: int) -> None:
    off, on = lived(index, EVERYTHING), lived(index, TIGHT)
    held = Counter[date]()
    for row in on.hidden.balances:
        held[row.day] += row.physical_units
    assert max(held.values()) <= room_of(index, TIGHT)["comfortable_units"]
    assert on.observed == off.observed
    assert on.hidden == off.hidden


def test_three_times_the_stock_is_no_problem_where_there_is_room_for_it() -> None:
    on = lived(HAS_ROOM, TRIPLED)
    assert on.hidden.not_found == ()
    assert on.observed == lived(HAS_ROOM, replace(TRIPLED, tight_space=False)).observed


@pytest.mark.parametrize("index", (HAS_ROOM, *CRAMPED))
def test_the_room_grows_neither_with_the_stock_nor_with_the_run(index: int) -> None:
    has = room_of(index, TIGHT)
    assert has == room_of(index, TRIPLED) == room_of(index, TIGHT, days=90)
    assert has["comfortable_units"] == round(has["planned_units"] * has["headroom"])


@pytest.mark.parametrize("index", CRAMPED)
def test_a_shop_far_over_its_room_loses_sales_of_what_it_has(index: int) -> None:
    result = lived(index, TRIPLED)
    room = room_of(index, TRIPLED)
    outcome = {row.event_id: row for row in result.hidden.outcomes}
    assert result.hidden.not_found
    for row in result.hidden.not_found:
        said = outcome[row.event_id]
        # They would have taken it, it was there, and they did not leave with it.
        assert row.variant_id in (said.first_choice, *said.alternatives)
        assert row.variant_id != said.fulfilled_variant
        assert row.units_there >= 1 and row.units_in_shop > room["comfortable_units"]
    # Never the same size twice for one request.
    pairs = [(row.event_id, row.variant_id) for row in result.hidden.not_found]
    assert len(set(pairs)) == len(pairs)
    # Some took something else, and some left with nothing.
    ended = {outcome[row.event_id].fulfilled_variant is None for row in result.hidden.not_found}
    assert ended == {True, False}
    # Of all that was there and asked for, no larger share than the shop's worst.
    sold = sum(row.fulfilled_variant is not None for row in outcome.values())
    share = len(pairs) / (len(pairs) + sold)
    assert share == pytest.approx(room["at_worst"], rel=0.5)
    # Nothing left the shelf for it.
    assert reconcile(result.observed, result.hidden) == ()


@pytest.mark.parametrize("index", CRAMPED)
def test_the_shoppers_of_the_first_day_differ_only_by_what_was_not_found(index: int) -> None:
    """Later days hear of the first one: who was let down comes again or stays away."""
    off = lived(index, replace(TRIPLED, tight_space=False)).hidden.outcomes
    on = lived(index, TRIPLED).hidden
    until = min(row.at for row in on.not_found)
    before = [row for row in on.outcomes if row.at < until]
    assert before == [row for row in off if row.at < until]


def test_the_same_request_meets_the_same_luck() -> None:
    options = {
        times: world_store(SEED, 5, MONDAY, 30, replace(TIGHT, stock_multiplier=times)).stockroom
        for times in (1.0, 3.0)
    }
    asks = [(f"ask-{n}", f"size-{n % 7}") for n in range(300)]
    answers = [[one.finds(*ask, 20_000) for ask in asks] for one in options.values()]
    assert answers[0] == answers[1]
    assert not all(answers[0])
    again = lived(5, TRIPLED).hidden.not_found
    scenario = world_store(SEED, 5, MONDAY, DAYS, TRIPLED)
    result = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    assert result.hidden.not_found == again


def test_the_owner_hears_no_more_than_that_somebody_left_without_it() -> None:
    """Nothing in the records says that a pair was there: it is in no observed table."""
    result = lived(5, TRIPLED)
    for table in ("sales", "snapshots", "adjustments", "stores", "store_days"):
        rows = getattr(result.observed, table)
        assert not rows or not {"units_there", "units_in_shop"} & set(vars(rows[0]))


# --- By hand ---


@dataclass
class WrittenStockroom:
    """It does not find what is named here, and notes what it is asked."""

    lost: set[tuple[str, str]]
    heard: list[tuple[str, str, int]] = field(default_factory=list)

    def finds(self, request_id: str, variant_id: str, units: int) -> bool:
        self.heard.append((request_id, variant_id, units))
        return (request_id, variant_id) not in self.lost


def test_checkout_passes_over_what_is_not_found_and_leaves_it_there() -> None:
    wants = Request("r1", datetime(2026, 1, 5, 18, tzinfo=UTC), "8", ("9",))
    stock = Inventory({"8": 1, "9": 1})
    assert checkout(wants, stock, is_found=lambda name: name != "8") == "9"
    assert stock.shelf == {"8": 1, "9": 0}
    # The 9 is gone now, and nobody looks for what is not there.
    asked: list[str] = []

    def never(name: str) -> bool:
        asked.append(name)
        return False

    assert checkout(replace(wants, request_id="r2"), stock, is_found=never) is None
    assert asked == ["8"] and stock.shelf == {"8": 1, "9": 0}


def test_the_shop_is_counted_once_a_day_after_the_boxes() -> None:
    written = WrittenStockroom(set())
    scenario = replace(world_store(SEED, 5, MONDAY, 14, TIGHT), stockroom=written)
    result = run_batch(run_id="r", seed=SEED, scenarios=[scenario], code_revision="test")
    day_of = {row.event_id: row.at.date() for row in result.hidden.outcomes}
    counted: dict[date, set[int]] = {}
    for request_id, _, units in written.heard:
        counted.setdefault(day_of[request_id], set()).add(units)
    # A day of the store can end after midnight in UTC, so a date can have two counts there.
    assert len({units for each in counted.values() for units in each}) <= 14
    opening = sum(scenario.opening_units.values())
    assert min(counted) == MONDAY and opening in counted[MONDAY]


def test_the_table_has_a_file_only_with_a_row_and_the_report_has_its_own_reason(
    tmp_path: Path,
) -> None:
    for name, options, there in (("room", TIGHT, False), ("full", TRIPLED, True)):
        folder = run_to_disk(
            run_id="r",
            seed=SEED,
            scenarios=[world_store(SEED, 5, MONDAY, 28, options)],
            root=tmp_path / name,
        )
        hidden = read_hidden(folder)
        assert bool(hidden.not_found) is there
        assert bool(list(folder.rglob("*not_found*"))) is there
        measured = measure_run(folder).hidden
        reasons = {row.reason: row.unmet_first_choices for row in measured.unmet_reasons}
        first = {row.event_id: row.first_choice for row in hidden.outcomes}
        missed = [row for row in hidden.not_found if row.variant_id == first[row.event_id]]
        assert ("there_but_not_found" in reasons) is there
        # One person who asks again is one missed wish, so the report can have fewer.
        assert reasons.get("there_but_not_found", 0) <= len(missed)
        assert sum(reasons.values()) == measured.unmet_first_choices
