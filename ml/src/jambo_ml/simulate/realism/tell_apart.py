"""Can a classifier tell one set of sales histories from another?

It measures the gap between generated and real data. It is not a model for the product: it is
fitted, scored and thrown away. The score is the AUC: take one product from each set, and it is
the chance that the classifier ranks the two the right way round. 0.5 is guessing and 1 is always
right.

Whole stores are held out. Products of one store are alike, so a classifier that had seen some of
a store's products would recognise the store and not the difference between the sets.

    uv run python -m jambo_ml.simulate.realism.tell_apart --runs <run folder> ... \\
        --real <parquet with store_id, series_id, date, y> --start 2025-06-02 --one-size

It scores all products, and then only pairs of products that sold equally many units.
"""

import argparse
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Final

import numpy as np
import polars as pl
from lightgbm import LGBMClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold

from jambo_ml.simulate.realism.compare import generated_sales, run_window
from jambo_ml.simulate.realism.measures import WEEKS, filled_days, ratio, week_of

# A product needs this many whole weeks, or there is no history to describe.
LEAST_WEEKS: Final = 8

# How much a product sells. Two sets can differ here only because their stores differ in size.
LEVEL: Final[tuple[str, ...]] = ("weekly_units", "zero_days", "zero_weeks", "units_on_a_sale_day")

# How its sales move, whatever their size. Zeros follow from the level, so they are not here.
SHAPE: Final[tuple[str, ...]] = (
    "dispersion",
    "best_week_share",
    "second_half_share",
    "week_to_week",
    "weekday_swing",
    "saturday_share",
    "quiet_end_share",
)


@dataclass(frozen=True)
class Score:
    """The AUC on held-out stores: one for each fold, and all of them averaged."""

    mean: float
    folds: tuple[float, ...]
    products: tuple[int, int]
    stores: tuple[int, int]


def describe_products(sales: pl.DataFrame, start: date, weeks: int = WEEKS) -> pl.DataFrame:
    """One row per store and product: weeks, units, and every number of LEVEL and SHAPE.

    `sales` and the window are as in measure_stores. A product is described from its first whole
    week in the window on.
    """
    keys = ["store_id", "series_id"]
    days = filled_days(sales, start, weeks).with_columns(week=week_of(start))
    whole = days.filter(pl.len().over(*keys, "week") == 7)
    each_week = (
        whole.group_by(*keys, "week").agg(pl.col("y").sum()).sort(*keys, "week")
    ).with_columns(place=pl.int_range(pl.len()).over(keys), count=pl.len().over(keys))
    y, late = pl.col("y"), pl.col("place") >= pl.col("count") / 2
    from_weeks = each_week.group_by(keys).agg(
        whole_weeks=pl.len(),
        units=y.sum(),
        weekly_units=y.mean(),
        zero_weeks=(y == 0).mean(),
        dispersion=ratio(y.var(), y.mean()),
        best_week_share=ratio(y.max(), y.sum()),
        second_half_share=ratio(y.filter(late).sum(), y.sum()),
        week_to_week=pl.when(y.std() > 0).then(pl.corr(y, y.shift(1))).fill_nan(None),
        quiet_end_share=1 - (pl.col("place").filter(y > 0).max() + 1) / pl.len(),
    )
    weekday = whole.group_by(*keys, weekday=pl.col("date").dt.weekday()).agg(y.sum())
    from_weekdays = weekday.group_by(keys).agg(
        weekday_swing=ratio(y.max() - y.min(), y.mean()),
        saturday_share=ratio(y.filter(pl.col("weekday") == 6).sum(), y.sum()),
    )
    from_days = whole.group_by(keys).agg(
        zero_days=(y == 0).mean(), units_on_a_sale_day=y.filter(y > 0).mean()
    )
    return (
        from_weeks.join(from_weekdays, on=keys, how="left", validate="1:1")
        .join(from_days, on=keys, how="left", validate="1:1")
        .filter(pl.col("whole_weeks") >= LEAST_WEEKS, pl.col("weekly_units") > 0)
        .select(*keys, "whole_weeks", "units", *LEVEL, *SHAPE)
        .sort(keys)
    )


def pair_up(
    one: pl.DataFrame, other: pl.DataFrame, *, seed: int
) -> tuple[pl.DataFrame, pl.DataFrame]:
    """As many products of each set for every number of units sold and length of history.

    A product that sold twice in a year has most of its shape fixed by that alone: its best week
    holds half or all of it. Between products that sold equally many units over equally many
    weeks, such a difference in level is gone. Products without a partner are left out.
    """
    alike = ["units", "whole_weeks"]
    sets = [
        part.sample(fraction=1, shuffle=True, seed=seed).with_columns(
            turn=pl.int_range(pl.len()).over(alike)
        )
        for part in (one, other)
    ]
    counts = [part.group_by(alike).len() for part in sets]
    pairs = (
        counts[0]
        .join(counts[1], on=alike, how="inner")
        .select(*alike, pairs=pl.min_horizontal("len", "len_right"))
    )
    first, second = (
        part.join(pairs, on=alike, how="inner")
        .filter(pl.col("turn") < pl.col("pairs"))
        .select(one.columns)
        .sort("store_id", "series_id")
        for part in sets
    )
    return first, second


