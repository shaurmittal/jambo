"""What the stock record said the evening before each missed first wish, from one dataset.

    uv run python scripts/realism_rebuild/misses_by_record.py DATASET

DATASET is a folder with `observed/` and `hidden/` (as `base_sample.py` writes). A rule that reads
the stock record can see a miss only where the record says none. This counts the others. It also
says how long a record stays above zero over an empty shelf, and how many records are wrong on
four days of the run. The hidden tables are read: nothing here may reach a model.
"""

import sys
from datetime import timedelta
from pathlib import Path

import polars as pl

SAID_NONE_EMPTY = "the record said none, and the shelf was empty"
SAID_THERE_EMPTY = "the record said there, and the shelf was empty"
SAID_THERE_WAS = "the record said there, and a pair was there"
SAID_NONE_WAS = "the record said none, and a pair was there"
NO_RECORD = "no record the evening before"


def read(folder: Path, part: str, name: str) -> pl.DataFrame:
    return pl.read_parquet(folder / part / f"synthetic_{part}_{name}.parquet")


SOON = 14  # days: an open order due within this time is one the owner is waiting for


def acted(folder: Path, missed: pl.DataFrame, before: pl.DataFrame) -> None:
    """What the owner had already done about each miss: was an order for that size open?"""
    missed = missed.with_row_index("i").join(before, on=["first_choice", "day"], how="left")
    due = (
        read(folder, "hidden", "delivery_plans")
        .group_by("order_id")
        .agg(pl.col("arrives_day").max().alias("until"), pl.col("units_to_receive").sum())
    )
    orders = (
        read(folder, "observed", "purchase_orders")
        .select("order_id", pl.col("variant_id").alias("first_choice"), pl.col("day").alias("on"))
        .join(due, on="order_id", how="left")
    )
    waits = (
        missed.select("i", "first_choice", "day")
        .join(orders, on="first_choice")
        .filter((pl.col("on") < pl.col("day")) & (pl.col("until") >= pl.col("day")))
        .group_by("i")
        .agg(
            pl.col("units_to_receive").sum().alias("coming"),
            (pl.col("until") - pl.col("day")).dt.total_days().min().alias("days_to_go"),
        )
    )
    answers = read(folder, "observed", "supplier_answers").select(
        pl.col("variant_id").alias("first_choice"), pl.col("day").alias("said_on"), "more_from_day"
    )
    refused = (
        missed.select("i", "first_choice", "day")
        .join(answers, on="first_choice")
        .filter(
            (pl.col("said_on") <= pl.col("day"))
            & (pl.col("more_from_day").is_null() | (pl.col("more_from_day") > pl.col("day")))
        )
        .select("i")
        .unique()
        .with_columns(pl.lit(True).alias("refused"))
    )
    rows = missed.join(waits, on="i", how="left").join(refused, on="i", how="left")
    state = (
        pl.when(pl.col("recorded_units").is_null())
        .then(pl.lit(NO_RECORD))
        .when(pl.col("recorded_units") > 0)
        .then(pl.lit("the record said a pair was there"))
        .when(pl.col("coming").is_null() & pl.col("refused").is_null())
        .then(pl.lit("the record said none, no order was open, and nothing was known to stop one"))
        .when(pl.col("coming").is_null())
        .then(pl.lit("the record said none, and the supplier had said it has none"))
        .when(pl.col("coming") == 0)
        .then(pl.lit("the record said none, an order was open, and it would be cancelled"))
        .when(pl.col("days_to_go") <= SOON)
        .then(pl.lit(f"the record said none, and an order was due within {SOON} days"))
        .otherwise(pl.lit(f"the record said none, and an order was open, due in over {SOON} days"))
    )
    rows = rows.with_columns(state.alias("state"))
    shops = sorted(rows["store_id"].unique())
    whole = rows.group_by("state").agg(pl.len().alias("n")).sort("n", descending=True)
    print("\n| What the owner had done | Missed | Of 100 misses | By shop, of 100 |")
    print("| --- | ---: | ---: | --- |")
    for name, n in whole.iter_rows():
        each = []
        for shop in shops:
            mine = rows.filter(pl.col("store_id") == shop)
            each.append(f"{100 * mine.filter(pl.col('state') == name).height / mine.height:.0f}")
        print(f"| {name.capitalize()} | {n:,} | {100 * n / rows.height:.1f} | {', '.join(each)} |")
    print(f"\nShops in that order: {', '.join(shops)}.")


