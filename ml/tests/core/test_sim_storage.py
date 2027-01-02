"""Saving a run to Parquet files and reading it back.

The names of tables and columns are worked out from the row classes wherever possible, so
these tests keep holding when a table or a column is added.
"""

import json
from collections.abc import Callable
from dataclasses import asdict, dataclass, fields, replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import get_args, get_type_hints
from zoneinfo import ZoneInfo

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from sim_fixture import DAY_ONE, SIZE_8, SIZE_9, FixtureStore, at, two_size_store

from jambo_ml.simulate.core.interfaces import Adjustment, Request, StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.observations.hidden import DeferredOrder, HiddenLog, RangeDrop
from jambo_ml.simulate.observations.observed import ObservedAnswer, ObservedLog
from jambo_ml.simulate.storage.parquet import (
    RunWriter,
    arrow_schema,
    read_hidden,
    read_manifest,
    read_observed,
    run_fingerprint,
    run_to_disk,
    write_run,
)

type Log = ObservedLog | HiddenLog

LAYERS: dict[str, type[Log]] = {"observed": ObservedLog, "hidden": HiddenLog}


def row_types(layer: str) -> dict[str, type]:
    """The tables of a layer, each with the class of its rows."""
    hints = get_type_hints(LAYERS[layer])
    return {field.name: get_args(hints[field.name])[0] for field in fields(LAYERS[layer])}


# A table that came with a setting. It has a file only when there is a row for it. So have the
# other tables in with_a_file. One is enough for the tests here.
ONLY_WITH_ROWS = ("hidden", "range_drops")
# And so have the observed tables that came with one.
ANSWERS = ("observed", "supplier_answers")
NEW_PRICES = ("observed", "price_list_changes")
NOTES = ("observed", "request_notes")
WRITE_OFFS = ("observed", "write_offs")
ADVICE = ("observed", "advice_given")
SHIFTS = ("observed", "shifts")
OFFERS = ("observed", "supplier_offers")
DEALS = ("observed", "brand_deals")
SHEETS = ("observed", "passed_over")


def with_a_file(layer: str) -> dict[str, type]:
    """The tables that have a file in every run, also when nothing happened."""
    others = (
        "owner_cancellations",
        "clearances",
        "shopper_kinds",
        "tried_on",
        "closings",
        "rescue_steps",
        "stayed_home",
        "won_back",
        "lasting_losses",
        "waiting_shoppers",
        "unspoken_wishes",
        "not_on_the_wall",
        "walked_out",
        "wrong_rings",
        "wrong_boxes",
        "orders_too_small",
        "hits_again",
        "not_served",
        "helped",
        "employees",
        "waiting_boxes",
        "owner_evenings",
        "supplier_endings",
        "markdown_coins",
    )
    emails = {OFFERS, DEALS, SHEETS}
    without = (
        {ONLY_WITH_ROWS, ANSWERS, NEW_PRICES, NOTES, WRITE_OFFS, ADVICE, SHIFTS}
        | emails
        | {("hidden", name) for name in others}
    )
    return {name: row for name, row in row_types(layer).items() if (layer, name) not in without}


def table_path(run_dir: Path, layer: str, table: str) -> Path:
    return run_dir / layer / f"synthetic_{layer}_{table}.parquet"


def run(*scenarios: StoreScenario, run_id: str = "run-1") -> RunResult:
    return run_batch(run_id=run_id, seed=1, scenarios=scenarios, code_revision="test")


def a_store_with_a_recount(size_8_units: int = 1) -> StoreScenario:
    """Two days. One shopper leaves with nothing, one takes a size 9, and one unit is recounted."""
    recount = Adjustment("recount-1", at(DAY_ONE, 14), SIZE_9, 1, "found in the back")
    return two_size_store(size_8_units=size_8_units, days=2, adjustments=(recount,))


