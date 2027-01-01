"""The export: what the stores' own systems showed at one moment, in a folder by itself.

    uv run python -m jambo_ml.simulate.export --run <a run's name or folder> \\
        --as-of 2026-06-01T00:00:00Z --out <a new folder>

In a run's folder the truth lies right next to what a store could see. A model that is pointed
at the wrong file there learns the answers. So a model is given an export and never a run:

    <out>/export.json
    <out>/observed/synthetic_observed_<table>.parquet

- An export has the rows that were available strictly before the moment, and only the columns in
  EXPORTED and EXPORTED_WITH_ROWS. Without a moment it has every row of the run.
- A run with an adviser who was told of every request is a diagnosis, and is never exported.
- It has no hidden table, no manifest and no run report. Nothing in it says how the stores were
  made or which run they come from. The usual name of a run has the seed in it, and with the
  seed anybody who has this code can make the hidden layer again. So the name is printed on the
  screen and not written down, and neither the export's folder nor one above it may be named
  after it.
- Two exports can still give each other away, when their runs were made from one seed. So each
  one has a code for its seed, and made_from_one_seed compares them.
  ml/docs/leak-audit-2026-12-27.md has the rules for seeds.

The files have the names and the place they have in a run, so weekly.py reads an export as it
reads a run. An export and a cutoff in weekly.py follow one rule, observed_table.
"""

import argparse
import json
import re
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime, timedelta
from hashlib import pbkdf2_hmac, sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Final

import polars as pl
import pyarrow.parquet as pq

from jambo_ml.paths import DATA_DIR
from jambo_ml.simulate.core.clock import is_utc
from jambo_ml.simulate.storage.parquet import read_manifest
from jambo_ml.simulate.weekly import observed_table
from jambo_ml.simulate.world.adviser import DIAGNOSIS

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
    "made_from is a code for that number: exports with the same code have the same number. "
    "A run for testing needs a large random starting number (128 random bits), because a small "
    "one can be found by trying numbers until the stores table matches."
)

# How the code for the seed is worked out. Never change these: exports are compared by the code,
# so an old and a new export of one seed would then look like two seeds.
#
# Anybody who has this code can try seeds until the export's code comes out. That gives nothing
# new. Every export shows at least one open store, and its row in the stores table and its
# products confirm a guessed seed as well, in about 20 microseconds a guess. One round of SHA-256
# would be some 45 times faster than that, so there are 10,000 rounds, which take a hundred
# times longer. Trying seeds on the tables stays the easier way, and a seed of 128 random bits
# is safe from both. So there is no secret salt: everybody who compares exports would need the
# same one, and the tables would still confirm a guess without it.
_CODE_FOR: Final = b"jambo synthetic v1, the code for a seed"
_CODE_ROUNDS: Final = 10_000
_CODE_BYTES: Final = 8  # 3,000 seeds have a chance of 1 in 4 trillion that two codes are equal

# A name or a number of this many characters is not in a path by accident.
_LONG: Final = 8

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

