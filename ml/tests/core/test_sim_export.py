"""The export: what a store's own systems showed at one moment, with nothing hidden in it.

Most tests run one small store written by hand. In three days it has a sale that is keyed in
the next morning, an order that comes later than promised, a return, a count and a new price.
Generated stores are in tests/integration/test_sim_export_world.py.
"""

import json
import shutil
from collections.abc import Collection, Mapping
from dataclasses import fields, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import get_args, get_type_hints

import polars as pl
import pyarrow.parquet as pq
import pytest
from sim_fixture import (
    DAY_ONE,
    DAY_THREE,
    DAY_TWO,
    SIZE_8,
    SIZE_9,
    FixtureStore,
    at,
    two_size_store,
)
from test_sim_back_office import WrittenOffice, normal_morning
from test_sim_catalog import boot

from jambo_ml.paths import DATA_DIR
from jambo_ml.simulate import export
from jambo_ml.simulate.core.interfaces import (
    BookPosting,
    Delivery,
    Evening,
    LateEntry,
    PlacedOrder,
    PlannedDelivery,
    Request,
    ReturnVisit,
    StoreScenario,
)
from jambo_ml.simulate.core.run import run_batch
from jambo_ml.simulate.export import EXPORTED, LEFT_OUT, export_fingerprint, export_run, main
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.hidden import HiddenLog
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.storage.parquet import run_fingerprint, write_run
from jambo_ml.simulate.truth import weekly_true_demand
from jambo_ml.simulate.weekly import daily_sales_table, weekly_sales_table

A_MOMENT = timedelta(microseconds=1)
A_DAY = timedelta(days=1)
KEYED_IN = at(DAY_TWO, 10, 30)

# Values that turn up nowhere by accident, so finding one in an export means that it leaked.
RUN_ID, SEED, REVISION = "synthetic-v1-seed271828", 271828, "c0ffee99"


def columns_of(log_type: type) -> dict[str, list[str]]:
    """The tables of a layer as the code has them today, each with its columns."""
    hints = get_type_hints(log_type)
    return {
        table.name: [column.name for column in fields(get_args(hints[table.name])[0])]
        for table in fields(log_type)
    }


OBSERVED = columns_of(ObservedLog)


def the_store(**changes: object) -> StoreScenario:
    """One store for three days. See the top of this file for what happens in it."""
    order = PlacedOrder("po-1", SIZE_8, "supplier-1", 12, 5000, DAY_ONE, DAY_TWO)
    plan = PlannedDelivery("po-1", "po-1/final", DAY_THREE, received=10, cancelled=2)
    bill = BookPosting("invoice", "supplier-1/po-1", 50000, due_day=DAY_THREE + 30 * A_DAY)
    office = WrittenOffice(
        mornings={
            DAY_TWO: normal_morning(
                price_cents={SIZE_8: 12000, SIZE_9: 9000}, discount_bps={SIZE_9: 2500}
            ),
            DAY_THREE: normal_morning(
                deliveries=(Delivery("po-1/final", "po-1", SIZE_8, 10, 2),), recounts=(SIZE_9,)
            ),
        },
        evenings={
            DAY_ONE: Evening(cash_cents=100, payable_cents=0, orders=(order,), planned=(plan,)),
            DAY_THREE: Evening(cash_cents=300, payable_cents=50000, postings=(bill,)),
        },
    )
    scenario = two_size_store(
        size_8_units=5,
        size_9_units=1,
        days=3,
        requests=[
            Request("on-time", at(DAY_ONE, 11), SIZE_8, return_after_days=2),
            Request("late", at(DAY_ONE, 15), SIZE_8),
            Request("last-9", at(DAY_TWO, 12), SIZE_9),
            Request("too-late", at(DAY_TWO, 13), SIZE_9),  # leaves with nothing
        ],
    )
    return replace(
        scenario,
        variants=(boot("8", 0, SIZE_8), boot("9", 1, SIZE_9)),
        back_office=office,
        late_entries={"late": LateEntry(timedelta(minutes=30), "written on paper")},
        return_visits={"on-time": ReturnVisit(timedelta(hours=2), True, "unworn")},
        **changes,
    )


