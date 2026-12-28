"""Stores that lose customers for good (ml/docs/world/LASTING-LOSS.md)."""

import json
from dataclasses import fields, replace
from datetime import date, timedelta
from pathlib import Path

import pytest
from test_sim_world_collections import PROPOSED

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import run_batch, run_stores
from jambo_ml.simulate.storage.parquet import read_hidden, run_to_disk
from jambo_ml.simulate.world.lasting_loss import LastingLoss, lasting_loss

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
OFF = replace(PROPOSED, collections=True, lost_shoppers=True, buying=True)
ON = replace(OFF, lasting_loss=True)
SMALL = 14
HALF = LastingLoss(MONDAY + 20 * DAY, 0.5, 0, None)


def lived(options: WorldOptions, index: int = SMALL, days: int = 40) -> tuple:
    scenario = world_store(SEED, index, MONDAY, days, options)
    ((observed, hidden),) = run_stores(run_id="synthetic-v1-test", scenarios=[scenario])
    return scenario, observed, hidden


def test_a_store_that_draws_none_is_as_it_was() -> None:
    index = next(n for n in range(50) if lasting_loss(SEED, f"store-{n}", MONDAY) is None)
    (_, _, before), (scenario, _, after) = lived(OFF, index), lived(ON, index)
    assert scenario.source["resolved"]["lasting_loss"] is None
    assert before == after
    assert after.lasting_losses == ()


def test_fewer_people_come_from_that_day_on(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(assembly, "lasting_loss", lambda *_: HALF)
    # A busy store, so that luck does not hide it.
    (_, _, before), (scenario, observed, after) = lived(OFF, 7), lived(ON, 7)
    came, usual = ({row.day: row.visits for row in log.traffic} for log in (after, before))
    assert all(came[day] == usual[day] for day in came if day < HALF.begins)
    share = [sum(v for d, v in log.items() if d >= HALF.begins) for log in (came, usual)]
    assert 0.4 < share[0] / share[1] < 0.6
    (row,) = after.lasting_losses
    assert (row.day, row.share_lost, row.sets_in_days, row.ends_day) == (HALF.begins, 0.5, 0, None)
    said = scenario.source["resolved"]["lasting_loss"]
    assert said["begins"] == "2026-01-25"
    json.dumps(said)
    # Nothing that the store can see has a word of it.
    assert not any("loss" in table.name for table in fields(observed))


def test_a_loss_after_the_run_is_only_in_the_manifest(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(assembly, "lasting_loss", lambda *_: HALF)
    (_, _, before), (scenario, _, after) = lived(OFF, days=20), lived(ON, days=20)
    assert before == after
    assert scenario.source["resolved"]["lasting_loss"]["begins"] == "2026-01-25"


def test_the_hidden_table_is_saved_and_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(assembly, "lasting_loss", lambda *_: replace(HALF, ends=date(2026, 5, 1)))
    scenarios = [world_store(SEED, SMALL, MONDAY, 30, ON)]
    saved = run_to_disk(
        run_id="run-1", seed=SEED, scenarios=scenarios, root=tmp_path, code_revision="test"
    )
    assert read_hidden(saved) == run_batch(run_id="run-1", seed=SEED, scenarios=scenarios).hidden
    assert (saved / "hidden" / "synthetic_hidden_lasting_losses.parquet").is_file()
