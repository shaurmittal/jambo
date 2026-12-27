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
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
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
    one: pl.DataFrame, other: pl.DataFrame, columns: Sequence[str], *, seed: int, folds: int = 5
) -> Score:
    """Fit on some stores of both sets and score on the rest, each store held out once.

    Every store counts the same, and so does each set, however many products they have.
    """
    parts = [one.with_columns(label=pl.lit(0)), other.with_columns(label=pl.lit(1))]
    both = pl.concat(parts).with_columns(store=pl.concat_str("label", "store_id", separator="|"))
    stores = _enough_stores(one, other, folds)
    weight = both.select(
        1 / (pl.len().over("store") * pl.col("store").n_unique().over("label"))
    ).to_series()
    x = both.select(pl.col(columns).cast(pl.Float64)).to_numpy()
    label, weights = both["label"].to_numpy(), (weight / weight.mean()).to_numpy()
    split = StratifiedGroupKFold(n_splits=folds, shuffle=True, random_state=seed)
    scores = []
    for fit, held_out in split.split(x, label, both["store"].to_numpy()):
        model = _classifier(seed).fit(x[fit], label[fit], sample_weight=weights[fit])
        chance = model.predict_proba(x[held_out])[:, 1]
        scores.append(
            float(roc_auc_score(label[held_out], chance, sample_weight=weights[held_out]))
        )
    return Score(float(np.mean(scores)), tuple(scores), (one.height, other.height), stores)


def tell_pairs_apart(
    one: pl.DataFrame,
    other: pl.DataFrame,
    columns: Sequence[str],
    *,
    seed: int,
    least_units: int = 1,
    folds: int = 5,
) -> Score:
    """As tell_apart, on pairs from pair_up, and every product counts the same.

    The stores are split first, and the pairs are made within each part. Pairs made before the
    split would put many halves on both sides of it. What one side then has too much of the
    other has too little of, and the classifier learns it the wrong way round: two sets that
    are the same scored 0.47, and 0.40 on one number.
    """
    stores = _enough_stores(one, other, folds)
    random = np.random.default_rng(seed)
    parts = []
    for part in (one, other):
        names = part["store_id"].unique().sort()
        fold = pl.Series(random.permutation(len(names)) % folds)
        numbered = pl.DataFrame({"store_id": names, "fold": fold})
        busy = part.filter(pl.col("units") >= least_units)
        parts.append(busy.join(numbered, on="store_id", how="left", validate="m:1"))
    scores, products = [], 0
    for number in range(folds):
        fit = pair_up(*(part.filter(pl.col("fold") != number) for part in parts), seed=seed)
        held_out = pair_up(*(part.filter(pl.col("fold") == number) for part in parts), seed=seed)
        if fit[0].is_empty() or held_out[0].is_empty():
            raise ValueError("A fold has no pairs")
        x, label = _stacked(fit, columns)
        model = _classifier(seed).fit(x, label)
        x, label = _stacked(held_out, columns)
        scores.append(float(roc_auc_score(label, model.predict_proba(x)[:, 1])))
        products += held_out[0].height
    return Score(float(np.mean(scores)), tuple(scores), (products, products), stores)


def _enough_stores(one: pl.DataFrame, other: pl.DataFrame, folds: int) -> tuple[int, int]:
    stores = (one["store_id"].n_unique(), other["store_id"].n_unique())
    if min(stores) < folds:
        raise ValueError(f"{folds} folds need at least {folds} stores in each set, not {stores}")
    return stores


def _stacked(
    pair: tuple[pl.DataFrame, pl.DataFrame], columns: Sequence[str]
) -> tuple[np.ndarray, np.ndarray]:
    x = pl.concat([side.select(pl.col(columns).cast(pl.Float64)) for side in pair]).to_numpy()
    return x, np.repeat([0, 1], [side.height for side in pair])