def save(root: Path, *scenarios: StoreScenario, run_id: str = RUN_ID, seed: int = SEED) -> Path:
    result = run_batch(run_id=run_id, seed=seed, scenarios=scenarios, code_revision=REVISION)
    return write_run(result, root)


@pytest.fixture(scope="module")
def run_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The store of this file, saved. No test may change it."""
    return save(tmp_path_factory.mktemp("runs"), the_store())


@pytest.fixture(scope="module")
def whole(run_dir: Path, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Everything in the run, exported."""
    return export_run(run_dir, tmp_path_factory.mktemp("exports") / "whole")


def path_of(folder: Path, table: str) -> Path:
    return folder / "observed" / f"synthetic_observed_{table}.parquet"


def rows(folder: Path, table: str) -> pl.DataFrame:
    return pl.read_parquet(path_of(folder, table))


def note(export_dir: Path) -> dict[str, object]:
    return json.loads((export_dir / "export.json").read_text(encoding="utf-8"))


def files_in(folder: Path) -> set[str]:
    return {path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file()}


# --- What may be in an export is decided by a person ---


def undecided(observed: Mapping[str, Collection[str]]) -> list[str]:
    """The observed columns that export.py neither exports nor leaves out on purpose."""
    return [
        f"{table}.{column}"
        for table, columns in observed.items()
        for column in columns
        if column not in EXPORTED.get(table, ()) and column not in LEFT_OUT.get(table, ())
    ]


def test_somebody_has_decided_about_every_observed_table_and_column() -> None:
    open_questions = undecided(OBSERVED)
    assert not open_questions, (
        f"Nobody has decided whether an export may show {', '.join(open_questions)}. Could a real "
        "store see it, and could its value give away anything hidden or later than the row? Then "
        "add it to EXPORTED or to LEFT_OUT in simulate/export.py"
    )


def test_a_new_column_and_a_new_table_are_noticed() -> None:
    more = {**OBSERVED, "sales": [*OBSERVED["sales"], "mood"], "weather": ["store_id", "rain"]}
    assert undecided(more) == ["sales.mood", "weather.store_id", "weather.rain"]


def test_the_lists_name_nothing_twice_and_nothing_that_does_not_exist() -> None:
    for table in EXPORTED.keys() | LEFT_OUT.keys():
        named = [*EXPORTED.get(table, ()), *LEFT_OUT.get(table, ())]
        assert sorted(named) == sorted(OBSERVED[table]), table


def test_the_run_id_is_left_out_of_every_table_because_it_can_hold_the_seed() -> None:
    assert all("run_id" in LEFT_OUT[table] for table in OBSERVED)


def test_no_column_of_the_export_has_a_name_that_only_the_hidden_layer_uses() -> None:
    hidden = {column for columns in columns_of(HiddenLog).values() for column in columns}
    only_hidden = hidden - {column for columns in OBSERVED.values() for column in columns}
    assert {"first_choice", "physical_units", "arrives_day", "cause"} <= only_hidden
    assert not only_hidden & {column for columns in EXPORTED.values() for column in columns}


def test_a_column_nobody_decided_about_does_not_get_into_an_export(
    run_dir: Path, tmp_path: Path
) -> None:
    changed = tmp_path / "changed"
    shutil.copytree(run_dir, changed)
    rows(changed, "sales").with_columns(first_choice=pl.lit("size 8")).write_parquet(
        path_of(changed, "sales")
    )
    rows(changed, "sales").write_parquet(path_of(changed, "wishes"))
    exported = export_run(changed, tmp_path / "export")
    assert rows(exported, "sales").columns == list(EXPORTED["sales"])
    assert not path_of(exported, "wishes").exists()


# --- What is in the folder ---


def test_an_export_is_the_observed_tables_and_one_note_and_nothing_else(whole: Path) -> None:
    tables = {f"observed/synthetic_observed_{table}.parquet" for table in EXPORTED}
    assert set(EXPORTED) == set(OBSERVED)
    assert files_in(whole) == {"export.json", *tables}


