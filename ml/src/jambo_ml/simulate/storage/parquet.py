"""Saving a run to Parquet files, and reading it back.

Parquet is a file format for tables. It is small on disk and it stores the type of every
column. One run is one folder:

    <root>/<run_id>/manifest.json
    <root>/<run_id>/observed/synthetic_observed_<table>.parquet
    <root>/<run_id>/hidden/synthetic_hidden_<table>.parquet

The two layers never share a file or a folder. A forecast is given the observed folder and
nothing else. That rules out manifest.json too: it holds the seed and hidden row counts.

No table or column is named in this file. They are worked out from the row classes in
simulate/observations/, so a new table or column is saved without any change here.
"""

import json
from collections.abc import Iterator, Sequence
from dataclasses import asdict, fields
from datetime import UTC, date, datetime
from hashlib import sha256
from pathlib import Path
from types import NoneType, TracebackType, UnionType
from typing import Self, Union, get_args, get_origin, get_type_hints

import pyarrow as pa
import pyarrow.parquet as pq

from jambo_ml.simulate.core.clock import is_utc
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.manifest import RunManifest
from jambo_ml.simulate.core.run import RunResult, run_manifest, run_stores
from jambo_ml.simulate.observations.hidden import HiddenLog
from jambo_ml.simulate.observations.observed import ObservedLog

_MANIFEST = "manifest.json"
_LAYERS: dict[str, type] = {"observed": ObservedLog, "hidden": HiddenLog}

# How each kind of field is stored. Times keep every microsecond.
_ARROW_TYPES: dict[object, pa.DataType] = {
    str: pa.string(),
    int: pa.int64(),
    bool: pa.bool_(),
    float: pa.float64(),
    datetime: pa.timestamp("us", tz="UTC"),
    date: pa.date32(),
    tuple[str, ...]: pa.list_(pa.field("element", pa.string(), nullable=False)),
}


def arrow_schema(row_type: type) -> pa.Schema:
    """The columns a row class is stored as, in the order of its fields.

    A column may hold "nothing" only when its field says so with "| None". A field of a type
    not listed above is refused: guessing how to store it could change its values.
    """
    columns = []
    for name, (kind, optional) in _kinds(row_type).items():
        if kind not in _ARROW_TYPES:
            raise TypeError(f"{row_type.__name__}.{name} is a {kind}, which has no storage rule")
        columns.append(pa.field(name, _ARROW_TYPES[kind], nullable=optional))
    return pa.schema(columns)


def _kinds(row_type: type) -> dict[str, tuple[object, bool]]:
    """Each field's type without its "| None", and whether it had one."""
    hints = get_type_hints(row_type)
    kinds = {}
    for field in fields(row_type):
        kind, optional = hints[field.name], False
        if get_origin(kind) in (UnionType, Union) and NoneType in get_args(kind):
            others = [part for part in get_args(kind) if part is not NoneType]
            if len(others) == 1:
                kind, optional = others[0], True
        kinds[field.name] = (kind, optional)
    return kinds


# One batch as it goes into the files: the rows of each table that has any, by layer and table.
type BatchTables = dict[tuple[str, str], pa.Table]


def batch_tables(observed: ObservedLog, hidden: HiddenLog) -> BatchTables:
    """One batch, usually one store, as the columns its files hold. Every value is checked here.

    The tables are small to hand from one process to another, which the rows are not.
    """
    batch = {}
    for layer, log in (("observed", observed), ("hidden", hidden)):
        for table, row_type in _tables(_LAYERS[layer]).items():
            if rows := getattr(log, table):
                batch[layer, table] = _to_arrow(row_type, rows)
    return batch


