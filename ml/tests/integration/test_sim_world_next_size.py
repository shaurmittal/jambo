"""Shoppers who take the next size of the same shoe, with next_size (ml/docs/world/NEXT-SIZE.md).

Without it whoever takes something else takes another shoe in their own size. With it some take the
size beside theirs first. The world says who and which. These tests hold the runtime to its part:
only what somebody would take instead changes, what they came for stays what it was, and no record
of the store says that somebody left with another size than theirs.
"""

import json
from collections.abc import Mapping
from dataclasses import asdict, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import rows_of

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import EXCHANGE
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import (
    read_hidden,
    read_manifest,
    read_observed,
    run_fingerprint,
    run_to_disk,
)
from jambo_ml.simulate.truth import daily_true_demand, weekly_true_demand
from jambo_ml.simulate.world.next_size import makes_do, next_size, sizes_beside

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
LONG, SHORT = 120, 60

OFF = WorldOptions()
ON = WorldOptions(next_size=True)
# With every setting beside it that is wired and that the audit goes by. The audit's list can have
# next_size and on_the_wall in it, so both are set here.
# supplier_stock is refused without the wall, so it goes off with it.
# The stores below were chosen by their numbers, so none of them is drawn again. And the rows of the
# till are laid beside what was really sold, so nothing is rung up wrong.
NOT_AGAIN = {"smallest_shop": False, "largest_shop": False, "wrong_rings": False}
ALL_BUT = replace(EVERYTHING, **NOT_AGAIN, next_size=False, on_the_wall=False, supplier_stock=False)
ALL = replace(ALL_BUT, next_size=True)
BOTH = [(OFF, ON), (replace(OFF, baskets=True), replace(ON, baskets=True)), (ALL_BUT, ALL)]
BOTH_IDS = ["alone", "with baskets", "with everything"]
STORES = range(4)
# With seed 42 some of this store's shoppers go home to wait for a markdown and come back for one.
WAITS = 388


def shoe(variant_id: str) -> str:
    return variant_id.rpartition("/")[0]