def another_store() -> StoreScenario:
    store = FixtureStore(store_id="store-1", currency="USD", timezone="America/New_York")
    return two_size_store(store=store, requests=(Request("r1", at(DAY_ONE, 15), SIZE_9),))


def two_stores(run_id: str = "run-1") -> RunResult:
    return run(a_store_with_a_recount(), another_store(), run_id=run_id)


def write_batches(result: RunResult, root: Path, *batches: tuple[ObservedLog, HiddenLog]) -> Path:
    with RunWriter(root, result.manifest.run_id) as writer:
        for observed, hidden in batches:
            writer.write_batch(observed, hidden)
        return writer.finish(result.manifest)


# --- From a row class to a Parquet schema ---


@dataclass(frozen=True)
class EveryKind:
    text: str
    whole: int
    flag: bool
    number: float
    instant: datetime
    day: date
    names: tuple[str, ...]
    maybe_text: str | None
    maybe_day: date | None


def test_every_supported_field_type_has_its_arrow_type_in_field_order() -> None:
    names = pa.list_(pa.field("element", pa.string(), nullable=False))
    assert arrow_schema(EveryKind) == pa.schema(
        [
            pa.field("text", pa.string(), nullable=False),
            pa.field("whole", pa.int64(), nullable=False),
            pa.field("flag", pa.bool_(), nullable=False),
            pa.field("number", pa.float64(), nullable=False),
            pa.field("instant", pa.timestamp("us", tz="UTC"), nullable=False),
            pa.field("day", pa.date32(), nullable=False),
            pa.field("names", names, nullable=False),
            pa.field("maybe_text", pa.string(), nullable=True),
            pa.field("maybe_day", pa.date32(), nullable=True),
        ]
    )


@dataclass(frozen=True)
class WithADict:
    fine: str
    odd: dict[str, int]


@dataclass(frozen=True)
class WithTwoTypes:
    odd: int | str


@dataclass(frozen=True)
class WithATupleOfNumbers:
    odd: tuple[int, ...]


@pytest.mark.parametrize("row_type", [WithADict, WithTwoTypes, WithATupleOfNumbers])
def test_a_field_type_with_no_rule_is_refused_by_name(row_type: type) -> None:
    with pytest.raises(TypeError, match=rf"{row_type.__name__}\.odd"):
        arrow_schema(row_type)


# --- Writing a run and reading it back ---


def test_a_run_read_back_equals_the_run_that_was_written(tmp_path: Path) -> None:
    result = two_stores()
    # The case has to hold the values that are easy to lose on the way.
    assert result.observed.adjustments
    assert {o.fulfilled_variant is None for o in result.hidden.outcomes} == {True, False}
    assert {bool(o.alternatives) for o in result.hidden.outcomes} == {True, False}
    assert {o.store_id for o in result.hidden.outcomes} == {"store-0", "store-1"}

    run_dir = write_run(result, tmp_path)

    assert run_dir == tmp_path / "run-1"
    assert read_observed(run_dir) == result.observed
    assert read_hidden(run_dir) == result.hidden


def test_orders_put_off_have_their_own_hidden_file_and_come_back_as_they_were(
    tmp_path: Path,
) -> None:
    plain = two_stores()
    put_off = tuple(
        DeferredOrder("run-1", store_id, f"evening/{DAY_ONE}", 9, at(DAY_ONE, 18), DAY_ONE, size)
        for store_id, size in (("store-0", SIZE_9), ("store-0", SIZE_8), ("store-1", SIZE_8))
    )
    result = replace(plain, hidden=replace(plain.hidden, deferred_orders=put_off))
    run_dir = write_run(result, tmp_path / "some")

    path = run_dir / "hidden" / "synthetic_hidden_deferred_orders.parquet"
    assert pq.read_schema(path) == pa.schema(
        [
            pa.field("run_id", pa.string(), nullable=False),
            pa.field("store_id", pa.string(), nullable=False),
            pa.field("event_id", pa.string(), nullable=False),
            pa.field("sequence", pa.int64(), nullable=False),
            pa.field("at", pa.timestamp("us", tz="UTC"), nullable=False),
            pa.field("day", pa.date32(), nullable=False),
            pa.field("variant_id", pa.string(), nullable=False),
        ]
    )
    assert read_hidden(run_dir) == result.hidden
    # The fingerprint covers the hidden layer too, so a row more or less gives another one.
    assert run_fingerprint(run_dir) != run_fingerprint(write_run(plain, tmp_path / "none"))


