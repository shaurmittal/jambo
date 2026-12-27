"""Can a classifier tell one set of sales histories from another?

It measures the gap between generated and real data. It is not a model for the product: it is
fitted, scored and thrown away. The score is the AUC: take one product from each set, and it is
the chance that the classifier ranks the two the right way round. 0.5 is guessing and 1 is always
right.

Whole stores are held out. Products of one store are alike, so a classifier that had seen some of
a store's products would recognise the store and not the difference between the sets.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from typing import Final

import numpy as np
import polars as pl
from lightgbm import LGBMClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold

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
    """One row per store and product with every number of LEVEL and SHAPE.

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
        weekly_units=y.mean(),
        zero_weeks=(y == 0).mean(),
        dispersion=ratio(y.var(), y.mean()),
        best_week_share=ratio(y.max(), y.sum()),
        second_half_share=ratio(y.filter(late).sum(), y.sum()),
        week_to_week=pl.when(y.std() > 0).then(pl.corr(y, y.shift(1))),
        quiet_end_share=1 - (pl.col("place").filter(y > 0).max() + 1) / pl.len(),
    )
    weekday = whole.group_by(*keys, weekday=pl.col("date").dt.weekday()).agg(y.sum())
    from_weekdays = weekday.group_by(keys).agg(
        weekday_swing=ratio(y.max() - y.min(), y.mean()),
    )
    from_days = whole.group_by(keys).agg(
        zero_days=(y == 0).mean(), units_on_a_sale_day=y.filter(y > 0).mean()
    )
    return (
        from_weeks.join(from_weekdays, on=keys, how="left", validate="1:1")
        .join(from_days, on=keys, how="left", validate="1:1")
        .filter(pl.col("whole_weeks") >= LEAST_WEEKS, pl.col("weekly_units") > 0)
        .select(*keys, *LEVEL, *SHAPE)
        .sort(keys)
    )


def tell_apart(
    one: pl.DataFrame, other: pl.DataFrame, columns: Sequence[str], *, seed: int, folds: int = 5
) -> Score:
    """Fit on some stores of both sets and score on the rest, each store held out once.

    Every store counts the same, and so does each set, however many products they have.
    """
    parts = [one.with_columns(label=pl.lit(0)), other.with_columns(label=pl.lit(1))]
    both = pl.concat(parts).with_columns(store=pl.concat_str("label", "store_id", separator="|"))
    stores = tuple(part["store_id"].n_unique() for part in (one, other))
    if min(stores) < folds:
        raise ValueError(f"{folds} folds need at least {folds} stores in each set, not {stores}")
    weight = both.select(
        1 / (pl.len().over("store") * pl.col("store").n_unique().over("label"))
    ).to_series()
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