@lru_cache(maxsize=16)
def lived(index: int, options: WorldOptions = ON, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def of_the_same_shoe(result: RunResult) -> list:
    """The rows of those who left with another size of the shoe they came for."""
    return [
        row
        for row in result.hidden.outcomes
        if row.substituted and shoe(row.fulfilled_variant) == shoe(row.first_choice)
    ]


def saved(options: WorldOptions, stores: int, days: int, root: Path) -> RunResult:
    made = make_dataset(Settings(SEED, stores, days, MONDAY, options), "saved", root)
    return RunResult(read_manifest(made), read_observed(made), read_hidden(made))


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.next_size is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    measured = measure_run(run_dir)
    assert measured.hidden.took_another_size is None
    assert "another size" not in measured.to_markdown()


@pytest.mark.parametrize("options", [OFF, ALL_BUT], ids=["alone", "with everything"])
def test_without_it_nobody_leaves_with_another_size(options: WorldOptions) -> None:
    result = lived(0, options)
    assert any(row.substituted for row in result.hidden.outcomes)
    assert of_the_same_shoe(result) == []


# --- Written down ---


def test_the_manifest_has_the_two_numbers_the_store_drew() -> None:
    for index in range(20):
        on, off = (world_store(SEED, index, MONDAY, 1, options) for options in (ON, OFF))
        rule = next_size(SEED, on.store)
        says = on.source["resolved"]
        assert says == off.source["resolved"] | {"next_size": asdict(rule)}
        assert says["next_size"].keys() == {"takes_it", "up"}
    json.dumps(says)


# --- What changes, and what does not ---


@pytest.mark.parametrize(("off", "on"), BOTH, ids=BOTH_IDS)
def test_the_world_says_who_would_take_which_size_and_nothing_else_changes(
    off: WorldOptions, on: WorldOptions
) -> None:
    """Every request of three months, made again without the setting and with the world's word."""
    changed, seconds = 0, 0
    for index in STORES:
        plain, scenario = (world_store(SEED, index, MONDAY, 90, options) for options in (off, on))
        rule, beside = next_size(SEED, scenario.store), sizes_beside(plain.demand.rows)
        for day in business_days(scenario.store, MONDAY, 90):
            usual, now = (s.demand.requests_for(day, {}) for s in (plain, scenario))
            assert (now.visits, now.tried_on) == (usual.visits, usual.tried_on)
            for request, before in zip(now.requests, usual.requests, strict=True):
                for wish, was in ((request, before), (request.second, before.second)):
                    if was is None:
                        assert wish is None
                        continue
                    # One person has one direction, so both of their wishes go by the visit.
                    would = makes_do(
                        SEED,
                        scenario.store.store_id,
                        rule,
                        before.request_id,
                        was.first_choice,
                        was.alternatives,
                        beside,
                    )
                    assert wish == replace(was, alternatives=would, second=wish.second)
            pairs = list(zip(now.requests, usual.requests, strict=True))
            changed += sum(a.alternatives != b.alternatives for a, b in pairs)
            seconds += sum(a.second != b.second for a, b in pairs)
    assert changed
    assert bool(seconds) is on.baskets


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_some_leave_with_the_size_beside_theirs_and_it_is_a_plain_sale(
    options: WorldOptions,
) -> None:
    up = down = 0
    for index in STORES:
        result = lived(index, options)
        size = {row.variant_id: row.size_index for row in result.observed.catalog}
        sales = {row.event_id: row for row in result.observed.sales}
        for row in of_the_same_shoe(result):
            step = size[row.fulfilled_variant] - size[row.first_choice]
            assert step in (1, -1)
            # It comes before any other shoe, and the till has the size that left.
            assert row.alternatives[0] == row.fulfilled_variant
            assert sales[row.sale_event_id].variant_id == row.fulfilled_variant
            up, down = up + (step == 1), down + (step == -1)
    assert up > down > 0


@pytest.mark.parametrize("index", [0, 1])
def test_what_shoppers_come_for_is_what_it_was(index: int, tmp_path: Path) -> None:
    """The demand that a forecast is scored against does not move, and the sales do."""
    wanted, taken = [], []
    for name, options in (("off", OFF), ("on", ON)):
        scenario = world_store(SEED, index, MONDAY, LONG, replace(options, buying=False))
        run_dir = run_to_disk(run_id=name, seed=SEED, scenarios=[scenario], root=tmp_path)
        wanted.append(daily_true_demand(run_dir, level="variant"))
        weeks = weekly_true_demand(run_dir)
        ended = ("got_first_choice", "took_something_else", "left_with_nothing")
        assert weeks["first_choice_requests"].sum() == sum(weeks[one].sum() for one in ended)
        taken.append([row.variant_id for row in read_observed(run_dir).sales])
    assert wanted[0].equals(wanted[1])
    assert taken[0] != taken[1]


def test_who_comes_again_would_still_take_the_next_size_and_who_waited_would_not() -> None:
    again, back = 0, 0
    waits = (WAITS, replace(ON, patient_shoppers=True))
    for index, options in (*((index, ALL) for index in STORES), waits):
        result = lived(index, options)
        first = {row.event_id: row for row in result.hidden.outcomes}
        for row in result.hidden.outcomes:
            if row.event_id.endswith(EXCHANGE):
                # Who came again, bought, and brings it back for another size asks for that size
                # alone. It is no second visit for the first wish, though its name holds one.
                assert row.alternatives == ()
                continue
            person, more, _ = row.event_id.partition("/again-")
            if more:
                assert row.alternatives == first[person].alternatives
                again += any(shoe(o) == shoe(row.first_choice) for o in row.alternatives)
            elif "/waited/" in row.event_id:
                assert row.alternatives == ()
                back += 1
    assert again and back


# --- A run with it is a run like any other ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_stock_adds_up(options: WorldOptions) -> None:
    for index in STORES:
        result = lived(index, options)
        assert reconcile(result.observed, result.hidden) == ()


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_a_shorter_run_is_the_start_of_a_longer_one(options: WorldOptions) -> None:
    last = MONDAY + (SHORT - 1) * DAY
    for index in (0, 1):
        begun, whole = (
            rows_of(lived(index, options, days), f"store-{index}", last) for days in (SHORT, LONG)
        )
        # A run can only say who came back for a markdown while it lasted.
        for rows in (begun, whole):
            rows["waiting_shoppers"] = [
                replace(row, came_back_day=None) for row in rows["waiting_shoppers"]
            ]
        assert begun == whole


def test_fewer_stores_are_the_same_stores(tmp_path: Path) -> None:
    few, many = (saved(ALL, n, SHORT, tmp_path / str(n)) for n in (2, 4))
    for index in range(2):
        assert rows_of(few, f"store-{index}") == rows_of(many, f"store-{index}")


# --- What is hidden and what is not ---


def test_nothing_of_it_is_in_an_observed_row_an_export_or_a_feature(tmp_path: Path) -> None:
    scenario = world_store(SEED, 0, MONDAY, LONG, ALL)
    run_dir = run_to_disk(run_id="on", seed=SEED, scenarios=[scenario], root=tmp_path)
    assert measure_run(run_dir).hidden.took_another_size
    exported = export_run(run_dir, tmp_path / "export")
    own = {"next_size", "takes_it", "first_choice", "alternatives"}
    files = [*(run_dir / "observed").iterdir(), *(p for p in exported.rglob("*") if p.is_file())]
    for path in files:
        if path.suffix == ".parquet":
            assert not own & set(pl.read_parquet_schema(path)), path
        else:
            text = path.read_text(encoding="utf-8")
            assert not [name for name in ("next_size", "takes_it") if name in text], path
    for table, columns in EXPORTED.items():
        path = exported / "observed" / f"synthetic_observed_{table}.parquet"
        assert pl.read_parquet(path).columns == list(columns)
    assert not own & set(FEATURE_ALLOWLIST)


# --- The command and those who read the run ---

SMALL_RUN = ["--seed", "42", "--stores", "4", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--next-size"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-next-size"


def test_the_same_seed_makes_the_same_files_twice_and_the_report_tells_the_two_apart(
    tmp_path: Path,
) -> None:
    # --check-repeat makes the second one in a fresh Python.
    arguments = [*SMALL_RUN, "--next-size", "--check-repeat", "--out", str(tmp_path / "runs")]
    assert main(arguments) == 0
    (run_dir,) = (tmp_path / "runs").iterdir()
    result = RunResult(read_manifest(run_dir), read_observed(run_dir), read_hidden(run_dir))
    measured = measure_run(run_dir)
    said: Mapping[str, int] = {
        "another size": len(of_the_same_shoe(result)),
        "either": sum(row.substituted for row in result.hidden.outcomes),
    }
    assert 0 < said["another size"] < said["either"]
    assert measured.hidden.took_another_size == said["another size"]
    assert measured.hidden.substitutions == said["either"]
    assert "| Took another size of the same shoe |" in measured.to_markdown()


def test_two_owners_still_meet_the_same_people_so_they_can_be_compared(tmp_path: Path) -> None:
    runs = [
        make_dataset(Settings(SEED, 2, 30, MONDAY, options), rule, tmp_path)
        for rule in ("owner", "last_month")
        for options in [replace(ON, buying_rule=rule)]
    ]
    table = compare_policies(runs)
    assert table.store_days_with_other_requests == 0
