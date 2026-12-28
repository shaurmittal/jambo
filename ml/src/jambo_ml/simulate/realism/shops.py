"""Do our stores look like the shops that owners described?

    uv run python -m jambo_ml.simulate.realism.shops --runs <run folder> ...

It sets the stores beside docs/realism/OWNER-ANSWERS.md: how many styles, how many units of a size,
how much deeper a best seller is held, and how many suppliers. It reads only what a store could
export. It is a report and not a test to pass: one owner's answer has to lie inside our range, and
no range may be set to it.
"""

import argparse
from collections.abc import Sequence
from datetime import timedelta
from pathlib import Path
from typing import Final

import polars as pl

# Decided by Ishnoor, 28 Dec 2026: where most stores should lie, with exceptions. The two overlap.
SMALL_SHOP: Final = (50, 100)
MID_SHOP: Final = (85, 170)
TOP_SIZES: Final = 3
# A best seller can only be told from the rest when there are some others.
LEAST_ITEMS: Final = 8
WEEKS: Final = 26
NEARLY_EVERY_WEEK: Final = 0.8

# What the first shop owner said, and the column it is set beside.
ANSWERS: Final[dict[str, tuple[str, str]]] = {
    "styles": ("Styles at the opening", "50 to 170"),
    "colors": ("Colours per style", "2 to 3"),
    "units_per_size": ("Units of one size, middle size", "2"),
    "best_units": ("Units of one size, best item, its 3 deepest sizes", "15 or more"),
    "best_beside_middle": ("The best item beside the middle one, times", "7.5"),
    "units": ("Units at the opening", "1,000 to 5,100"),
    "suppliers": ("Suppliers", "30 to 40 (a far larger shop)"),
    "weekly_styles": ("Share of styles that sell nearly every week", "0.5 to 0.6"),
}


def shops(
    catalog: pl.DataFrame, opening: pl.DataFrame, sales: pl.DataFrame, days: pl.DataFrame
) -> pl.DataFrame:
    """One row per store. Launches still to come at the opening are left out."""
    key = ["run_id", "store_id"]
    first = days.group_by(key).agg(first=pl.col("day").min(), last=pl.col("day").max())
    listed = (
        catalog.unique([*key, "variant_id"])
        .join(first, on=key)
        .filter(pl.col("launch_day") <= pl.col("first"))
    )
    shelf = listed.join(opening, on=[*key, "variant_id"]).select(
        *key, "variant_id", "style_id", "color", units="recorded_units"
    )
    items = shelf.group_by(*key, "style_id", "color").agg(
        deep=pl.col("units").top_k(TOP_SIZES).mean()
    )
    ranks = items.group_by(key).agg(
        items=pl.len(), best_units=pl.col("deep").max(), middle=pl.col("deep").median()
    )
    shelves = shelf.group_by(key).agg(
        styles=pl.col("style_id").n_unique(),
        colors=pl.struct("style_id", "color").n_unique() / pl.col("style_id").n_unique(),
        units_per_size=pl.col("units").median(),
        units=pl.col("units").sum(),
    )
    # A supplier counts from the start, also when its first style launches later.
    suppliers = catalog.group_by(key).agg(suppliers=pl.col("supplier_id").n_unique())
    # A style sells in any of its colours, also in one that comes later.
    weeks = (
        sales.filter(pl.col("units") > 0)
        .join(
            catalog.unique([*key, "variant_id"]).select(*key, "variant_id", "style_id"),
            on=[*key, "variant_id"],
        )
        .join(listed.select(*key, "style_id", "first").unique(), on=[*key, "style_id"])
        .with_columns(week=(pl.col("day") - pl.col("first")).dt.total_days() // 7)
        .filter(pl.col("week") < WEEKS)
        .group_by(*key, "style_id")
        .agg(sold=pl.col("week").n_unique())
        .group_by(key)
        .agg(weekly=(pl.col("sold") >= NEARLY_EVERY_WEEK * WEEKS).sum())
    )
    whole = pl.col("last") - pl.col("first") >= timedelta(days=7 * WEEKS - 1)
    return (
        shelves.join(ranks, on=key)
        .join(suppliers, on=key)
        .join(weeks, on=key, how="left")
        .join(first, on=key)
        .with_columns(
            best_beside_middle=pl.when(
                (pl.col("items") >= LEAST_ITEMS) & (pl.col("middle") > 0)
            ).then(pl.col("best_units") / pl.col("middle")),
            weekly_styles=pl.when(whole).then(pl.col("weekly").fill_null(0) / pl.col("styles")),
        )
        .select(*key, *ANSWERS)
        .sort(key)
    )


def read(run: Path) -> pl.DataFrame:
    tables = (
        pl.read_parquet(run / "observed" / f"synthetic_observed_{name}.parquet")
        for name in ("catalog", "opening_stock", "sales", "store_days")
    )
    return shops(*tables)


def markdown(stores: pl.DataFrame) -> str:
    lines = [
        f"# {stores.height:,} generated stores beside what an owner said",
        "",
        "Generated data. The owner's numbers are one person's estimates (OWNER-ANSWERS.md).",
        "",
        "| | The owner | Lowest | A tenth below | Middle | A tenth above | Highest | Stores |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for column, (title, said) in ANSWERS.items():
        values = stores[column].drop_nulls()
        found = [
            "-" if not len(values) else f"{values.quantile(at, 'linear'):,.2f}"
            for at in (0, 0.1, 0.5, 0.9, 1)
        ]
        lines.append(f"| {title} | {said} | {' | '.join(found)} | {len(values)} |")
    lines += ["", "| Styles | Stores |", "|---|---:|"]
    styles = stores["styles"]
    for title, inside in (
        (f"Under {SMALL_SHOP[0]}", styles < SMALL_SHOP[0]),
        (f"{SMALL_SHOP[0]} to {SMALL_SHOP[1]}, a smaller shop", styles.is_between(*SMALL_SHOP)),
        (f"{MID_SHOP[0]} to {MID_SHOP[1]}, a mid-sized shop", styles.is_between(*MID_SHOP)),
        (f"Over {MID_SHOP[1]}", styles > MID_SHOP[1]),
    ):
        lines.append(f"| {title} | {inside.sum()} of {stores.height} |")
    lines += [
        "",
        f"A store with {MID_SHOP[0]} to {SMALL_SHOP[1]} styles is counted in both rows.",
        "",
    ]
    return "\n".join(lines)


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", nargs="+", type=Path, required=True)
    runs = parser.parse_args(arguments).runs
    print(markdown(pl.concat([read(run) for run in runs])))


if __name__ == "__main__":
    main()