def test_every_table_has_exactly_the_columns_of_the_list_and_all_its_rows(
    run_dir: Path, whole: Path
) -> None:
    for table, columns in EXPORTED.items():
        exported = rows(whole, table)
        assert exported.columns == list(columns), table
        assert exported.equals(rows(run_dir, table).select(columns)), table
        assert exported.height > 0, table  # the store of this file fills every table


def test_nothing_in_the_folder_says_how_the_store_was_made(run_dir: Path, whole: Path) -> None:
    secrets = [RUN_ID, str(SEED), "seed", REVISION, run_fingerprint(run_dir), str(run_dir)]
    hidden_ids = ["too-late", "on-time", "written on paper", "unworn"]
    for path in sorted(whole.rglob("*")):
        if path.is_dir():
            continue
        text = path.read_bytes().decode("latin-1")
        if path.suffix == ".parquet":  # the rows are compressed, so read them too
            text += str(pl.read_parquet(path).rows()) + str(pq.read_schema(path).metadata)
        for secret in [*secrets, *hidden_ids]:
            assert secret not in text.lower(), f"{path.name} holds {secret}"
            assert secret not in path.relative_to(whole.parent).as_posix().lower()


def test_the_note_says_what_the_export_is(run_dir: Path, tmp_path: Path) -> None:
    exported = export_run(run_dir, tmp_path / "export", as_of=at(DAY_TWO, 9))
    said = note(exported)
    assert set(said) == {"about", "warning", "as_of", "fingerprint", "tables"}
    assert "generated data" in said["about"]
    assert "No row describes a real store" in said["about"]
    assert said["as_of"] == "2026-03-03T14:00:00Z"
    assert said["fingerprint"] == export_fingerprint(exported)
    assert said["tables"] == {
        table: {"rows": rows(exported, table).height, "columns": list(columns)}
        for table, columns in EXPORTED.items()
    }
    assert said["tables"]["sales"]["rows"] == 1


def test_the_note_warns_about_two_runs_made_from_one_starting_number(whole: Path) -> None:
    # It cannot use the word seed: a test above looks for that word in every exported file.
    warning = note(whole)["warning"]
    for part in ("same starting number", "never", "the same model", "training", "testing", "128"):
        assert part in warning


def test_without_a_moment_the_note_says_so(whole: Path) -> None:
    assert note(whole)["as_of"] is None


# --- What was known at that moment ---


def sales_known(run_dir: Path, folder: Path, as_of: datetime) -> list[datetime]:
    exported = export_run(run_dir, folder / as_of.strftime("%d-%H%M%S%f"), as_of=as_of)
    return rows(exported, "sales")["at"].to_list()


def test_a_late_sale_is_there_after_it_was_keyed_in_and_not_when_it_was_made(
    run_dir: Path, tmp_path: Path
) -> None:
    on_time, late = at(DAY_ONE, 11), at(DAY_ONE, 15)
    assert sales_known(run_dir, tmp_path, at(DAY_ONE, 19)) == [on_time]
    assert sales_known(run_dir, tmp_path, KEYED_IN - A_MOMENT) == [on_time]
    assert sales_known(run_dir, tmp_path, KEYED_IN + A_MOMENT) == [on_time, late]


def test_a_row_that_was_available_exactly_at_the_moment_is_left_out(
    run_dir: Path, tmp_path: Path
) -> None:
    assert sales_known(run_dir, tmp_path, KEYED_IN) == [at(DAY_ONE, 11)]
    closing = export_run(run_dir, tmp_path / "closing", as_of=at(DAY_ONE, 18))
    assert rows(closing, "snapshots").is_empty()


def test_an_export_from_before_the_first_closing_time_gives_empty_sales_tables(
    run_dir: Path, tmp_path: Path
) -> None:
    as_of = at(DAY_ONE, 18)
    early = export_run(run_dir, tmp_path / "early", as_of=as_of)
    assert not rows(early, "catalog").is_empty()
    for level in ("variant", "style_color"):
        table = daily_sales_table(early, level=level)
        assert table.is_empty()
        assert table.equals(daily_sales_table(run_dir, level=level, cutoff=as_of))
    assert weekly_sales_table(early).equals(weekly_sales_table(run_dir, cutoff=as_of))


