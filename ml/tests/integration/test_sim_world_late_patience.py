"""Owners who cancel a late order, with late_patience (ml/docs/world/LATE-ORDERS.md).

Without it an owner waits for a late order for as long as it takes. With it two owners in three
cancel what is still missing some time after the promised day. The world says how long each one
waits and what that does to a supplier's plan. These tests hold the runtime to its part: what is
cancelled never comes and is never paid, and only the hidden layer says who cancelled.
"""

import json
from collections import Counter
from collections.abc import Mapping
from dataclasses import asdict, fields, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_level_shelves import ALL as WITH_LEVEL_SHELVES
from test_sim_world_quarter import rows_of

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.hidden import OwnerCancellation
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import (
    read_hidden,
    read_manifest,
    run_fingerprint,
    run_to_disk,
)
from jambo_ml.simulate.world.late_orders import late_patience

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
RULES = ("owner", "last_month", "weeks_of_stock")
FILE = "synthetic_hidden_owner_cancellations.parquet"

OFF = WorldOptions()
ON = WorldOptions(late_patience=True)
ALL_BUT = WITH_LEVEL_SHELVES
ALL = replace(ALL_BUT, late_patience=True, supplier_credit=True, lasting_loss=True)

# With seed 42: the owner of store 22 cancels, and the owner of store 3 never does.
CANCELS, WAITS = 22, 3
LONG = 200


def source(index: int, options: WorldOptions = ON) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, 1, options).source


@lru_cache(maxsize=16)
def lived(index: int, options: WorldOptions = ALL, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.late_patience is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    assert not (run_dir / "hidden" / FILE).exists()
    assert read_hidden(run_dir).owner_cancellations == ()


def test_without_an_owner_it_changes_nothing() -> None:
    nobody = replace(ALL_BUT, buying=False)
    off, on = (
        lived.__wrapped__(CANCELS, options, 100)
        for options in (nobody, replace(nobody, late_patience=True))
    )
    assert rows_of(on, "store-22", None) == rows_of(off, "store-22", None)
    says = source(CANCELS, replace(nobody, late_patience=True))["resolved"]
    assert says == source(CANCELS, nobody)["resolved"]


def test_an_owner_who_never_cancels_lives_as_before() -> None:
    assert late_patience(SEED, f"store-{WAITS}").days is None
    on, off = lived(WAITS), lived(WAITS, replace(ALL, late_patience=False))
    assert on.observed == off.observed
    assert on.hidden == off.hidden


# --- Written down ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_manifest_has_what_the_owner_drew(options: WorldOptions) -> None:
    never = 0
    for index in range(20):
        says = source(index, options)["resolved"]
        assert says["late_patience"] == asdict(late_patience(SEED, f"store-{index}"))
        never += says["late_patience"]["days"] is None
        without = source(index, replace(options, late_patience=False))["resolved"]
        assert says == without | {"late_patience": says["late_patience"]}
    assert 0 < never < 20
    json.dumps(says)


# --- What is cancelled ---


@pytest.mark.parametrize("rule", RULES)
def test_nothing_comes_after_the_last_day_the_owner_waits(rule: str) -> None:
    result = lived(CANCELS, replace(ALL, buying_rule=rule))
    waits = late_patience(SEED, f"store-{CANCELS}").days * DAY
    promised = {row.order_id: row.promised_day for row in result.observed.purchase_orders}
    assert result.observed.receipts
    for row in result.observed.receipts:
        assert row.day <= promised[row.order_id] + waits
    # Without it things come later than that, so the line above says something.
    off = lived(CANCELS, replace(ALL, buying_rule=rule, late_patience=False))
    promised = {row.order_id: row.promised_day for row in off.observed.purchase_orders}
    assert any(row.day > promised[row.order_id] + waits for row in off.observed.receipts)


def test_the_hidden_row_is_the_cancellation_the_records_show_on_that_day() -> None:
    result = lived(CANCELS)
    waits = late_patience(SEED, f"store-{CANCELS}").days * DAY
    orders = {row.order_id: row for row in result.observed.purchase_orders}
    shown = {row.delivery_id: row for row in result.observed.receipts}
    planned = {(row.order_id, row.delivery_id): row for row in result.hidden.delivery_plans}
    last = result.observed.cash[-1].day
    rows = result.hidden.owner_cancellations
    assert len({row.order_id for row in rows}) == len(rows)
    seen = 0
    for row in rows:
        order = orders[row.order_id]
        assert (row.day, row.at) == (order.day, order.at)
        assert row.cancels_day == order.promised_day + waits < row.supplier_day
        assert 0 <= row.supplier_units <= row.units <= order.units
        plan = planned[row.order_id, row.delivery_id]
        assert (plan.arrives_day, plan.units_to_receive) == (row.cancels_day, 0)
        assert plan.units_to_cancel == row.units
        if row.cancels_day <= last:
            seen += 1
            there = shown[row.delivery_id]
            assert (there.day, there.cancelled_units) == (row.cancels_day, row.units)
            assert there.received_units == 0
        else:
            assert row.delivery_id not in shown
    assert seen
    # Part of an order can have come before the rest was cancelled.
    assert any(row.units < orders[row.order_id].units for row in rows)


def test_what_was_cancelled_is_never_billed() -> None:
    result = lived(CANCELS)
    cancelled = {row.delivery_id for row in result.hidden.owner_cancellations}
    billed = {
        row.reference.partition("/receipt/")[2]
        for row in result.observed.postings
        if row.kind == "invoice" and "/receipt/" in row.reference
    }
    assert billed
    came = {r.delivery_id for r in result.observed.receipts if r.delivery_id in cancelled}
    assert came
    assert not billed & came


def test_a_first_buy_that_was_cancelled_whole_is_ordered_again() -> None:
    result = lived(CANCELS)
    orders = {row.order_id: row for row in result.observed.purchase_orders}
    launch = {row.variant_id: row.launch_day for row in result.observed.catalog}
    again = 0
    for row in result.hidden.owner_cancellations:
        order = orders[row.order_id]
        if launch[order.variant_id] > MONDAY and row.units == order.units:
            again += any(
                o.variant_id == order.variant_id and o.day >= row.cancels_day
                for o in orders.values()
            )
    assert again


@pytest.mark.parametrize("rule", RULES)
def test_stock_and_money_add_up(rule: str) -> None:
    options = replace(ALL, buying_rule=rule)
    result = lived(CANCELS, options)
    assert reconcile(result.observed, result.hidden) == ()
    opening = source(CANCELS, options)["resolved"]["opening_cash_cents"]
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0, "clearing": 1}
    moved = sum(signs[row.kind] * row.cents for row in result.observed.postings)
    assert result.observed.cash[-1].cash_cents == opening + moved
    settled = Counter()
    for row in result.observed.receipts:
        settled[row.order_id] += row.cancelled_units
    for row in result.hidden.owner_cancellations:
        assert settled[row.order_id] in (0, row.units)