class RunWriter:
    """Writes one run, a batch at a time, so only one batch has to fit in memory.

        with RunWriter(root, "run-1") as writer:
            writer.write_batch(observed, hidden)  # once per store
            run_dir = writer.finish(manifest)

    finish writes the manifest last. A folder without a manifest is therefore a run that was
    interrupted, and the read functions refuse it.
    """

    def __init__(self, root: Path, run_id: str) -> None:
        if run_id in ("", ".", "..") or Path(run_id).name != run_id:
            raise ValueError(f"A run id is used as a folder name, which {run_id!r} cannot be")
        self.run_id = run_id
        self.run_dir = root / run_id
        self._writers: dict[tuple[str, str], pq.ParquetWriter] = {}
        self.row_counts: dict[tuple[str, str], int] = {}  # by layer and table, so far

    def __enter__(self) -> Self:
        self.run_dir.parent.mkdir(parents=True, exist_ok=True)
        try:
            self.run_dir.mkdir()
        except FileExistsError:
            raise ValueError(
                f"{self.run_dir} already exists. A run is never written over: use a new run id"
            ) from None
        # Every file is opened now, so a table that never gets a row still has its file.
        for layer, log_type in _LAYERS.items():
            (self.run_dir / layer).mkdir()
            for table, row_type in _tables(log_type).items():
                path = _table_path(self.run_dir, layer, table)
                self._writers[layer, table] = pq.ParquetWriter(path, arrow_schema(row_type))
                self.row_counts[layer, table] = 0
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self._close_files()

    def write_batch(self, observed: ObservedLog, hidden: HiddenLog) -> None:
        """Add one batch, usually one store, to the files of every table it has rows for."""
        # Every table is converted before any is written, so a refused row leaves nothing behind.
        self.write_tables(batch_tables(observed, hidden))

    def write_tables(self, batch: BatchTables) -> None:
        """Add one batch that batch_tables has already converted, perhaps in another process."""
        for key, rows in batch.items():
            # Parquet stores rows in groups that can be read one at a time. A batch is one group.
            self._writers[key].write_table(rows, row_group_size=rows.num_rows)
            self.row_counts[key] += rows.num_rows

    def finish(self, manifest: RunManifest) -> Path:
        """Close the files, write the manifest and return the run's folder."""
        if manifest.run_id != self.run_id:
            raise ValueError(f"The manifest of {manifest.run_id} cannot finish {self.run_id}")
        counts = {
            _table_path(self.run_dir, *key).relative_to(self.run_dir).as_posix(): count
            for key, count in self.row_counts.items()
        }
        text = json.dumps({**asdict(manifest), "tables": counts}, indent=2, sort_keys=True)
        self._close_files()
        # Renaming a file happens all at once, so there is never half a manifest.
        unfinished = self.run_dir / f"{_MANIFEST}.part"
        unfinished.write_text(text + "\n", encoding="utf-8")
        unfinished.rename(self.run_dir / _MANIFEST)
        return self.run_dir

    def _close_files(self) -> None:
        for writer in self._writers.values():
            writer.close()


def write_run(result: RunResult, root: Path) -> Path:
    """Save a finished run, one batch per store in id order, and return its folder."""
    logs = {"observed": result.observed, "hidden": result.hidden}
    tables = {
        (layer, table): getattr(log, table)
        for layer, log in logs.items()
        for table in _tables(type(log))
    }
    with RunWriter(root, result.manifest.run_id) as writer:
        for store_id in sorted({row.store_id for rows in tables.values() for row in rows}):
            batch = {layer: log.for_store(store_id) for layer, log in logs.items()}
            writer.write_batch(batch["observed"], batch["hidden"])
        # for_store names its tables by hand. A table forgotten there would vanish silently.
        for (layer, table), rows in tables.items():
            written = writer.row_counts[layer, table]
            if written != len(rows):
                raise ValueError(
                    f"The {layer} table {table} has {len(rows)} rows, but for_store gave "
                    f"{written} of them. Is the table missing from for_store?"
                )
        return writer.finish(result.manifest)


def run_to_disk(
    *,
    run_id: str,
    seed: int,
    scenarios: Sequence[StoreScenario],
    root: Path,
    code_revision: str | None = None,
) -> Path:
    """Run the stores one at a time and save each as soon as it ends. Returns the run's folder.

    This is how a large run is made: only one store's rows are in memory at any moment.
    """
    with RunWriter(root, run_id) as writer:
        for observed, hidden in run_stores(run_id=run_id, scenarios=scenarios):
            writer.write_batch(observed, hidden)
        return writer.finish(
            run_manifest(run_id=run_id, seed=seed, scenarios=scenarios, code_revision=code_revision)
        )


def read_observed(run_dir: Path) -> ObservedLog:
    """The observed layer of a saved run. This is the only part a forecast may read."""
    return ObservedLog(**_read_layer(run_dir, "observed"))


def read_hidden(run_dir: Path) -> HiddenLog:
    """The hidden layer of a saved run: the truth, for checking and scoring only."""
    return HiddenLog(**_read_layer(run_dir, "hidden"))


def read_manifest(run_dir: Path) -> dict[str, object]:
    """The settings of a saved run, with the number of rows in each file under "tables"."""
    path = run_dir / _MANIFEST
    if not path.is_file():
        raise ValueError(f"{run_dir} has no {_MANIFEST}, so the run was not finished")
    return json.loads(path.read_text(encoding="utf-8"))


def run_fingerprint(run_dir: Path) -> str:
    """A short code for everything in both layers of a run, except its run id.

    Two runs of the same case have the same fingerprint. One changed value anywhere gives a
    different one. It is worked out from the values, because the bytes of a Parquet file can
    change with the version of the library that wrote it.
    """
    read_manifest(run_dir)
    whole = sha256()
    for layer, log_type in _LAYERS.items():
        for table, row_type in _tables(log_type).items():
            columns = [field.name for field in fields(row_type) if field.name != "run_id"]
            # One code per store, put together in store id order, so that the order the stores
            # were written in does not matter. The order of rows within a store does.
            stores = {}
            for row in _read_rows(run_dir, layer, table, row_type):
                values = [getattr(row, column) for column in columns]
                line = json.dumps(values, default=_date_as_text) + "\n"
                stores.setdefault(row.store_id, sha256()).update(line.encode())
            codes = [(store_id, stores[store_id].hexdigest()) for store_id in sorted(stores)]
            whole.update((json.dumps([layer, table, columns, codes]) + "\n").encode())
    return whole.hexdigest()