# The same for tables that came with a setting. An export has a file for one only when it had a row
# by that moment. An empty file would say that rows are still to come.
EXPORTED_WITH_ROWS: Final[Mapping[str, Sequence[str]]] = {
    "price_list_changes": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "variant_id",
        "cost_cents",
        "list_price_cents",
    ),
    # A till asks why a pair is taken off the stock, and this is what was typed in. Only a shop
    # that writes off what breaks has a row.
    "write_offs": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "adjustment_id",
        "variant_id",
        "units",
        "reason",
    ),
    # The shop's notebook of what people asked for in vain. Only a shop that keeps one has a row.
    "request_notes": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "variant_id",
    ),
    # The adviser's own log: what it suggested and what the owner said. Only a shop with one has it.
    "advice_given": (
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "variant_id",
        "units",
        "why",
        "answer",
        "ordered",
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
    "price_list_changes": ("run_id",),
    "write_offs": ("run_id",),
    "request_notes": ("run_id",),
    "advice_given": ("run_id",),
    # The whole table: what a shop asks its brands is an email or a call, and in no till system.
    "brand_deals": (
        "run_id",
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "supplier_id",
        "kind",
        "variant_id",
        "units",
        "credit_cents",
        "agreed",
    ),
    # The whole table: what a rep showed is on paper.
    "passed_over": (
        "run_id",
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "instead_of",
        "style_id",
        "color",
        "supplier_id",
        "sizes",
        "launch_day",
        "cost_cents",
        "list_price_cents",
    ),
    # The whole table: a brand's offer is an email or a call, and in no till system.
    "supplier_offers": (
        "run_id",
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "offer_id",
        "supplier_id",
        "variant_id",
        "units_left",
        "unit_cost_cents",
        "until_day",
        "ordered",
    ),
    # The whole table. What a supplier says is usually an email and in no till system, and the
    # founders have not decided whether Jambo would be told. Its rows have the numbers of rows in
    # receipts, so nothing in an export shows that a table is missing.
    "supplier_answers": (
        "run_id",
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "order_id",
        "variant_id",
        "more_from_day",
    ),
    # The whole table. A shop has its schedule on paper or in a system of its own, and nobody has
    # decided whether Jambo would be told.
    "shifts": (
        "run_id",
        "store_id",
        "event_id",
        "sequence",
        "at",
        "available_at",
        "day",
        "person_id",
        "starts_at",
        "ends_at",
    ),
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
    # Where the folder really ends up, whatever links are on the way.
    _check_path(run_dir, out.parent.resolve() / out.name)
    seed = _seed_of(run_dir)
    _check_no_diagnosis(run_dir)
    _check_columns(run_dir)
    if as_of is not None:
        _check_moment(run_dir, as_of)

    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".unfinished-export-", dir=out.parent) as folder:
        work = Path(folder) / "export"
        (work / "observed").mkdir(parents=True)
        tables = {**EXPORTED, **_with_rows_by(run_dir, as_of)}
        for table, columns in tables.items():
            observed_table(run_dir, table, as_of).select(columns).sink_parquet(_path(work, table))
        note = {
            "about": _ABOUT,
            "warning": _WARNING,
            "made_from": code_for_seed(seed),
            "as_of": None if as_of is None else _in_words(as_of),
            "fingerprint": export_fingerprint(work),
            "tables": {
                table: {"rows": pq.read_metadata(_path(work, table)).num_rows, "columns": columns}
                for table, columns in tables.items()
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
    more = [table for table in EXPORTED_WITH_ROWS if _path(export_dir, table).is_file()]
    for table in [*EXPORTED, *more]:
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

    Call it before two exports go to one model, or to the two sides of a split. Two exports of
    one run, made at two moments, have one seed too.

    Every export has a code for its seed in export.json, and two of those settle it. That works
    for any stores, products, settings and moments, also after somebody split an export by store
    or renamed the stores, as long as export.json came along unchanged.

    Exports made before there was a code are compared by their products: one seed gives a store
    the same ones every time. True then means that at least one style has the same store, number,
    supplier, cost and price in both. Two seeds agree on that by accident for about 1 pair of
    32-store exports in 500,000. Among hundreds of seeds that does happen, and the answer is then
    wrong on the safe side. False is only as good as the store ids, and holds for runs whose
    products were generated by the same code.

    Without two codes and without a style to compare it raises a ValueError. That is not a no:
    treat the two as one seed.
    """
    codes = [_code_in(folder) for folder in (one, other)]
    if all(codes):  # an empty code is no code either
        return codes[0] == codes[1]

    product = ["store_id", "style_id", "supplier_id", "cost_cents", "list_price_cents"]
    left, right = (
        observed_table(folder, "catalog").select(product).unique().collect()
        for folder in (one, other)
    )
    if left.is_empty() or right.is_empty():
        why = "one of them has no products"
    elif left.join(right, on="store_id", how="semi").is_empty():
        why = "they have no store in common"
    elif left.join(right, on=["store_id", "style_id"], how="semi").is_empty():
        why = "they have no style of the same store in common"
    else:
        return not left.join(right, on=product, how="semi").is_empty()
    raise ValueError(
        f"This cannot tell whether {one} and {other} were made from one seed: {why}, and not "
        "both have a code for their seed. Treat them as one seed, or export both runs again"
    )


def exports_that_share_a_seed(exports: Sequence[Path]) -> list[list[Path]]:
    """The groups of two or more exports that were made from one seed. No groups is good news.

    Give it everything one model will see, for training and for testing. Every pair is compared,
    and one pair that made_from_one_seed cannot tell about stops it with a ValueError.
    """
    groups: list[list[Path]] = []
    for export in exports:
        # One export can bring together groups that had nothing to compare before.
        same, others = [], []
        for group in groups:
            answers = [made_from_one_seed(export, member) for member in group]
            (same if any(answers) else others).append(group)
        groups = [*others, [*(member for group in same for member in group), export]]
    order = {export: number for number, export in enumerate(exports)}
    found = [sorted(group, key=order.__getitem__) for group in groups if len(group) > 1]
    return sorted(found, key=lambda group: order[group[0]])


def code_for_seed(seed: int) -> str:
    """A short code that is the same for every run of a seed. The seed cannot be read from it."""
    return pbkdf2_hmac("sha256", str(seed).encode(), _CODE_FOR, _CODE_ROUNDS, _CODE_BYTES).hex()


def _code_in(export_dir: Path) -> str | None:
    """The code for the seed in an export's note, or None in an export of older code."""
    note = export_dir / _NOTE
    if not note.is_file():
        return None
    return json.loads(note.read_text(encoding="utf-8")).get("made_from")


def _seed_of(run_dir: Path) -> int:
    """The seed of a run. Generated stores have their own in the manifest, and all must agree."""
    manifest = read_manifest(run_dir)
    sources = [store.get("source", {}) for store in manifest["scenario"]["stores"]]
    seeds = {manifest["seed"], *(source["seed"] for source in sources if "seed" in source)}
    if len(seeds) > 1:
        raise ValueError(
            f"{run_dir} was made from more than one seed, and an export has the code for one"
        )
    return manifest["seed"]


def _check_no_diagnosis(run_dir: Path) -> None:
    """Refuse a run in which an adviser was told what no shop can know.

    It is told of everybody who did not get what they came for. The suggestions it makes and the
    orders that follow are sized by that, and look like any other shop's records in an export. A
    run of older code has no word on it from the runtime, but it has the settings of its stores.
    """
    told = [
        store["store_id"]
        for store in read_manifest(run_dir)["scenario"]["stores"]
        if store.get("diagnostic")
        or store.get("source", {}).get("options", {}).get("adviser") == DIAGNOSIS
    ]
    if told:
        raise ValueError(
            f"{run_dir} is a diagnosis and is never exported: in {len(told)} of its stores the "
            f"adviser knew of every request that was not met (adviser={DIAGNOSIS}), and the "
            "orders show it"
        )


def _path(folder: Path, table: str) -> Path:
    return folder / "observed" / f"synthetic_observed_{table}.parquet"


def _check_path(run_dir: Path, place: Path) -> None:
    """Refuse a folder whose path says which run this is, or a run that was not finished.

    A model that is given an export can see the whole path. The folders above the export are
    checked with more care not to refuse a harmless one: a home folder can have the number 42 in
    it, and a folder called "seeds" says nothing. There a small seed only counts right after the
    word seed, and a short name only when it is a word by itself.
    """
    manifest = read_manifest(run_dir)
    report = run_dir / "run_report.json"
    # The fingerprint is only looked up. Working it out takes a minute for a large run, and who
    # has it without the report has done that already.
    made = json.loads(report.read_text(encoding="utf-8")) if report.is_file() else {}
    seed = str(manifest["seed"])
    names = {run_dir.name, run_dir.resolve().name, manifest["run_id"]}
    names.add(made.get("fingerprint", "")[:_LONG])  # people shorten a fingerprint to its start
    if len(seed) >= _LONG:
        names.add(seed)
    names = {name.lower() for name in names if name}
    path, last = str(place).lower(), place.name.lower()
    if (
        any(name in last or _stands_in(name, path) for name in names)
        or re.search(rf"seed[^a-z0-9]*{seed}(?!\d)", path)
        or "seed" in last
        or re.search(rf"(?<!\d){seed}(?!\d)", last)
    ):
        raise ValueError(
            f"{str(place)!r} would give the run away: the name of the folder, or of one above "
            "it, has the name, the seed or the fingerprint of the run in it. With those anybody "
            "can make the hidden layer again"
        )


def _stands_in(name: str, path: str) -> bool:
    """Whether a path has this name in it. A short one can be a piece of a longer word."""
    if len(name) >= _LONG:
        return name in path
    return re.search(rf"(?<![a-z0-9]){re.escape(name)}(?![a-z0-9])", path) is not None


def _with_rows_by(run_dir: Path, as_of: datetime | None) -> dict[str, Sequence[str]]:
    """The tables that came with a setting and that had a row by this moment."""
    return {
        table: columns
        for table, columns in _with_rows(run_dir).items()
        if not observed_table(run_dir, table, as_of).head(1).collect().is_empty()
    }


def _with_rows(run_dir: Path) -> dict[str, Sequence[str]]:
    """The tables that came with a setting and that this run has a row for, by its manifest."""
    listed = read_manifest(run_dir)["tables"]
    return {
        table: columns
        for table, columns in EXPORTED_WITH_ROWS.items()
        if _path(run_dir, table).relative_to(run_dir).as_posix() in listed
    }


def _check_columns(run_dir: Path) -> None:
    """Refuse a run that lacks something on the list, as one made by older code can."""
    missing = []
    for table, columns in {**EXPORTED, **_with_rows(run_dir)}.items():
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
    last_openings = dict(
        observed_table(run_dir, "store_days")
        .group_by("store_id")
        .agg(pl.struct(pl.col("day", "opens_at").sort_by("day").last()))
        .collect()
        .rows()
    )
    # A store that closed for good has no rows after that evening, however long the run is, so it
    # does not limit the moment. The settings of the run say how long it is.
    lasting = {
        store["store_id"]
        for store in read_manifest(run_dir)["scenario"]["stores"]
        if last_openings[store["store_id"]]["day"]
        == date.fromisoformat(store["first_day"]) + timedelta(days=store["days"] - 1)
    }
    first_to_end = min(last_openings[store_id]["opens_at"] for store_id in lasting or last_openings)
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
        help="the new folder. Its path may not have the name or the seed of the run in it",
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
