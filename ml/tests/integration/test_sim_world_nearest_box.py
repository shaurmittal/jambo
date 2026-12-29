"""An owner who buys the nearest number of boxes (ml/docs/world/NEAREST-BOX.md).

The world has the rule (world/nearest_box.py, used by world/buying.py). These tests hold the
runtime to its part: every owner gets a share of their own for the box more, it is written down
where no store can read it, first buys get smaller and nobody else in the world notices, and with
the setting off nothing moves.
"""

import json
from dataclasses import replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import rows_of

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.nearest_box import ONE_MORE, one_more_share

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
LONG, SHORT = 200, 60
STORES = 6

# First buys that go by what the store sells, new shoes to buy, and some for a season.
OFF = WorldOptions(first_buys_by_sales=True, collections=True, core_styles=True, season_view=True)
ON = replace(OFF, nearest_box=True)
# What is left over is marked down, and a lower price makes more people ask. Without prices that go
# down two owners meet the very same people.
NO_OFFERS = {"markdowns": False, "campaigns": False}
ALL_BUT = replace(EVERYTHING, nearest_box=False)
ALL = replace(ALL_BUT, nearest_box=True)


def live(index: int, options: WorldOptions = ON, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=32)(live)


def ordered(result: RunResult) -> int:
    return sum(row.units for row in result.observed.purchase_orders)


# --- Switched off, or with nothing to work on ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().nearest_box is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD


@pytest.mark.parametrize(
    "options",
    [replace(OFF, buying=False), WorldOptions()],
    ids=["no owner", "first buys that do not go by sales"],
)
def test_where_no_buy_follows_the_sales_nothing_changes(options: WorldOptions) -> None:
    off, on = (live(0, one, SHORT) for one in (options, replace(options, nearest_box=True)))
    assert rows_of(off, "store-0") == rows_of(on, "store-0")


# --- Written down ---


@pytest.mark.parametrize("options", [OFF, ALL_BUT], ids=["alone", "with everything"])
def test_the_manifest_has_the_share_of_each_owner_and_nothing_else_moves(
    options: WorldOptions,
) -> None:
    shares = set()
    for index in range(20):
        off = world_store(SEED, index, MONDAY, 1, options)
        on = world_store(SEED, index, MONDAY, 1, replace(options, nearest_box=True))
        share = one_more_share(SEED, on.store.store_id)
        says = on.source["resolved"]
        assert says == off.source["resolved"] | {"nearest_box": {"one_more_share": share}}
        assert on.back_office.policy.nearest_box == share
        assert off.back_office.policy.nearest_box is None
        assert ONE_MORE[0] <= share <= ONE_MORE[1]
        shares.add(share)
    assert len(shares) == 20
    json.dumps(says)


# --- What the owner buys ---


def test_owners_order_less_and_meet_the_same_people() -> None:
    fewer = more = total = 0
    for index in range(STORES):
        off, on = (lived(index, replace(one, **NO_OFFERS)) for one in (OFF, ON))
        came = [
            [(row.day, row.visits, row.requests) for row in x.hidden.traffic] for x in (off, on)
        ]
        assert came[0] == came[1]
        asked = [
            [(row.event_id, row.at, row.first_choice) for row in one.hidden.outcomes]
            for one in (off, on)
        ]
        assert asked[0] == asked[1] and asked[0]
        fewer += ordered(on) < ordered(off)
        more += ordered(on) > ordered(off)
        total += ordered(on) - ordered(off)
    assert fewer > more and total < 0


def test_with_everything_it_changes_what_is_bought() -> None:
    assert any(ordered(lived(index, ALL)) != ordered(lived(index, ALL_BUT)) for index in range(3))


# --- It stays a world that adds up ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_stock_adds_up_and_a_shorter_run_is_the_start_of_a_longer_one(
    options: WorldOptions,
) -> None:
    last = MONDAY + (SHORT - 1) * DAY
    for index in range(3):
        whole = lived(index, options)
        assert reconcile(whole.observed, whole.hidden) == ()
        rows = [
            rows_of(one, f"store-{index}", last) for one in (lived(index, options, SHORT), whole)
        ]
        # A run can only say who came back for a markdown while it lasted.
        for one in rows:
            one["waiting_shoppers"] = [
                replace(row, came_back_day=None) for row in one["waiting_shoppers"]
            ]
        assert rows[0] == rows[1]


# --- What is hidden ---


def test_nothing_of_it_is_in_an_observed_row_an_export_or_a_feature(tmp_path: Path) -> None:
    run_dir = make_dataset(Settings(SEED, 2, SHORT, MONDAY, ALL), "saved", tmp_path / "run")
    exported = export_run(run_dir, tmp_path / "export")
    files = [*(run_dir / "observed").iterdir(), *(p for p in exported.rglob("*") if p.is_file())]
    assert files
    for path in files:
        if path.suffix == ".parquet":
            columns = pl.read_parquet_schema(path)
            assert not any(w in name for w in ("nearest", "one_more") for name in columns), path
        else:
            text = path.read_text(encoding="utf-8")
            assert "nearest_box" not in text and "one_more" not in text, path
    assert not any("nearest" in name or "one_more" in name for name in FEATURE_ALLOWLIST)


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_makes_the_same_files_twice(tmp_path: Path) -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--nearest-box"])
    assert on.settings.options == WorldOptions(nearest_box=True)
    assert on.run_id == f"{default_run_id(usual.settings)}-with-nearest-box"
    flags = ["--first-buys-by-sales", "--collections", "--nearest-box"]
    # --check-repeat makes the second one in a fresh Python.
    assert main([*SMALL_RUN, *flags, "--check-repeat", "--out", str(tmp_path)]) == 0