def test_times_come_back_in_utc_with_every_microsecond(tmp_path: Path) -> None:
    instant = at(DAY_ONE, 11) + timedelta(microseconds=123_457)
    requests = (Request("r1", instant, SIZE_8),)
    run_dir = write_run(run(two_size_store(requests=requests)), tmp_path)

    sale, outcome = read_observed(run_dir).sales[0], read_hidden(run_dir).outcomes[0]
    assert sale.at == outcome.at == instant
    assert sale.at.microsecond == 123_457
    assert sale.at.tzinfo is UTC
    assert type(sale.day) is date


def with_drops(result: RunResult, *store_ids: str) -> RunResult:
    drops = tuple(
        RangeDrop(
            result.manifest.run_id, store_id, "evening", 9, at(DAY_ONE, 18), DAY_ONE, "boot", "red"
        )
        for store_id in store_ids
    )
    return replace(result, hidden=replace(result.hidden, range_drops=drops))


def test_a_table_that_came_with_a_setting_has_a_file_only_with_rows(tmp_path: Path) -> None:
    plain, one = two_stores(), with_drops(two_stores(), "store-1")
    without, with_one = write_run(plain, tmp_path / "none"), write_run(one, tmp_path / "one")
    assert not table_path(without, *ONLY_WITH_ROWS).exists()
    assert pq.read_schema(table_path(with_one, *ONLY_WITH_ROWS)) == arrow_schema(RangeDrop)
    assert read_hidden(without) == plain.hidden
    assert read_hidden(with_one) == one.hidden
    name = "hidden/synthetic_hidden_range_drops.parquet"
    assert name not in read_manifest(without)["tables"]
    assert read_manifest(with_one)["tables"][name] == 1

    # Its rows are in the fingerprint, whoever writes or reads them.
    both = write_run(with_drops(two_stores(), "store-0", "store-1"), tmp_path / "both")
    codes = [run_fingerprint(run_dir) for run_dir in (without, with_one, both)]
    assert len(set(codes)) == 3
    assert run_fingerprint(both, jobs=2) == codes[2]


def test_a_table_that_came_with_a_setting_is_missed_when_its_file_is_lost(tmp_path: Path) -> None:
    run_dir = write_run(with_drops(two_stores(), "store-0"), tmp_path)
    table_path(run_dir, *ONLY_WITH_ROWS).unlink()
    for read in (read_hidden, run_fingerprint):
        with pytest.raises(FileNotFoundError, match="range_drops"):
            read(run_dir)


def test_so_is_an_observed_table_that_came_with_a_setting(tmp_path: Path) -> None:
    plain = two_stores()
    moment = at(DAY_ONE, 10)
    rows = tuple(
        ObservedAnswer(
            "run-1", name, "obs-000001", 1, moment, moment, DAY_ONE, "po-1", SIZE_8, more_from
        )
        for name, more_from in (("store-0", DAY_ONE), ("store-1", None))
    )
    said = replace(plain, observed=replace(plain.observed, supplier_answers=rows))
    without, with_two = write_run(plain, tmp_path / "none"), write_run(said, tmp_path / "two")
    name = "observed/synthetic_observed_supplier_answers.parquet"
    assert not table_path(without, *ANSWERS).exists()
    assert name not in read_manifest(without)["tables"]
    assert read_observed(without) == plain.observed
    assert pq.read_schema(table_path(with_two, *ANSWERS)) == arrow_schema(ObservedAnswer)
    assert read_manifest(with_two)["tables"][name] == 2
    assert read_observed(with_two) == said.observed
    assert run_fingerprint(with_two) != run_fingerprint(without)
    table_path(with_two, *ANSWERS).unlink()
    with pytest.raises(FileNotFoundError, match="supplier_answers"):
        read_observed(with_two)