@pytest.mark.parametrize(
    "as_of", [at(DAY_ONE, 19), KEYED_IN, at(DAY_THREE, 12, 30), at(DAY_THREE, 23)], ids=str
)
def test_every_table_has_the_rows_the_systems_had_shown_by_then(
    run_dir: Path, tmp_path: Path, as_of: datetime
) -> None:
    exported = export_run(run_dir, tmp_path / "export", as_of=as_of)
    for table, columns in EXPORTED.items():
        known = rows(run_dir, table).filter(pl.col("available_at") < as_of).select(columns)
        assert rows(exported, table).equals(known), table


def test_a_day_that_has_not_begun_is_not_in_the_calendar(run_dir: Path, tmp_path: Path) -> None:
    opening = at(DAY_TWO, 10)
    before = export_run(run_dir, tmp_path / "before", as_of=opening)
    after = export_run(run_dir, tmp_path / "after", as_of=opening + A_MOMENT)
    assert rows(before, "store_days")["day"].to_list() == [DAY_ONE]
    assert rows(after, "store_days")["day"].to_list() == [DAY_ONE, DAY_TWO]


def test_an_open_order_shows_the_suppliers_promise_and_not_the_real_arrival(
    run_dir: Path, tmp_path: Path
) -> None:
    # Promised for day two. It really comes on day three, with two of the twelve cancelled.
    exported = export_run(run_dir, tmp_path / "export", as_of=at(DAY_TWO, 20))
    (order,) = rows(exported, "purchase_orders").rows(named=True)
    assert (order["units"], order["promised_day"]) == (12, DAY_TWO)
    assert rows(exported, "receipts").is_empty()
    # The day it really comes is nowhere in the folder.
    texts = [rows(exported, table).write_csv() for table in EXPORTED]
    assert any(str(DAY_TWO) in text for text in texts)
    assert not any(str(DAY_THREE) in text for text in texts)


def test_the_store_knows_its_own_plan_for_a_launch(tmp_path: Path) -> None:
    # A store has ordered what it will launch, so a launch day still to come is no secret.
    launch = DAY_THREE + 30 * A_DAY
    planned = replace(boot("9", 1, SIZE_9), launch_day=launch)
    store = replace(
        two_size_store(days=2, requests=[]),
        variants=(boot("8", 0, SIZE_8), planned),
        launch_day={SIZE_9: launch},
    )
    exported = export_run(save(tmp_path, store), tmp_path / "export", as_of=at(DAY_ONE, 12))
    assert launch in rows(exported, "catalog")["launch_day"].to_list()
    assert rows(exported, "stores").height == 1


# --- Two stores that look the same until later ---


def without_the_late_sale() -> StoreScenario:
    store = the_store()
    return replace(
        store,
        requests=tuple(r for r in store.requests if r.request_id != "late"),
        late_entries={},
    )


def same_until(root: Path, one: StoreScenario, other: StoreScenario, as_of: datetime) -> bool:
    """Whether the exports of two stores at this moment hold the same rows."""
    first, second = (
        export_fingerprint(
            export_run(save(root / name, store), root / f"{name}-export", as_of=as_of)
        )
        for name, store in (("one", one), ("other", other))
    )
    return first == second


@pytest.mark.parametrize("as_of", [at(DAY_ONE, 23), at(DAY_TWO, 10)], ids=str)
def test_nothing_shows_that_a_sale_still_has_to_be_keyed_in(
    tmp_path: Path, as_of: datetime
) -> None:
    assert same_until(tmp_path, the_store(), without_the_late_sale(), as_of)


def test_nothing_shows_it_on_the_morning_itself_either(tmp_path: Path) -> None:
    # The new price of size 9 is in the records from 10:00. The late sale gets in at 10:30.
    assert same_until(tmp_path, the_store(), without_the_late_sale(), at(DAY_TWO, 10, 15))