def _date_as_text(value: object) -> str:
    if isinstance(value, date):  # a datetime is a kind of date
        return value.isoformat()
    raise TypeError(f"{value!r} has no place in a fingerprint")


def _tables(log_type: type) -> dict[str, type]:
    """The tables of a layer, each with the class of its rows."""
    hints = get_type_hints(log_type)
    return {field.name: get_args(hints[field.name])[0] for field in fields(log_type)}


def _table_path(run_dir: Path, layer: str, table: str) -> Path:
    return run_dir / layer / f"synthetic_{layer}_{table}.parquet"


def _to_arrow(row_type: type, rows: Sequence[object]) -> pa.Table:
    schema = arrow_schema(row_type)
    columns = []
    for name, (kind, optional) in _kinds(row_type).items():
        values = [getattr(row, name) for row in rows]
        _check_values(f"{row_type.__name__}.{name}", kind, optional, values)
        columns.append(pa.array(values, schema.field(name).type))
    return pa.Table.from_arrays(columns, schema=schema)


def _check_values(name: str, kind: object, optional: bool, values: Sequence[object]) -> None:
    """Refuse any value that is not what its field promises.

    Arrow would quietly change some of them: 1.5 units becomes 1, a time becomes a date, and
    a time with no zone is taken to be UTC.
    """
    present = [value for value in values if value is not None]
    if len(present) < len(values) and not optional:
        raise ValueError(f"{name} is None in a row, and the field does not allow it")

    if kind == tuple[str, ...]:
        _check_types(name, tuple, present)
        _check_types(name, str, [part for value in present for part in value])
    else:
        _check_types(name, kind, present)
    if kind is datetime:
        for value in present:
            if not is_utc(value):
                raise ValueError(f"{name} needs a UTC time, not {value!r}")


def _check_types(name: str, kind: type, values: Sequence[object]) -> None:
    for found in {type(value) for value in values}:
        # Python counts True as a whole number and a time as a date. Here they are not.
        same = found is kind or (issubclass(found, kind) and found not in (bool, datetime))
        if not same and not (kind is float and found is int):
            raise ValueError(f"{name} should hold {kind.__name__}, not {found.__name__}")


def _read_layer(run_dir: Path, layer: str) -> dict[str, tuple[object, ...]]:
    read_manifest(run_dir)
    return {
        table: tuple(_read_rows(run_dir, layer, table, row_type))
        for table, row_type in _tables(_LAYERS[layer]).items()
    }


def _read_rows(run_dir: Path, layer: str, table: str, row_type: type) -> Iterator[object]:
    """The rows of one table in the order they were written, with one group in memory at a time."""
    path = _table_path(run_dir, layer, table)
    if not path.is_file():
        raise FileNotFoundError(f"The {layer} table {table} is missing: there is no {path}")
    kinds = _kinds(row_type)
    with pq.ParquetFile(path) as file:
        _check_schema(path, file.schema_arrow, arrow_schema(row_type))
        for group in range(file.num_row_groups):
            rows = file.read_row_group(group)
            columns = [_to_python(rows.column(name), kind) for name, (kind, _) in kinds.items()]
            for values in zip(*columns, strict=True):
                yield row_type(**dict(zip(kinds, values, strict=True)))


def _to_python(column: pa.ChunkedArray, kind: object) -> list[object]:
    """A column as the kind of values the row class holds."""
    values = column.to_pylist()
    if kind is datetime:
        return [None if value is None else value.replace(tzinfo=UTC) for value in values]
    if kind == tuple[str, ...]:
        return [None if value is None else tuple(value) for value in values]
    return values


def _check_schema(path: Path, found: pa.Schema, expected: pa.Schema) -> None:
    """Refuse a file whose columns are not exactly the ones the row class has today."""
    problems = [f"{name} is missing" for name in expected.names if name not in found.names]
    problems += [f"{name} is not expected" for name in found.names if name not in expected.names]
    if not problems and found.names != expected.names:
        problems = [f"the order is {found.names}, not {expected.names}"]
    if not problems:
        problems = [
            f"{column.name} is {_describe(column)}, not {_describe(wanted)}"
            for column, wanted in zip(found, expected, strict=True)
            if not column.equals(wanted)
        ]
    if problems:
        raise ValueError(f"{path} does not have the expected columns: {'; '.join(problems)}")


def _describe(column: pa.Field) -> str:
    return f"{column.type}, {'may be empty' if column.nullable else 'never empty'}"