# --- What is on disk ---


def test_each_layer_has_its_own_folder_and_every_table_file_says_synthetic(tmp_path: Path) -> None:
    run_dir = write_run(two_stores(), tmp_path)

    expected = {
        table_path(run_dir, layer, table) for layer in LAYERS for table in with_a_file(layer)
    }
    found = {path for path in run_dir.rglob("*") if path.is_file()}
    assert found == expected | {run_dir / "manifest.json"}
    assert all("synthetic" in path.name for path in expected)


def test_nothing_hidden_is_named_in_the_observed_folder(tmp_path: Path) -> None:
    def columns(layer: str) -> set[str]:
        return {field.name for row_type in row_types(layer).values() for field in fields(row_type)}

    hidden_columns = columns("hidden") - columns("observed")
    hidden_tables = set(row_types("hidden")) - set(row_types("observed"))
    assert {"first_choice", "fulfilled_variant", "physical_units", "cause"} <= hidden_columns

    run_dir = write_run(two_stores(), tmp_path)
    files = list((run_dir / "observed").iterdir())
    assert files
    for path in files:
        assert "hidden" not in path.name
        assert path.stem.removeprefix("synthetic_observed_") not in hidden_tables
        assert not set(pq.read_schema(path).names) & hidden_columns


def test_a_table_without_rows_still_has_a_file_with_its_columns(tmp_path: Path) -> None:
    result = run(two_size_store())
    run_dir = write_batches(result, tmp_path)

    for layer in LAYERS:
        for table, row_type in with_a_file(layer).items():
            assert pq.read_schema(table_path(run_dir, layer, table)) == arrow_schema(row_type)
    assert read_observed(run_dir) == ObservedLog()
    assert read_hidden(run_dir) == HiddenLog()


def test_each_store_is_one_row_group_in_every_table_it_has_rows_in(tmp_path: Path) -> None:
    result = two_stores()
    run_dir = write_run(result, tmp_path)

    groups_seen = set()
    for layer, log in (("observed", result.observed), ("hidden", result.hidden)):
        for table in with_a_file(layer):
            stores = {row.store_id for row in getattr(log, table)}
            groups = pq.ParquetFile(table_path(run_dir, layer, table)).num_row_groups
            assert groups == len(stores), table
            groups_seen.add(groups)
    assert {1, 2} <= groups_seen


def test_the_manifest_keeps_the_run_settings_and_counts_every_table(tmp_path: Path) -> None:
    result = two_stores()
    run_dir = write_run(result, tmp_path)

    counts = {
        f"{layer}/synthetic_{layer}_{table}.parquet": len(getattr(log, table))
        for layer, log in (("observed", result.observed), ("hidden", result.hidden))
        for table in with_a_file(layer)
    }
    manifest = read_manifest(run_dir)
    assert manifest == {**asdict(result.manifest), "tables": counts}
    assert (run_dir / "manifest.json").read_text() == (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )


# --- What is refused when writing ---


def test_a_run_is_never_written_over_another(tmp_path: Path) -> None:
    result = two_stores()
    run_dir = write_run(result, tmp_path)
    with pytest.raises(ValueError, match="run-1 already exists"):
        write_run(run(another_store()), tmp_path)
    assert read_observed(run_dir) == result.observed