def test_a_supplier_that_will_come_late_or_not_at_all_looks_like_any_other(tmp_path: Path) -> None:
    store = the_store()
    office = store.back_office
    evening = office.evenings[DAY_ONE]
    (plan,) = evening.planned
    cancelled = replace(
        store,
        back_office=replace(
            office,
            mornings={DAY_TWO: office.mornings[DAY_TWO]},
            evenings={
                DAY_ONE: replace(evening, planned=(replace(plan, received=0, cancelled=12),))
            },
        ),
    )
    assert same_until(tmp_path, store, cancelled, at(DAY_THREE, 10))
    assert not same_until(tmp_path / "later", store, cancelled, at(DAY_THREE, 10, 1))


# --- A sale that is keyed in after the run has ended ---


def test_only_an_export_of_the_whole_run_has_what_was_keyed_in_after_its_end(
    tmp_path: Path,
) -> None:
    one_day = two_size_store(size_8_units=2, requests=the_store().requests[:2])
    short = replace(one_day, late_entries=the_store().late_entries)
    run_dir = save(tmp_path, short)
    evening = export_run(run_dir, tmp_path / "evening", as_of=at(DAY_ONE, 23))
    assert rows(evening, "sales")["at"].to_list() == [at(DAY_ONE, 11)]
    whole = export_run(run_dir, tmp_path / "whole")
    assert rows(whole, "sales")["available_at"].to_list() == [at(DAY_ONE, 11), KEYED_IN]
    # Nobody can ask for the morning in between: the run has no day two.
    refused(run_dir, tmp_path / "x", "run ends", KEYED_IN + A_MOMENT)


def test_a_late_sale_on_the_last_day_has_the_same_time_of_entry_in_a_longer_run(
    tmp_path: Path,
) -> None:
    # The buyer is back at 10:10 the next morning, before the rest is keyed in at 10:30. So the
    # sale is keyed in then, also in a run of one day that never sees them come back.
    def of_days(days: int) -> Path:
        store = replace(
            two_size_store(days=days),
            requests=(Request("late", at(DAY_ONE, 15), SIZE_8, return_after_days=1),),
            late_entries=the_store().late_entries,
            return_visits={"late": ReturnVisit(timedelta(minutes=10), True, "unworn")},
        )
        return save(tmp_path / f"{days}", store)

    short, long = of_days(1), of_days(3)
    for run_dir in (short, long):
        whole = export_run(run_dir, run_dir.parent / "whole")
        assert rows(whole, "sales")["available_at"].to_list() == [at(DAY_TWO, 10, 10)]
    # The stores close at 18:00.
    for number, as_of in enumerate((at(DAY_ONE, 16), at(DAY_ONE, 18), at(DAY_ONE, 18) + A_MOMENT)):
        prints = {
            export_fingerprint(export_run(run_dir, run_dir.parent / f"{number}", as_of=as_of))
            for run_dir in (short, long)
        }
        assert len(prints) == 1, as_of


# --- The fingerprint ---


def test_the_same_rows_have_the_same_fingerprint_whatever_the_run_was_called(
    whole: Path, tmp_path: Path
) -> None:
    again = save(tmp_path, the_store(), run_id="another-name", seed=5)
    assert export_fingerprint(export_run(again, tmp_path / "again")) == export_fingerprint(whole)


@pytest.mark.parametrize("table", OBSERVED)
def test_one_changed_value_gives_another_fingerprint(
    whole: Path, tmp_path: Path, table: str
) -> None:
    changed = tmp_path / "changed"
    shutil.copytree(whole, changed)
    first_row_other_store = pl.when(pl.row_index() == 0).then(pl.lit("store-9"))
    rows(whole, table).with_columns(
        first_row_other_store.otherwise("store_id").alias("store_id")
    ).write_parquet(path_of(changed, table))
    assert export_fingerprint(changed) != export_fingerprint(whole)


def test_an_empty_value_and_a_missing_one_are_not_the_same(whole: Path, tmp_path: Path) -> None:
    prints = []
    for name, value in (("empty", ""), ("missing", None)):
        changed = tmp_path / name
        shutil.copytree(whole, changed)
        rows(whole, "postings").with_columns(
            reference=pl.lit(value, dtype=pl.String)
        ).write_parquet(path_of(changed, "postings"))
        prints.append(export_fingerprint(changed))
    assert prints[0] != prints[1]


