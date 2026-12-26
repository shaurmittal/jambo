"""The answer key: what shoppers really wanted each week, whatever the shelf held.

This reads the hidden layer, which no real store has. It is for scoring only: a method makes
its forecast from the observed layer, and this table then says how close it came to the
demand that empty shelves hid.

Nothing here may become an input of a model. Whether a model may be trained to predict these
numbers (use them as its "target") is a decision the founders have not made yet. Until they
do, do not use this table for training either.
"""

from pathlib import Path
from typing import Final

import polars as pl

from jambo_ml.simulate.storage.parquet import read_manifest
from jambo_ml.simulate.weekly import observed_table, series_id, weekly_sales_table

_KEYS: Final = ["series_id", "week_start"]
_COUNTS: Final = [
    "first_choice_requests",
    "got_first_choice",
    "took_something_else",
    "left_with_nothing",
]


def weekly_true_demand(run_dir: Path) -> pl.DataFrame:
    """What shoppers asked for first, per store, style, colour and week, and how it ended.

    It has exactly the rows of weekly_sales_table (without a cutoff), so the two can be joined
    on series_id and week_start. The columns:

    - first_choice_requests: shoppers who asked for this style and colour first.
    - got_first_choice: those who bought exactly what they asked for.
    - took_something_else: those who bought another variant. That may be another style, whose
      sales then went up. The demand still belongs here.
    - left_with_nothing: those who bought nothing.
    """
    weeks = weekly_sales_table(run_dir).select(_KEYS)
    catalog = observed_table(run_dir, "catalog").select(
        "store_id", "style_id", "color", first_choice="variant_id"
    )
    wanted = hidden_table(run_dir, "outcomes").join(
        catalog, on=["store_id", "first_choice"], how="left"
    )
    if unknown := wanted.filter(pl.col("style_id").is_null()).head(1).collect().rows(named=True):
        raise ValueError(
            f"A shopper asked for {unknown[0]['first_choice']}, which is not in the catalog of "
            f"{unknown[0]['store_id']}. The answer key needs a run whose stores have a catalog"
        )

    counts = (
        wanted.with_columns(day=_local_day(run_dir))
        .group_by(series_id("style_color"), week_start=pl.col("day").dt.truncate("1w"))
        .agg(
            first_choice_requests=pl.len(),
            got_first_choice=(pl.col("fulfilled_variant") == pl.col("first_choice")).sum(),
            took_something_else=(pl.col("fulfilled_variant") != pl.col("first_choice")).sum(),
            left_with_nothing=pl.col("fulfilled_variant").is_null().sum(),
        )
        .collect()
    )
    return (
        weeks.join(counts, on=_KEYS, how="left")
        .with_columns(pl.col(_COUNTS).fill_null(0).cast(pl.Int64))
        .sort(_KEYS)
    )


def hidden_table(run_dir: Path, table: str) -> pl.LazyFrame:
    """One hidden table of a saved run. For checking and scoring only."""
    return pl.scan_parquet(run_dir / "hidden" / f"synthetic_hidden_{table}.parquet")


def _local_day(run_dir: Path) -> pl.Expr:
    """The date on the store's own calendar. A request is stored with its UTC time only."""
    stores = read_manifest(run_dir)["scenario"]["stores"]
    return pl.coalesce(
        pl.when(
            pl.col("store_id").is_in([s["store_id"] for s in stores if s["timezone"] == zone])
        ).then(pl.col("at").dt.convert_time_zone(zone).dt.date())
        for zone in sorted({store["timezone"] for store in stores})
    )
