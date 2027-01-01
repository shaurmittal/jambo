"""A shop that writes off what breaks, in a run (world/broken_pairs.py)."""

from collections import Counter
from dataclasses import replace
from datetime import date
from functools import lru_cache
from pathlib import Path

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.run import run_batch, run_stores
from jambo_ml.simulate.observations.hidden import HiddenLog
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_observed, write_run
from jambo_ml.simulate.world import broken_pairs
from jambo_ml.simulate.world.broken_pairs import WritesOff

MONDAY = date(2026, 1, 5)
DAYS = 120


@lru_cache(maxsize=8)
def ran(on: bool, index: int = 2, share: float | None = None) -> tuple[ObservedLog, HiddenLog]:
    with pytest.MonkeyPatch.context() as patch:
        if share is not None:
            patch.setattr(
                "jambo_ml.simulate.assembly.writes_off", lambda seed, store_id: WritesOff(share)
            )
        scenario = world_store(42, index, MONDAY, DAYS, replace(REBUILT, writes_off=on))
        ((observed, hidden),) = run_stores(run_id="broken", scenarios=[scenario])
    return observed, hidden


def test_it_needs_pairs_that_get_lost() -> None:
    with pytest.raises(ValueError, match="shrinkage"):
        WorldOptions(writes_off=True, shrinkage=False)


def test_who_writes_all_off_has_a_line_for_every_broken_pair_and_for_no_stolen_one() -> None:
    observed, hidden = ran(True, share=1.0)
    broke = Counter((row.at, row.variant_id) for row in hidden.losses if row.cause == "damage")
    stolen = {(row.at, row.variant_id) for row in hidden.losses if row.cause == "theft"}
    written = Counter((row.at, row.variant_id) for row in observed.write_offs)
    assert len(written) >= 8
    assert stolen
    assert not written - broke
    assert not stolen & set(written)
    # Only what the till said was not there has none.
    assert sum(written.values()) > 0.9 * sum(broke.values())
    assert {row.reason for row in observed.write_offs} == {broken_pairs.BROKEN}


def test_each_line_has_its_change_of_the_record_and_its_hidden_cause() -> None:
    observed, hidden = ran(True, share=1.0)
    changes = {row.event_id: row for row in observed.adjustments}
    causes = {row.observed_event_id: row.cause for row in hidden.adjustment_causes}
    for row in observed.write_offs:
        change = changes[row.adjustment_id]
        assert change.delta_units == -row.units < 0
        assert (change.variant_id, change.at, change.day) == (row.variant_id, row.at, row.day)
        assert row.available_at == change.available_at
        assert causes[row.adjustment_id] == "written off"
    assert list(causes.values()).count("written off") == len(observed.write_offs)
    assert [row.event_id for row in observed.write_offs[:2]] == ["write-off/1", "write-off/2"]


def test_the_record_never_goes_below_nothing_by_it() -> None:
    observed, hidden = ran(True, share=1.0)
    assert not reconcile(observed, hidden)
    assert all(row.recorded_units >= 0 for row in observed.snapshots) == all(
        row.recorded_units >= 0 for row in ran(False)[0].snapshots
    )


def test_without_it_and_in_a_shop_that_never_does_nothing_is_there() -> None:
    off, never = ran(False), ran(True, share=0.0)
    assert not off[0].write_offs
    # Such a shop lives the same life to the last row.
    assert off == never


def test_what_breaks_and_what_is_stolen_is_drawn_as_before() -> None:
    first = date(2026, 1, 20)
    lost = [
        [(row.at, row.variant_id, row.cause) for row in hidden.losses if row.day <= first]
        for _, hidden in (ran(False), ran(True, share=1.0))
    ]
    assert lost[0] and lost[0] == lost[1]


def test_which_ones_are_written_off_is_what_the_world_says() -> None:
    observed, hidden = ran(True, share=0.5)
    (shop,) = {row.store_id for row in observed.sales}
    broke = [row for row in hidden.losses if row.cause == "damage"]
    said = {
        (row.at, row.variant_id)
        for row in broke
        if broken_pairs.is_written_off(WritesOff(0.5), 42, shop, row.event_id, row.cause)
    }
    written = {(row.at, row.variant_id) for row in observed.write_offs}
    assert written and written <= said
    assert len(said) < len(broke)


def test_what_the_shop_drew_is_in_the_manifest() -> None:
    shops = [world_store(42, n, MONDAY, 7, replace(REBUILT, writes_off=True)) for n in range(4)]
    for shop in shops:
        drawn = broken_pairs.writes_off(42, shop.store.store_id).share
        assert shop.source["resolved"]["writes_off"] == {"share": drawn}
    assert (
        "writes_off"
        not in world_store(42, 0, MONDAY, 7, replace(REBUILT, writes_off=False)).source["resolved"]
    )


def test_a_run_with_them_is_saved_and_read(tmp_path: Path) -> None:
    options = replace(REBUILT, writes_off=True)
    scenario = world_store(42, 2, MONDAY, DAYS, options)
    result = run_batch(run_id="broken", seed=42, scenarios=[scenario], code_revision="test")
    assert result.observed.write_offs
    folder = write_run(result, tmp_path)
    assert read_observed(folder).write_offs == result.observed.write_offs