@pytest.mark.parametrize("run_id", ["", ".", "..", "../elsewhere", "a/b"])
def test_a_run_id_that_is_not_a_plain_folder_name_is_refused(tmp_path: Path, run_id: str) -> None:
    with pytest.raises(ValueError, match="folder name"), RunWriter(tmp_path / "root", run_id):
        pass
    assert not any(tmp_path.iterdir())


def test_a_manifest_from_another_run_is_refused(tmp_path: Path) -> None:
    with RunWriter(tmp_path, "run-1") as writer, pytest.raises(ValueError, match="run-2"):
        writer.finish(two_stores(run_id="run-2").manifest)


def with_first_sale(result: RunResult, **changes: object) -> ObservedLog:
    first, *others = result.observed.sales
    return replace(result.observed, sales=(replace(first, **changes), *others))


@pytest.mark.parametrize(
    ("column", "value"),
    [
        ("at", datetime(2026, 3, 2, 16)),  # no time zone
        ("available_at", datetime(2026, 3, 2, 11, tzinfo=ZoneInfo("America/Toronto"))),
        ("day", datetime(2026, 3, 2, 16, tzinfo=UTC)),  # a time where a date belongs
        ("units", 1.5),  # Arrow would cut this down to 1
        ("units", True),
        ("units", None),  # only a "| None" field may be empty
        ("currency", 7),
    ],
)
def test_a_value_that_would_be_stored_wrongly_is_refused(
    tmp_path: Path, column: str, value: object
) -> None:
    result = two_stores()
    broken = with_first_sale(result, **{column: value})
    with pytest.raises(ValueError, match=rf"ObservedSale\.{column}"):
        write_batches(result, tmp_path, (broken, result.hidden))


@pytest.mark.parametrize("alternatives", [SIZE_9, [SIZE_9], (SIZE_9, None), (9,)])
def test_a_list_column_takes_only_a_tuple_of_text(tmp_path: Path, alternatives: object) -> None:
    result = two_stores()
    first, *others = result.hidden.outcomes
    broken = replace(result.hidden, outcomes=(replace(first, alternatives=alternatives), *others))
    with pytest.raises(ValueError, match=r"RequestOutcome\.alternatives"):
        write_batches(result, tmp_path, (result.observed, broken))


def test_a_refused_batch_leaves_no_rows_behind(tmp_path: Path) -> None:
    result = two_stores()
    first, *others = result.hidden.outcomes
    broken = replace(result.hidden, outcomes=(replace(first, at=datetime(2026, 3, 2)), *others))
    with RunWriter(tmp_path, "run-1") as writer:
        with pytest.raises(ValueError, match="UTC"):
            writer.write_batch(result.observed, broken)
        run_dir = writer.finish(result.manifest)
    assert read_observed(run_dir) == ObservedLog()


def test_rows_lost_while_splitting_a_run_by_store_are_noticed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # What would happen if a new table were added to the log and forgotten in for_store.
    result = two_stores()
    monkeypatch.setattr(HiddenLog, "for_store", lambda self, store_id: HiddenLog())
    with pytest.raises(ValueError, match="for_store"):
        write_run(result, tmp_path)
    assert not (tmp_path / "run-1" / "manifest.json").exists()


# --- What is refused when reading ---

READERS: dict[str, Callable[[Path], Log]] = {"observed": read_observed, "hidden": read_hidden}


def test_an_interrupted_run_has_no_manifest_and_is_not_read(tmp_path: Path) -> None:
    result = two_stores()
    with pytest.raises(KeyboardInterrupt), RunWriter(tmp_path, "run-1") as writer:
        writer.write_batch(result.observed, result.hidden)
        raise KeyboardInterrupt

    run_dir = tmp_path / "run-1"
    assert run_dir.is_dir()
    for read in (read_observed, read_hidden, read_manifest, run_fingerprint):
        with pytest.raises(ValueError, match="not finished"):
            read(run_dir)


def without_sequence(table: pa.Table) -> pa.Table:
    return table.drop_columns(["sequence"])


