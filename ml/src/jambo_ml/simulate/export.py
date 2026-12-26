"""The export: what the stores' own systems showed at one moment, in a folder by itself.

    uv run python -m jambo_ml.simulate.export --run <a run's name or folder> \\
        --as-of 2026-06-01T00:00:00Z --out <a new folder>

In a run's folder the truth lies right next to what a store could see. A model that is pointed
at the wrong file there learns the answers. So a model is given an export and never a run:

    <out>/export.json
    <out>/observed/synthetic_observed_<table>.parquet

- An export has the rows that were available strictly before the moment, and only the columns in
  EXPORTED. Without a moment it has every row of the run.
- It has no hidden table, no manifest and no run report. Nothing in it says how the stores were
  made or which run they come from. The usual name of a run has the seed in it, and with the
  seed anybody who has this code can make the hidden layer again. So the name is printed on the
  screen and not written down, and the export's folder may not be named after it either.
- Two exports can still give each other away, when their runs were made from one seed. See
  made_from_one_seed. ml/docs/leak-audit-2026-12-27.md has the rules for seeds.

The files have the names and the place they have in a run, so weekly.py reads an export as it
reads a run. An export and a cutoff in weekly.py follow one rule, observed_table.
"""

import argparse
import json
import re
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Final

import polars as pl
import pyarrow.parquet as pq

from jambo_ml.paths import DATA_DIR
from jambo_ml.simulate.core.clock import is_utc
from jambo_ml.simulate.storage.parquet import read_manifest
from jambo_ml.simulate.weekly import observed_table

RUNS_DIR = DATA_DIR / "synthetic_v1"

_NOTE: Final = "export.json"
_ABOUT: Final = (
    "This is generated data. A program made up these stores and played through their days. "
    "No row describes a real store, product or person."
)
# It does not use the word seed, so that a search for that word in an export finds only leaks.
_WARNING: Final = (
    "Every run is generated from a starting number. Exports of two runs made from the same "
    "starting number must never be given to the same model, or be on both sides of a split "
    "between training and testing. The same shoppers walk in at the same microsecond in both "
    "runs, so a sale that is in one and not in the other shows a shopper who left with nothing. "
    "A run for testing needs a large random starting number (128 random bits), because a small "
    "one can be found by trying numbers until the stores table matches."
)

# Every column an export may hold. A column that is not here does not get in, and a test fails
# until somebody has put it here or in LEFT_OUT. Before adding one, ask two things: could a real
# store see it, and could its value give away something hidden, or later than the row itself?
#
# Three columns are about days still to come, and that is allowed. A store knows its own plans
# (catalog.launch_day), what a supplier promised (purchase_orders.promised_day) and when a bill
# is due (postings.due_day). When a delivery really comes is hidden, and is not here.
#
# Being on this list does not make a column something to learn from. That is FEATURE_ALLOWLIST in
# observations/features.py. style_id above all must never be a feature across stores: style-7 in
# one store has nothing to do with style-7 in another. Runs made before the world's e9d8ea3 gave
# one style number the same hidden trend in every store (world/lifecycle.py).
EXPORTED: Final[Mapping[str, Sequence[str]]] = {
    "sales": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "variant_id",
        "units",
        "paid_cents",
        "currency",
        "discount_bps",
    ),
    "snapshots": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "variant_id",
        "recorded_units",
    ),
    "adjustments": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "variant_id",
        "delta_units",
    ),
    "catalog": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "variant_id",
        "style_id",
        "color",
        "size",
        "size_index",
        "supplier_id",
        "launch_day",
        "cost_cents",
        "list_price_cents",
    ),
    "opening_stock": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "variant_id",
        "recorded_units",
    ),
    "purchase_orders": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "order_id",
        "variant_id",
        "supplier_id",
        "units",
        "unit_cost_cents",
        "promised_day",
    ),
    "receipts": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "delivery_id",
        "order_id",
        "variant_id",
        "received_units",
        "cancelled_units",
    ),
    "price_changes": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "variant_id",
        "price_cents",
        "discount_bps",
    ),
    "postings": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "kind",
        "reference",
        "cents",
        "due_day",
    ),
    "cash": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "cash_cents",
        "payable_cents",
    ),
    "returns": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "sale_id",
        "variant_id",
        "refund_cents",
        "restocked",
    ),
    "stores": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "timezone",
        "currency",
        "open_hour",
        "close_hour",
    ),
    "store_days": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "opens_at",
        "closes_at",
        "is_open",
    ),
}

