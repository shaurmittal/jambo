"""Counting real stores against the generated range, and reading a run's observed tables."""

from datetime import date, timedelta
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.simulate.realism.compare import (
    gap_markdown,
    gap_table,
    main,
    measure_run_stores,
    peaks_markdown,
)
from jambo_ml.simulate.realism.measures import MEASURES


def stores(values: list[float | None]) -> pl.DataFrame:
    """Stores that have the same value for every measure."""
    return pl.DataFrame(
        {name: values for name in MEASURES}, schema=dict.fromkeys(MEASURES, pl.Float64)
    )


def test_real_stores_are_counted_below_inside_and_above() -> None:
    table = gap_table(stores([0.2, 0.4, 0.6]), stores([0.1, 0.2, 0.5, 0.6, 0.7, 0.8, None]))
    assert table["measure"].to_list() == list(MEASURES)
    row = table.row(0, named=True)
    assert (row["lowest"], row["highest"]) == (0.2, 0.6)
    assert (row["real_lowest"], row["real_highest"]) == (0.1, 0.8)
    assert [row[k] for k in ("below", "inside", "above", "unknown")] == [1, 3, 2, 1]


def write_run(folder: Path, first: date, days: int) -> Path:
    """A run with one store, one boot in two sizes, one unit of each sold every day."""
    observed = folder / "observed"
    observed.mkdir(parents=True)
    calendar = [first + timedelta(days=n) for n in range(days)]
    sizes = ["boot/8", "boot/9"]

    def save(table: str, rows: pl.DataFrame) -> None:
        rows.insert_column(0, pl.lit("store-0").alias("store_id")).write_parquet(
            observed / f"synthetic_observed_{table}.parquet"
        )

    each_day = pl.DataFrame({"day": calendar}).join(
        pl.DataFrame({"variant_id": sizes}), how="cross"
    )
    save("store_days", pl.DataFrame({"day": calendar}))
    save("snapshots", each_day.with_columns(recorded_units=pl.lit(5)))
    save("sales", each_day.with_columns(units=pl.lit(1), paid_cents=pl.lit(100)))
    save(
        "catalog",
        pl.DataFrame(
            {"variant_id": sizes, "style_id": "boot", "color": "black", "launch_day": first}
        ),
    )
    return folder


def test_a_run_is_measured_from_its_observed_tables_alone(tmp_path: Path) -> None:
    # The folder has no hidden tables and no manifest, so reading either would fail.
    run = write_run(tmp_path / "run", date(2026, 5, 30), days=16)
    row = measure_run_stores(run, weeks=2).row(0, named=True)
    assert (row["dataset"], row["store_id"]) == ("run", "store-0")
    assert (row["products"], row["units"]) == (1, 28)  # two sizes are one product
    assert row["zero_days"] == 0


def test_a_run_that_is_too_short_is_refused(tmp_path: Path) -> None:
    run = write_run(tmp_path / "run", date(2026, 5, 30), days=15)
    with pytest.raises(ValueError, match="at least 16 days"):
        measure_run_stores(run, weeks=2)


def test_the_command_sets_real_stores_beside_a_run(tmp_path: Path) -> None:
    run = write_run(tmp_path / "run", date(2026, 5, 30), days=2 + 46 * 7)
    # One busier day, or there would be no pattern to measure.
    sales = run / "observed" / "synthetic_observed_sales.parquet"
    busier = pl.when(pl.col("day") == date(2026, 6, 1)).then(3).otherwise(1)
    pl.read_parquet(sales).with_columns(units=busier).write_parquet(sales)
    real = tmp_path / "ten_shops.csv"
    stores([0.0, 5.0]).write_csv(real)
    main(["--runs", str(run), "--real", str(real), "--out", str(tmp_path / "out")])
    text = (tmp_path / "out" / "gap.md").read_text(encoding="utf-8")
    assert "Set beside ten_shops" in text
    # The run sells every day, so 0 is inside its range and 5 is above it.
    assert "| zero_days | 0.000 to 0.000 | 0.000 to 5.000 | 0 | 1 | 1 | 0 |" in text


def test_a_measure_no_real_store_has_is_shown_as_missing() -> None:
    text = gap_markdown("shops", gap_table(stores([0.2, 0.6]), stores([None, None])))
    assert "| zero_days | 0.200 to 0.600 | - | 0 | 0 | 0 | 2 |" in text


def test_every_size_can_be_measured_on_its_own(tmp_path: Path) -> None:
    run = write_run(tmp_path / "run", date(2026, 5, 30), days=2 + 46 * 7)
    assert measure_run_stores(run)["products"].to_list() == [1]
    assert measure_run_stores(run, one_size=True)["products"].to_list() == [2]


def test_the_stores_are_counted_by_their_best_weekday_and_month() -> None:
    best = pl.DataFrame({"best_weekday": [6, 6, 7], "best_month": [12, 8, 12]})
    text = peaks_markdown(best)
    assert "| 0 | 0 | 0 | 0 | 0 | 2 | 1 |" in text
    assert "| 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 2 |" in text