def tell_apart(
    one: pl.DataFrame,
    other: pl.DataFrame,
    columns: Sequence[str],
    *,
    seed: int,
    folds: int = 5,
    by_store: bool = True,
) -> Score:
    """Fit on some stores of both sets and score on the rest, each store held out once.

    Every store counts the same, and so does each set, however many products they have. With
    by_store off every product counts the same, which is what sets from pair_up need: weighing
    them by store would undo the pairing.
    """
    parts = [one.with_columns(label=pl.lit(0)), other.with_columns(label=pl.lit(1))]
    both = pl.concat(parts).with_columns(store=pl.concat_str("label", "store_id", separator="|"))
    stores = tuple(part["store_id"].n_unique() for part in (one, other))
    if min(stores) < folds:
        raise ValueError(f"{folds} folds need at least {folds} stores in each set, not {stores}")
    share = pl.len().over("store") * pl.col("store").n_unique().over("label")
    weight = both.select(1 / (share if by_store else pl.len().over("label"))).to_series()
    x = both.select(pl.col(columns).cast(pl.Float64)).to_numpy()
    label, weights = both["label"].to_numpy(), (weight / weight.mean()).to_numpy()
    split = StratifiedGroupKFold(n_splits=folds, shuffle=True, random_state=seed)
    scores = []
    for fit, held_out in split.split(x, label, both["store"].to_numpy()):
        model = LGBMClassifier(
            n_estimators=200,
            learning_rate=0.05,
            num_leaves=15,
            min_child_samples=20,
            random_state=seed,
            n_jobs=2,
            deterministic=True,
            force_col_wise=True,
            verbose=-1,
        )
        model.fit(x[fit], label[fit], sample_weight=weights[fit])
        chance = model.predict_proba(x[held_out])[:, 1]
        scores.append(
            float(roc_auc_score(label[held_out], chance, sample_weight=weights[held_out]))
        )
    return Score(float(np.mean(scores)), tuple(scores), (one.height, other.height), stores)


def report(one: pl.DataFrame, other: pl.DataFrame, seeds: Sequence[int]) -> str:
    """Both tests, for the split and the pairing of every seed. `one` is the generated side.

    A product that sold one or two units has hardly a shape, so the pairs that sold at least
    three are scored on their own too. The largest store's share says whether one store decides
    the answer.
    """
    enough = pl.col("units") >= 3
    pairs = [pair_up(one, other, seed=seed) for seed in seeds]
    busier = [(first.filter(enough), second.filter(enough)) for first, second in pairs]
    lines = [
        "| Products | Numbers | AUC | Products on each side | Largest store's share, each side |",
        "|---|---|---:|---:|---:|",
    ]
    for name, sets, by_store, groups in (
        ("all", [(one, other)] * len(seeds), True, {"LEVEL": LEVEL, "SHAPE": SHAPE}),
        ("pairs with equal units", pairs, False, {"SHAPE": SHAPE}),
        ("of these, 3 units or more", busier, False, {"SHAPE": SHAPE}),
    ):
        sizes = " and ".join(f"{side.height:,}" for side in sets[0])
        largest = " and ".join(_largest_store(side) for side in sets[0])
        for group, columns in groups.items():
            try:
                scores = [
                    tell_apart(*pair, columns, seed=seed, by_store=by_store).mean
                    for pair, seed in zip(sets, seeds, strict=True)
                ]
                shown = f"{min(scores):.3f} to {max(scores):.3f}"
            except ValueError:
                shown = "too few stores"
            lines.append(f"| {name} | {group} | {shown} | {sizes} | {largest} |")
    return "\n".join(lines)


def _largest_store(products: pl.DataFrame) -> str:
    if products.is_empty():
        return "-"
    return f"{products['store_id'].value_counts()['count'].max() / products.height:.0%}"


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, nargs="+", required=True)
    parser.add_argument("--real", type=Path, required=True)
    parser.add_argument("--start", type=date.fromisoformat, required=True)
    parser.add_argument("--one-size", action="store_true")
    parser.add_argument("--seeds", type=int, nargs="+", default=[42, 7, 11, 23])
    chosen = parser.parse_args(arguments)
    made = pl.concat(
        describe_products(generated_sales(run, chosen.one_size), run_window(run)).with_columns(
            pl.format("{}/{}", pl.lit(run.name), "store_id").alias("store_id")
        )
        for run in chosen.runs
    )
    real = describe_products(pl.read_parquet(chosen.real), chosen.start)
    print(report(made, real, chosen.seeds))


if __name__ == "__main__":
    main()