def with_an_extra_column(table: pa.Table) -> pa.Table:
    return table.append_column("surprise", pa.array([1] * table.num_rows, pa.int64()))


def with_sequence_as(column: pa.Field) -> Callable[[pa.Table], pa.Table]:
    def change(table: pa.Table) -> pa.Table:
        position = table.schema.get_field_index("sequence")
        return table.cast(table.schema.set(position, column))

    return change


def in_another_order(table: pa.Table) -> pa.Table:
    return table.select(list(reversed(table.column_names)))


@pytest.mark.parametrize("layer", list(LAYERS))
@pytest.mark.parametrize(
    ("change", "difference"),
    [
        (without_sequence, "sequence is missing"),
        (with_an_extra_column, "surprise is not expected"),
        (with_sequence_as(pa.field("sequence", pa.string(), nullable=False)), "sequence is string"),
        (with_sequence_as(pa.field("sequence", pa.int32(), nullable=False)), "sequence is int32"),
        (with_sequence_as(pa.field("sequence", pa.int64())), "sequence is int64, may be empty"),
        (in_another_order, "order"),
    ],
)
def test_a_file_whose_columns_are_not_as_expected_is_refused(
    tmp_path: Path, layer: str, change: Callable[[pa.Table], pa.Table], difference: str
) -> None:
    run_dir = write_run(two_stores(), tmp_path)
    path = table_path(run_dir, layer, next(iter(row_types(layer))))
    pq.write_table(change(pq.read_table(path)), path)

    with pytest.raises(ValueError, match=difference) as refusal:
        READERS[layer](run_dir)
    assert path.name in str(refusal.value)


@pytest.mark.parametrize("layer", list(LAYERS))
def test_a_missing_table_is_refused_by_name(tmp_path: Path, layer: str) -> None:
    run_dir = write_run(two_stores(), tmp_path)
    table = next(iter(row_types(layer)))
    table_path(run_dir, layer, table).unlink()
    with pytest.raises(FileNotFoundError, match=table):
        READERS[layer](run_dir)


def test_the_observed_layer_can_be_read_with_the_hidden_folder_gone(tmp_path: Path) -> None:
    result = two_stores()
    run_dir = write_run(result, tmp_path)
    (run_dir / "hidden").rename(tmp_path / "locked away")
    assert read_observed(run_dir) == result.observed


# --- The fingerprint ---


def test_the_same_case_under_two_run_ids_has_one_fingerprint(tmp_path: Path) -> None:
    first = run_fingerprint(write_run(two_stores("run-1"), tmp_path))
    assert first == run_fingerprint(write_run(two_stores("run-2"), tmp_path))
    assert len(first) == 64


def test_one_more_opening_unit_changes_the_fingerprint(tmp_path: Path) -> None:
    one = write_run(run(a_store_with_a_recount(1), run_id="run-1"), tmp_path)
    two = write_run(run(a_store_with_a_recount(2), run_id="run-2"), tmp_path)
    assert run_fingerprint(one) != run_fingerprint(two)


def test_the_order_stores_were_written_in_does_not_change_the_fingerprint(tmp_path: Path) -> None:
    result = two_stores()
    batches = [
        (result.observed.for_store(store_id), result.hidden.for_store(store_id))
        for store_id in ("store-0", "store-1")
    ]
    forward = write_batches(result, tmp_path / "forward", *batches)
    backward = write_batches(result, tmp_path / "backward", *reversed(batches))
    together = write_batches(result, tmp_path / "together", (result.observed, result.hidden))
    assert read_observed(forward) != read_observed(backward)
    assert run_fingerprint(forward) == run_fingerprint(backward) == run_fingerprint(together)


