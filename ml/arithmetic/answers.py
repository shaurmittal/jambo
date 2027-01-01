"""The answer tables: what was really so, for the five questions that are ready (1.1, 3.2, 3.4, 4.1
and 4.5). They read the hidden layer. Only scoring may use them, and no column here is an input.
"""

from datetime import date, timedelta
from pathlib import Path

import polars as pl

from arithmetic.shop import SHOE, Tables, between, load
from jambo_ml.simulate.truth import first_wishes, local_day


def wishes(run: Path, store_id: str, catalog: pl.DataFrame) -> pl.DataFrame:
    """Everybody's first wish, met or not, on the shop's own day."""
    rows = first_wishes(run).with_columns(day=local_day(run))
    rows = rows.filter(pl.col("store_id") == store_id)
    rows = rows.select("day", variant_id="first_choice").collect()
    return rows.join(catalog.select("variant_id", *SHOE).unique(), on="variant_id")


def wanted(asked: pl.DataFrame, evening: date, first: int, last: int) -> pl.DataFrame:
    """4.1: wishes for each shoe in a window after the evening. A shoe without one is not in it."""
    return between(asked, evening, first, last).group_by(SHOE).agg(wanted=pl.len())


def left_over(stock: pl.DataFrame, asked: pl.DataFrame, evening: date) -> pl.DataFrame:
    """3.2 and 3.4: of the pairs in stock, how many nobody asks for in 26 weeks."""
    rows = stock.select(*SHOE, "stock").join(
        wanted(asked, evening, 0, 182), on=SHOE, how="left", maintain_order="left"
    )
    rows = rows.with_columns(wanted=pl.col("wanted").fill_null(0).cast(pl.Int64))
    return rows.with_columns(
        left=(pl.col("stock") - pl.col("wanted")).clip(lower_bound=0),
        wakes=pl.col("wanted") >= pl.col("stock") / 2,
    )


def after_two_weeks(asked: pl.DataFrame, launch: date) -> pl.DataFrame:
    """4.5: wishes for a shoe in weeks 3 to 13 on sale."""
    return wanted(asked, launch - timedelta(days=1), 14, 91)


def wrong_records(run: Path, store_id: str, shop: Tables, evening: date) -> pl.DataFrame:
    """1.1: units on record less units in the building, boxes that stand in the back with them."""
    truth = load(run, store_id, ("balances",), "hidden")["balances"]
    truth = truth.filter(pl.col("day") == evening).select("variant_id", "physical_units")
    rows = shop["snapshots"].filter(pl.col("day") == evening)
    rows = rows.select("variant_id", "recorded_units").join(truth, on="variant_id")
    back = unpacked(run, store_id, evening)
    rows = rows.join(back, on="variant_id", how="left").with_columns(pl.col("back").fill_null(0))
    return rows.with_columns(
        gap=pl.col("recorded_units") - pl.col("physical_units") - pl.col("back")
    )


def unpacked(run: Path, store_id: str, evening: date) -> pl.DataFrame:
    """Pairs that are booked in and stand in the back. They are in the building, so no mistake."""
    hidden = load(run, store_id, ("waiting_boxes",), "hidden")
    if "waiting_boxes" not in hidden:
        return pl.DataFrame(schema={"variant_id": pl.String, "back": pl.Int64})
    came, shelf = pl.col("at").dt.date(), pl.col("on_shelf_at").dt.date()
    rows = hidden["waiting_boxes"].filter("booked_at_the_door", came <= evening, shelf > evening)
    return rows.group_by("variant_id").agg(back=pl.col("units").sum().cast(pl.Int64))