# The observed columns that an export leaves out on purpose. To leave out a whole table, name
# all its columns here.
#
# run_id: a store has no such thing, and the usual run id has the seed in it.
LEFT_OUT: Final[Mapping[str, Sequence[str]]] = {
    "sales": ("run_id",),
    "snapshots": ("run_id",),
    "adjustments": ("run_id",),
    "catalog": ("run_id",),
    "opening_stock": ("run_id",),
    "purchase_orders": ("run_id",),
    "receipts": ("run_id",),
    "price_changes": ("run_id",),
    "postings": ("run_id",),
    "cash": ("run_id",),
    "returns": ("run_id",),
    "stores": ("run_id",),
    "store_days": ("run_id",),
}


def export_run(run_dir: Path, out: Path, *, as_of: datetime | None = None) -> Path:
    """Write what the stores' systems showed just before as_of to the new folder out.

    The rows go from file to file without all being in memory. The folder only gets its name
    when everything is in it, so half an export cannot be mistaken for a whole one.
    """
    if out.exists():
        raise ValueError(f"{out} already exists. An export is never written over anything")
    if out.resolve().is_relative_to(run_dir.resolve()):
        raise ValueError(f"{out} is inside the run {run_dir}, next to what an export leaves out")
    _check_name(run_dir, out.name)
    _check_columns(run_dir)
    if as_of is not None:
        _check_moment(run_dir, as_of)

    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".unfinished-export-", dir=out.parent) as folder:
        work = Path(folder) / "export"
        (work / "observed").mkdir(parents=True)
        for table, columns in EXPORTED.items():
            observed_table(run_dir, table, as_of).select(columns).sink_parquet(_path(work, table))
        note = {
            "about": _ABOUT,
            "warning": _WARNING,
            "as_of": None if as_of is None else _in_words(as_of),
            "fingerprint": export_fingerprint(work),
            "tables": {
                table: {"rows": pq.read_metadata(_path(work, table)).num_rows, "columns": columns}
                for table, columns in EXPORTED.items()
            },
        }
        (work / _NOTE).write_text(json.dumps(note, indent=2) + "\n", encoding="utf-8")
        work.rename(out)
    return out


def export_fingerprint(export_dir: Path) -> str:
    """A short code for every value in the exported tables. One changed value gives another code.

    It is worked out from the values as text, because the bytes of a Parquet file can change
    with the version of the library that wrote it.
    """
    whole = sha256()
    for table in EXPORTED:
        with pq.ParquetFile(_path(export_dir, table)) as file:
            whole.update((json.dumps([table, file.schema_arrow.names]) + "\n").encode())
            for batch in file.iter_batches():
                # Text gets quotes, so that an empty text and a missing one stay different.
                lines = pl.DataFrame(batch).write_csv(
                    include_header=False,
                    quote_style="non_numeric",
                    datetime_format="%Y-%m-%dT%H:%M:%S%.6fZ",
                    date_format="%Y-%m-%d",
                )
                whole.update(lines.encode())
    return whole.hexdigest()


def made_from_one_seed(one: Path, other: Path) -> bool:
    """Whether two exports hold stores that were generated from the same seed.

    Call it before two exports go to one model, or to the two sides of a split. An export does
    not know its seed, but one seed gives a store the same products every time, whatever the
    first day, the length and the settings of the run. Two seeds agreeing on the supplier, the
    cost and the price of even one style by accident is next to impossible. Two exports of one
    run, made at two moments, have one seed too. Only stores with a catalog can be compared.
    """
    product = ["store_id", "style_id", "supplier_id", "cost_cents", "list_price_cents"]
    left, right = (observed_table(folder, "catalog").select(product) for folder in (one, other))
    return not left.join(right, on=product, how="semi").head(1).collect().is_empty()


def _path(folder: Path, table: str) -> Path:
    return folder / "observed" / f"synthetic_observed_{table}.parquet"