def main(folder: Path) -> None:
    key = ["variant_id", "day"]
    record = read(folder, "observed", "snapshots").select(*key, "recorded_units")
    shelf = read(folder, "hidden", "balances").select("store_id", *key, "physical_units")
    both = shelf.join(record, on=key)

    asked = read(folder, "hidden", "outcomes").with_columns(pl.col("at").dt.date().alias("day"))
    missed = asked.filter(
        pl.col("fulfilled_variant").is_null()
        | (pl.col("fulfilled_variant") != pl.col("first_choice"))
    )
    before = both.select(
        pl.col("variant_id").alias("first_choice"),
        (pl.col("day") + timedelta(days=1)).alias("day"),
        "recorded_units",
        "physical_units",
    )
    said, was = pl.col("recorded_units") > 0, pl.col("physical_units") > 0
    state = (
        pl.when(pl.col("recorded_units").is_null())
        .then(pl.lit(NO_RECORD))
        .when(said & ~was)
        .then(pl.lit(SAID_THERE_EMPTY))
        .when(said & was)
        .then(pl.lit(SAID_THERE_WAS))
        .when(~said & was)
        .then(pl.lit(SAID_NONE_WAS))
        .otherwise(pl.lit(SAID_NONE_EMPTY))
    )
    rows = (
        missed.join(before, on=["first_choice", "day"], how="left")
        .with_columns(state.alias("state"))
        .group_by("state")
        .agg(pl.len().alias("n"), pl.col("fulfilled_variant").is_null().sum().alias("nothing"))
        .sort("n", descending=True)
    )
    print(f"First wishes: {asked.height}. Missed: {missed.height}.\n")
    print("| The evening before | Missed | Of 100 misses | Left with nothing |")
    print("| --- | ---: | ---: | ---: |")
    for name, n, nothing in rows.iter_rows():
        print(f"| {name.capitalize()} | {n:,} | {100 * n / missed.height:.1f} | {nothing:,} |")

    acted(folder, missed, before)

    ghost = both.with_columns(
        ((pl.col("recorded_units") > 0) & (pl.col("physical_units") <= 0)).alias("g")
    )
    ghost = ghost.sort(key).with_columns(
        (pl.col("g") & ~pl.col("g").shift(1).over("variant_id").fill_null(False))
        .cum_sum()
        .over("variant_id")
        .alias("spell")
    )
    spells = ghost.filter(pl.col("g")).group_by("variant_id", "spell").agg(pl.len().alias("days"))
    above = both.filter(pl.col("recorded_units") > 0).height
    print(
        f"\nA record above zero over an empty shelf: {spells.height} spells in "
        f"{spells['variant_id'].n_unique()} of {both['variant_id'].n_unique()} sizes, "
        f"{spells['days'].sum():,} of {above:,} size-days with a record above zero. "
        f"A spell lasts {spells['days'].median():.0f} days in the middle, "
        f"{spells['days'].quantile(0.75):.0f} at the upper quarter, {spells['days'].max()} at most."
    )

    days = sorted(both["day"].unique())
    print(
        "\n| Day | Sizes with a pair on the record or the shelf "
        "| Of 100, records that are wrong | By shop |"
    )
    print("| --- | ---: | ---: | --- |")
    for day in (days[len(days) // 4], days[len(days) // 2], days[3 * len(days) // 4], days[-1]):
        held = both.filter(
            (pl.col("day") == day)
            & ((pl.col("recorded_units") != 0) | (pl.col("physical_units") != 0))
        )
        wrong = pl.col("recorded_units") != pl.col("physical_units")
        shops = held.group_by("store_id").agg((100 * wrong.mean()).alias("w")).sort("store_id")
        each = ", ".join(f"{w:.0f}" for w in shops["w"])
        print(
            f"| {day:%b %-d, %Y} | {held.height:,} "
            f"| {100 * held.select(wrong.mean()).item():.0f} | {each} |"
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