# --- Reading an export ---


def test_the_sales_tables_are_those_of_the_run_at_that_moment(
    run_dir: Path, tmp_path: Path
) -> None:
    for name, as_of in (("evening", at(DAY_ONE, 19)), ("later", at(DAY_THREE, 12))):
        exported = export_run(run_dir, tmp_path / name, as_of=as_of)
        for level in ("variant", "style_color"):
            table = daily_sales_table(exported, level=level)
            assert not table.is_empty()
            assert table.equals(daily_sales_table(run_dir, level=level, cutoff=as_of))
        assert weekly_sales_table(exported).equals(weekly_sales_table(run_dir, cutoff=as_of))


def test_the_answer_key_cannot_be_made_from_an_export(whole: Path) -> None:
    with pytest.raises(FileNotFoundError, match="hidden"):
        weekly_true_demand(whole)


def test_an_export_cannot_be_measured_as_if_it_were_a_run(whole: Path) -> None:
    with pytest.raises(ValueError, match=r"no manifest\.json"):
        measure_run(whole)


# --- What is refused ---


def refused(run_dir: Path, out: Path, message: str, as_of: datetime | None = None) -> None:
    before = files_in(out.parent) if out.parent.exists() else set()
    with pytest.raises(ValueError, match=message):
        export_run(run_dir, out, as_of=as_of)
    assert (files_in(out.parent) if out.parent.exists() else set()) == before


def test_a_moment_that_is_not_in_utc_is_refused(run_dir: Path, tmp_path: Path) -> None:
    refused(run_dir, tmp_path / "x", "UTC", datetime(2026, 3, 3, 9))  # noqa: DTZ001
    toronto = timezone(timedelta(hours=-5))
    refused(run_dir, tmp_path / "x", "UTC", datetime(2026, 3, 3, 9, tzinfo=toronto))


def test_a_moment_before_any_store_opened_is_refused(run_dir: Path, tmp_path: Path) -> None:
    refused(run_dir, tmp_path / "x", "no store had opened", at(DAY_ONE, 10))
    assert export_run(run_dir, tmp_path / "x", as_of=at(DAY_ONE, 10) + A_MOMENT)


def test_a_moment_the_run_does_not_reach_is_refused(tmp_path: Path) -> None:
    # The run ends on day three. By 10:00 on day four the stores would have opened again, and a
    # folder that says "as of day five" without a day four would be wrong.
    two = save(tmp_path, the_store(), replace(the_store(), store=FixtureStore("store-1"), days=3))
    next_opening = at(DAY_THREE + A_DAY, 10)
    refused(two, tmp_path / "x", "run ends", next_opening + A_MOMENT)
    refused(two, tmp_path / "x", "run ends", next_opening + 100 * A_DAY)
    assert export_run(two, tmp_path / "x", as_of=at(DAY_THREE + A_DAY, 8))


def test_the_store_that_ends_first_decides_how_far_a_run_reaches(tmp_path: Path) -> None:
    other = two_size_store(store=FixtureStore("store-1"), days=1, requests=[])
    run_dir = save(tmp_path, the_store(), other)
    refused(run_dir, tmp_path / "x", "run ends", at(DAY_THREE, 12))


def test_an_unfinished_run_is_refused(run_dir: Path, tmp_path: Path) -> None:
    unfinished = tmp_path / "unfinished"
    shutil.copytree(run_dir, unfinished)
    (unfinished / "manifest.json").unlink()
    refused(unfinished, tmp_path / "x", "not finished")


def test_a_run_of_older_code_without_a_table_or_a_column_is_refused(
    run_dir: Path, tmp_path: Path
) -> None:
    old = tmp_path / "old"
    shutil.copytree(run_dir, old)
    rows(old, "sales").drop("discount_bps").write_parquet(path_of(old, "sales"))
    refused(old, tmp_path / "x", r"sales\.discount_bps")
    path_of(old, "store_days").unlink()
    refused(old, tmp_path / "x", "store_days")