def test_several_workers_give_the_same_fingerprint_as_one(tmp_path: Path) -> None:
    # A run of a thousand stores is too long to read in one process. Each worker reads a part.
    result = two_stores()
    batches = [
        (result.observed.for_store(store_id), result.hidden.for_store(store_id))
        for store_id in ("store-0", "store-1")
    ]
    run_dir = write_batches(result, tmp_path, *batches)
    assert run_fingerprint(run_dir, jobs=2) == run_fingerprint(run_dir)


def test_a_store_written_in_two_pieces_has_the_same_fingerprint_with_several_workers(
    tmp_path: Path,
) -> None:
    # Two workers that each read half of a store's rows cannot give the code of the whole store.
    result = two_stores()
    halves = []
    for half in (slice(None, 1), slice(1, None)):
        for store_id in ("store-0", "store-1"):
            logs = (result.observed.for_store(store_id), result.hidden.for_store(store_id))
            halves.append(
                tuple(
                    replace(log, **{f.name: getattr(log, f.name)[half] for f in fields(log)})
                    for log in logs
                )
            )
    in_pieces = write_batches(result, tmp_path / "pieces", *halves)
    whole = write_run(result, tmp_path / "whole")
    assert read_observed(in_pieces) != read_observed(whole)
    assert run_fingerprint(in_pieces, jobs=2) == run_fingerprint(whole)


A_VALUE = {str: "", int: 0, bool: False, float: 0.0, datetime: at(DAY_ONE, 11), date: DAY_ONE}


def something_else(value: object, hint: object) -> object:
    """Another value that the same field could hold."""
    match value:
        case None:
            return next(A_VALUE[kind] for kind in get_args(hint) if kind in A_VALUE)
        case bool():
            return not value
        case int() | float():
            return value + 1
        case datetime():
            return value + timedelta(microseconds=1)
        case date():
            return value + timedelta(days=1)
        case tuple():
            return (*value, "another")
        case _:
            return f"{value}-changed"


def test_changing_any_one_value_in_either_layer_changes_the_fingerprint(tmp_path: Path) -> None:
    result = two_stores()
    seen = {"unchanged": run_fingerprint(write_run(result, tmp_path / "unchanged"))}
    for layer in LAYERS:
        log = getattr(result, layer)
        for table, row_type in row_types(layer).items():
            if not getattr(log, table):
                continue  # nothing in this case fills the table
            *others, last = getattr(log, table)
            hints = get_type_hints(row_type)
            for column in (field.name for field in fields(row_type) if field.name != "run_id"):
                new_value = something_else(getattr(last, column), hints[column])
                changed_row = replace(last, **{column: new_value})
                logs = {"observed": result.observed, "hidden": result.hidden}
                logs[layer] = replace(log, **{table: (*others, changed_row)})
                name = f"{layer}.{table}.{column}"
                batch = (logs["observed"], logs["hidden"])
                seen[name] = run_fingerprint(write_batches(result, tmp_path / name, batch))
    assert "hidden.outcomes.fulfilled_variant" in seen
    assert len(set(seen.values())) == len(seen)


# --- Straight to disk, one store at a time ---


def test_a_run_written_store_by_store_equals_the_same_run_saved_whole(tmp_path: Path) -> None:
    scenarios = [two_size_store(store=FixtureStore(store_id="store-1")), two_size_store()]
    whole = run_batch(run_id="whole", seed=1, scenarios=scenarios, code_revision="test")
    saved_whole = write_run(whole, tmp_path)

    streamed = run_to_disk(
        run_id="streamed", seed=1, scenarios=scenarios, root=tmp_path, code_revision="test"
    )

    assert streamed == tmp_path / "streamed"
    assert run_fingerprint(streamed) == run_fingerprint(saved_whole)
    assert read_observed(streamed).sales[0].run_id == "streamed"
    whole_manifest, streamed_manifest = read_manifest(saved_whole), read_manifest(streamed)
    assert streamed_manifest["tables"] == whole_manifest["tables"]
    assert streamed_manifest["scenario"] == whole_manifest["scenario"]
