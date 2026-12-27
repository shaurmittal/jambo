"""Measures generated stores and sets real ones beside them, as a table of counts.

    uv run python -m jambo_ml.simulate.realism.compare --runs <run folder> ... --out <new folder>

It writes stores.csv and peaks.csv (one row per store) and gap.md into a folder that must not
exist yet. Only a run's observed tables are read. The result is a report and never a reason to
change a range.
"""

import argparse
from calendar import day_abbr, month_abbr
from collections.abc import Sequence
from datetime import date
from pathlib import Path

import polars as pl

from jambo_ml.simulate.realism.measures import (
    MEASURES,
    WEEKS,
    first_monday_of_june,
    measure_stores,
    peaks,
)
from jambo_ml.simulate.weekly import observed_table


def generated_sales(run_dir: Path, one_size: bool = False) -> pl.DataFrame:
    """Units per product, store and day it sold on, from the observed tables.

    A product is a style in one colour, or with one_size every size of it on its own.
    """
    style = pl.concat_str("style_id", "color", separator="|")
    products = observed_table(run_dir, "catalog").select(
        "store_id", "variant_id", series_id=pl.col("variant_id") if one_size else style
    )
    rows = observed_table(run_dir, "sales").join(
        products, on=["store_id", "variant_id"], how="left", validate="m:1"
    )
    sales = (
        rows.group_by("store_id", "series_id", date=pl.col("day"))
        .agg(y=pl.col("units").sum().cast(pl.Float64))
        .collect(engine="streaming")
    )
    if sales["series_id"].null_count():
        raise ValueError(f"{run_dir.name} sold something that is not in its catalog")
    return sales


def run_window(run_dir: Path, weeks: int = WEEKS) -> date:
    """The first Monday of the run's first June, once the run is known to be long enough."""
    covered = observed_table(run_dir, "store_days").select(
        first=pl.col("day").min(), last=pl.col("day").max()
    )
    first, last = covered.collect().row(0)
    start = first_monday_of_june(first.year)
    needed = (start - first).days + 7 * weeks
    if first > start or (last - first).days + 1 < needed:
        raise ValueError(
            f"{run_dir.name} covers {first} to {last}. {weeks} weeks from {start} need a run "
            f"of at least {needed} days that starts before then"
        )
    return start


def measure_run_stores(run_dir: Path, weeks: int = WEEKS, one_size: bool = False) -> pl.DataFrame:
    """Every store of one run, over the window that starts in the run's first June."""
    start = run_window(run_dir, weeks)
    return measure_stores(generated_sales(run_dir, one_size), start, weeks).insert_column(
        0, pl.lit(run_dir.name).alias("dataset")
    )


def run_peaks(run_dir: Path, weeks: int = WEEKS) -> pl.DataFrame:
    """The best weekday and month of every store of one run, over the same window."""
    return peaks(generated_sales(run_dir), run_window(run_dir, weeks), weeks).insert_column(
        0, pl.lit(run_dir.name).alias("dataset")
    )


def peaks_markdown(best: pl.DataFrame) -> str:
    """How many stores have their best weekday and month where."""
    lines = ["## When the stores sell most", ""]
    for column, names in (("best_weekday", day_abbr[:]), ("best_month", month_abbr[1:])):
        counts = [(best[column] == number).sum() for number in range(1, len(names) + 1)]
        lines += [f"| {' | '.join(names)} |", "|" + "---:|" * len(names)]
        lines += [f"| {' | '.join(str(count) for count in counts)} |", ""]
    return "\n".join(lines)


def gap_table(generated: pl.DataFrame, real: pl.DataFrame) -> pl.DataFrame:
    """For each measure, the generated range and how many real stores are below, in and above it.

    A store without a value for a measure (nothing to divide by) is counted in "unknown".
    """
    rows = []
    for name in MEASURES:
        made, seen = generated[name].drop_nulls(), real[name].drop_nulls()
        if made.is_empty():
            raise ValueError(f"No generated store has a value for {name}")
        low, high = made.min(), made.max()
        rows.append(
            {
                "measure": name,
                "lowest": low,
                "p05": made.quantile(0.05, "linear"),
                "p95": made.quantile(0.95, "linear"),
                "highest": high,
                "real_lowest": seen.min(),
                "real_highest": seen.max(),
                "below": (seen < low).sum(),
                "inside": seen.is_between(low, high).sum(),
                "above": (seen > high).sum(),
                "unknown": real.height - seen.len(),
            }
        )
    counts = dict.fromkeys(("below", "inside", "above", "unknown"), pl.Int64)
    values = ("lowest", "p05", "p95", "highest", "real_lowest", "real_highest")
    return pl.DataFrame(rows, schema_overrides=counts | dict.fromkeys(values, pl.Float64))


def gap_markdown(name: str, gap: pl.DataFrame) -> str:
    """The table of gap_table, in the form the report uses."""
    lines = [f"## Set beside {name}", ""]
    lines += ["| Measure | Generated | Real | Real stores below | Inside | Above | No value |"]
    lines += ["|---|---|---|---:|---:|---:|---:|"]
    for row in gap.iter_rows(named=True):
        ends = [
            "-" if row[low] is None else f"{row[low]:.3f} to {row[high]:.3f}"
            for low, high in (("lowest", "highest"), ("real_lowest", "real_highest"))
        ]
        counts = [str(row[c]) for c in ("below", "inside", "above", "unknown")]
        lines.append(f"| {row['measure']} | {' | '.join(ends + counts)} |")
    return "\n".join([*lines, ""])


def markdown(stores: pl.DataFrame) -> str:
    """The generated range of each measure, for all runs together and for each run."""
    lines = ["# Generated stores, measured", "", "No number here describes a real store.", ""]
    for name in MEASURES:
        lines += [f"## {name}", "", "| Run | Stores | Lowest | 5% below | 5% above | Highest |"]
        lines += ["|---|---:|---:|---:|---:|---:|"]
        groups = [("all runs", stores)]
        groups += [
            (str(key[0]), part) for key, part in stores.group_by("dataset", maintain_order=True)
        ]
        for label, part in groups:
            v = part[name].drop_nulls()
            cells = [v.min(), v.quantile(0.05, "linear"), v.quantile(0.95, "linear"), v.max()]
            shown = " | ".join("-" if c is None else f"{c:.3f}" for c in cells)
            lines.append(f"| {label} | {v.len()} | {shown} |")
        lines.append("")
    return "\n".join(lines)


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, nargs="+", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--real",
        type=Path,
        nargs="*",
        default=[],
        help="CSV files with measure_stores' columns, one row per real store",
    )
    parser.add_argument(
        "--one-size",
        action="store_true",
        help="measure every size on its own, for real files whose products are single sizes",
    )
    chosen = parser.parse_args(arguments)
    real = {file.stem: pl.read_csv(file) for file in chosen.real}
    stores = pl.concat([measure_run_stores(run, one_size=chosen.one_size) for run in chosen.runs])
    best = pl.concat([run_peaks(run) for run in chosen.runs])
    chosen.out.mkdir(parents=True)
    stores.write_csv(chosen.out / "stores.csv")
    best.write_csv(chosen.out / "peaks.csv")
    parts = [markdown(stores), peaks_markdown(best)]
    parts += [gap_markdown(name, gap_table(stores, table)) for name, table in real.items()]
    (chosen.out / "gap.md").write_text("\n".join(parts), encoding="utf-8")
    print(f"Measured {stores.height} stores. Read {chosen.out / 'gap.md'}")


if __name__ == "__main__":
    main()