def test_an_export_is_never_written_over_anything_or_into_a_run(
    run_dir: Path, tmp_path: Path
) -> None:
    taken = tmp_path / "taken"
    taken.mkdir()
    refused(run_dir, taken, "already exists")
    refused(run_dir, run_dir / "export", "inside the run")
    refused(run_dir, run_dir / "observed" / "export", "inside the run")


@pytest.mark.parametrize(
    "name", [RUN_ID, f"{RUN_ID}-june", f"june-{SEED}", "Seed-one", "fingerprint"]
)
def test_the_folder_cannot_be_named_after_what_the_export_leaves_out(
    run_dir: Path, tmp_path: Path, name: str
) -> None:
    source = tmp_path / "runs" / RUN_ID
    shutil.copytree(run_dir, source)
    fingerprint = run_fingerprint(run_dir)
    (source / "run_report.json").write_text(json.dumps({"fingerprint": fingerprint}))
    name = name.replace("fingerprint", f"june-{fingerprint}")
    refused(source, tmp_path / name, "name of the folder")


def test_a_renamed_run_still_keeps_its_own_id_out_of_the_folders_name(
    run_dir: Path, tmp_path: Path
) -> None:
    result = run_batch(run_id="blue-one", seed=SEED, scenarios=[the_store()], code_revision="x")
    renamed = write_run(result, tmp_path).rename(tmp_path / "other")
    refused(renamed, tmp_path / "blue-one-june", "name of the folder")
    refused(renamed, tmp_path / "other-june", "name of the folder")
    # A longer number that happens to have the digits in it is fine.
    assert export_run(renamed, tmp_path / f"9{SEED}")


def test_an_export_that_breaks_off_leaves_nothing_behind(
    run_dir: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def breaks(folder: Path) -> str:
        raise OSError("the disk is full")

    monkeypatch.setattr(export, "export_fingerprint", breaks)
    with pytest.raises(OSError, match="disk is full"):
        export_run(run_dir, tmp_path / "exports" / "x")
    assert list((tmp_path / "exports").iterdir()) == []


# --- The command ---


def test_the_command_writes_the_export_and_says_what_is_in_it(
    run_dir: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out = tmp_path / "export"
    when = ["--as-of", "2026-03-03T14:00:00Z"]
    assert main(["--run", str(run_dir), *when, "--out", str(out)]) == 0
    assert note(out)["as_of"] == "2026-03-03T14:00:00Z"
    printed = capsys.readouterr().out
    for part in (str(out), "2026-03-03T14:00:00Z", note(out)["fingerprint"]):
        assert part in printed


def test_without_a_moment_the_command_exports_everything(
    run_dir: Path, whole: Path, tmp_path: Path
) -> None:
    assert main(["--run", str(run_dir), "--out", str(tmp_path / "all")]) == 0
    assert note(tmp_path / "all") == note(whole)


def test_a_run_can_be_given_by_its_name(
    run_dir: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert export.RUNS_DIR == DATA_DIR / "synthetic_v1"
    monkeypatch.setattr(export, "RUNS_DIR", run_dir.parent)
    assert main(["--run", run_dir.name, "--out", str(tmp_path / "x")]) == 0


@pytest.mark.parametrize(
    ("run", "as_of", "message"),
    [
        ("no-such-run", "2026-03-03T14:00:00Z", "no-such-run"),
        (None, "2026-03-03T14:00:00", "UTC"),
        (None, "next week", "next week"),
        (None, "2027-03-03T14:00:00Z", "run ends"),
    ],
)
def test_the_command_says_in_words_what_is_wrong(
    run_dir: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    run: str | None,
    as_of: str,
    message: str,
) -> None:
    arguments = ["--run", run or str(run_dir), "--as-of", as_of, "--out", str(tmp_path / "x")]
    with pytest.raises(SystemExit) as stopped:
        main(arguments)
    assert stopped.value.code == 2
    assert message in capsys.readouterr().err
    assert not (tmp_path / "x").exists()