def _classifier(seed: int) -> LGBMClassifier:
    return LGBMClassifier(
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


def report(one: pl.DataFrame, other: pl.DataFrame, seeds: Sequence[int]) -> str:
    """Both tests, for the split and the pairing of every seed. `one` is the generated side.

    A product that sold one or two units has hardly a shape, so the pairs that sold at least
    three are scored on their own too.
    """

    def every(test: Callable[..., Score], columns: Sequence[str], **settings: int) -> str:
        try:
            scores = [test(one, other, columns, seed=seed, **settings) for seed in seeds]
        except ValueError as problem:
            return f"{problem} | -"
        means = [score.mean for score in scores]
        sizes = " and ".join(f"{size:,}" for size in scores[0].products)
        return f"{min(means):.3f} to {max(means):.3f} | {sizes}"

    lines = [
        "| Products | Numbers | AUC | Products on each side |",
        "|---|---|---:|---:|",
        f"| all | LEVEL | {every(tell_apart, LEVEL)} |",
        f"| all | SHAPE | {every(tell_apart, SHAPE)} |",
        f"| pairs with equal units | SHAPE | {every(tell_pairs_apart, SHAPE)} |",
        "| pairs with equal units, 3 or more | SHAPE | "
        f"{every(tell_pairs_apart, SHAPE, least_units=3)} |",
    ]
    return "\n".join(lines)


def by_number(one: pl.DataFrame, other: pl.DataFrame, seeds: Sequence[int]) -> str:
    """Which number of SHAPE tells pairs of equal units, 3 or more, apart. `one` is generated.

    Alone: the classifier sees that number and no other. Without: it sees all the others. Two
    numbers that say nearly the same hide each other in the second. The averages say in which
    direction a difference goes.
    """

    def score(columns: Sequence[str]) -> float:
        each = [tell_pairs_apart(one, other, columns, seed=n, least_units=3).mean for n in seeds]
        return float(np.mean(each))

    enough = pl.col("units") >= 3
    pairs = [pair_up(one.filter(enough), other.filter(enough), seed=seed) for seed in seeds]
    rows = []
    for name in SHAPE:
        alone, without = score([name]), score([column for column in SHAPE if column != name])
        made, real = (
            float(np.mean([pair[side][name].mean() for pair in pairs])) for side in (0, 1)
        )
        rows.append((alone, f"| {name} | {alone:.3f} | {without:.3f} | {made:.3f} | {real:.3f} |"))
    lines = [
        f"All of SHAPE: {score(SHAPE):.3f}, averaged over {len(seeds)} pairings.",
        "",
        "| Number | Alone | Without it | Average, generated | Average, real |",
        "|---|---:|---:|---:|---:|",
    ]
    return "\n".join(lines + [row for _, row in sorted(rows, reverse=True)])


def file_ends(sales: pl.DataFrame, start: date, weeks: int = WEEKS) -> str:
    """How many stores have their last sale in which week, and what all stores sold each week.

    A store whose file ends before the window does looks like a store whose products went quiet.
    """
    days = pl.col("date").is_between(start, start + timedelta(days=7 * weeks - 1))
    sold = sales.filter(days, pl.col("y") > 0).with_columns(week=week_of(start) + 1)
    last = sold.group_by("store_id").agg(pl.col("week").max())["week"].value_counts().sort("week")
    units = dict(sold.group_by("week").agg(pl.col("y").sum()).iter_rows())
    ends = ", ".join(f"week {week}: {count}" for week, count in last.iter_rows())
    each = ", ".join(f"{units.get(week, 0):,.0f}" for week in range(1, weeks + 1))
    return f"Stores by the week of their last sale, of {weeks}: {ends}\nUnits each week: {each}"


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, nargs="+", required=True)
    parser.add_argument("--real", type=Path, required=True)
    parser.add_argument("--start", type=date.fromisoformat, required=True)
    parser.add_argument("--one-size", action="store_true")
    parser.add_argument("--by-number", action="store_true", help="also say which number differs")
    parser.add_argument("--weeks", type=int, default=WEEKS, help="a shorter window, both sides")
    parser.add_argument("--seeds", type=int, nargs="+", default=[42, 7, 11, 23])
    chosen = parser.parse_args(arguments)
    made = pl.concat(
        describe_products(
            generated_sales(run, chosen.one_size), run_window(run, chosen.weeks), chosen.weeks
        ).with_columns(pl.format("{}/{}", pl.lit(run.name), "store_id").alias("store_id"))
        for run in chosen.runs
    )
    sales = pl.read_parquet(chosen.real)
    real = describe_products(sales, chosen.start, chosen.weeks)
    print(file_ends(sales, chosen.start, chosen.weeks) + "\n")
    print(report(made, real, chosen.seeds))
    if chosen.by_number:
        try:
            print("\n" + by_number(made, real, chosen.seeds))
        except ValueError as problem:
            print(f"\nNo table by number: {problem}")


if __name__ == "__main__":
    main()