def test_a_shorter_run_is_the_start_of_a_longer_one() -> None:
    short, long = lived.__wrapped__(CANCELS, ALL, 120), lived(CANCELS)
    name, last = f"store-{CANCELS}", MONDAY + 119 * DAY
    assert short.hidden.owner_cancellations
    assert rows_of(short, name, last) == rows_of(long, name, last)


# --- What is hidden and what is not ---


def test_the_hidden_table_is_saved_read_back_and_in_no_export(tmp_path: Path) -> None:
    scenario = world_store(SEED, CANCELS, MONDAY, LONG, ALL)
    run_dir = run_to_disk(run_id="on", seed=SEED, scenarios=[scenario], root=tmp_path)
    rows = read_hidden(run_dir).owner_cancellations
    expected = lived(CANCELS).hidden.owner_cancellations
    assert [replace(row, run_id="run-1") for row in rows] == list(expected)
    assert read_manifest(run_dir)["tables"][f"hidden/{FILE}"] == len(rows)
    exported = export_run(run_dir, tmp_path / "export")
    assert not list(exported.rglob("*cancel*"))
    for table, columns in EXPORTED.items():
        path = exported / "observed" / f"synthetic_observed_{table}.parquet"
        assert pl.read_parquet(path).columns == list(columns)
    own = {"cancels_day", "supplier_units", "supplier_day"}
    assert own <= {field.name for field in fields(OwnerCancellation)}
    assert not own & {column for columns in EXPORTED.values() for column in columns}


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--late-patience"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-late-patience"


def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path) -> None:
    small = [*SMALL_RUN[:3], "4", "--days", "100", *SMALL_RUN[6:]]
    arguments = [*small, "--late-patience", "--check-repeat", "--jobs", "2", "--out", str(tmp_path)]
    assert main(arguments) == 0
    (run_dir,) = tmp_path.iterdir()
    assert read_hidden(run_dir).owner_cancellations