def _check_name(run_dir: Path, name: str) -> None:
    """Refuse a folder name that says which run this is, or a run that was not finished."""
    manifest = read_manifest(run_dir)
    report = run_dir / "run_report.json"
    # The fingerprint is only looked up. Working it out takes a minute for a large run, and who
    # has it without the report has done that already.
    made = json.loads(report.read_text(encoding="utf-8")) if report.is_file() else {}
    names = [run_dir.name, manifest["run_id"], made.get("fingerprint"), "seed"]
    seed_in_name = re.search(rf"(?<!\d){manifest['seed']}(?!\d)", name)
    if seed_in_name or any(text and text.lower() in name.lower() for text in names):
        raise ValueError(
            f"{name!r} cannot be the name of the folder: it has the name, the seed or the "
            "fingerprint of the run in it. With those anybody can make the hidden layer again"
        )


def _check_columns(run_dir: Path) -> None:
    """Refuse a run that lacks something on the list, as one made by older code can."""
    missing = []
    for table, columns in EXPORTED.items():
        if not _path(run_dir, table).is_file():
            missing.append(table)
            continue
        there = pq.read_schema(_path(run_dir, table)).names
        missing += [f"{table}.{column}" for column in columns if column not in there]
    if missing:
        raise ValueError(
            f"{run_dir} was made by older code: it does not have {', '.join(missing)}. "
            "Make the run again"
        )


def _check_moment(run_dir: Path, as_of: datetime) -> None:
    """Refuse a moment the run says nothing about: before the first opening, or after the end."""
    if not is_utc(as_of):
        raise ValueError(f"The moment has to be a UTC time, not {as_of!r}")
    if observed_table(run_dir, "stores", as_of).head(1).collect().is_empty():
        raise ValueError(f"At {_in_words(as_of)} no store had opened yet, so there is no export")
    last_openings = (
        observed_table(run_dir, "store_days").group_by("store_id").agg(pl.col("opens_at").max())
    )
    first_to_end = last_openings.select(pl.col("opens_at").min()).collect().item()
    # A run stops after its last evening. From the next opening on, a store would have rows that
    # the run does not have. Two openings are never less than 23 hours apart, which is what they
    # are on the night the clocks go forward.
    reaches = first_to_end + timedelta(hours=23)
    if as_of > reaches:
        raise ValueError(
            f"The run ends before {_in_words(as_of)}. The last moment it can say something "
            f"about is {_in_words(reaches)}. Leave the moment out to export the whole run"
        )


def _in_words(moment: datetime) -> str:
    """A UTC time as text, for example 2026-06-01T00:00:00Z."""
    return moment.astimezone(UTC).isoformat().replace("+00:00", "Z")


# --- The command ---


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m jambo_ml.simulate.export",
        description="Export what generated stores could see at one moment, with nothing hidden. "
        "Give a model an export, and never the folder of a run.",
    )
    parser.add_argument(
        "--run", required=True, help="a folder in ml/data/synthetic_v1/, or a path to a run"
    )
    parser.add_argument(
        "--as-of",
        help="the moment in UTC, for example 2026-06-01T00:00:00Z. Only rows the stores had "
        "strictly before it are exported. Left out, the whole run is",
    )
    parser.add_argument(
        "--out",
        type=Path,
        required=True,
        help="the new folder. Its name may not have the name or the seed of the run in it",
    )
    given = parser.parse_args(argv)
    try:
        run_dir = _find_run(given.run)
        as_of = None if given.as_of is None else datetime.fromisoformat(given.as_of)
        out = export_run(run_dir, given.out, as_of=as_of)
    except ValueError as error:
        parser.error(str(error))
    print(_summary(run_dir, out))
    return 0


def _find_run(run: str) -> Path:
    for folder in (RUNS_DIR / run, Path(run)):
        if folder.is_dir():
            return folder
    raise ValueError(f"There is no run called {run} in {RUNS_DIR}, and no folder at that path")


def _summary(run_dir: Path, out: Path) -> str:
    """The few lines the command prints. The run's name is here and not in the export."""
    note = json.loads((out / _NOTE).read_text(encoding="utf-8"))
    return "\n".join(
        [
            f"Exported {run_dir}",
            f"  As of: {note['as_of'] or 'the end of the run, late entries included'}",
            f"  Folder: {out}",
            *(f"  {table}: {about['rows']:,} rows" for table, about in note["tables"].items()),
            f"  Fingerprint: {note['fingerprint']}",
        ]
    )


if __name__ == "__main__":
    sys.exit(main())
