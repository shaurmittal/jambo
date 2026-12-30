"""Side doors that only show up when something is fitted.

The question is never whether hidden demand can be guessed at all. It can: an empty shelf in a
busy week says a lot, and any store owner could work that out. The question is whether columns
that should mean nothing (row numbers, clock digits, the books, the wording of an order) make
the guess better. So each question is answered twice, with honest columns and with the others
added, and whole stores are held out.

The fits are small, measured and thrown away. No forecasting model is trained here.
"""

from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from typing import Final

import numpy as np
import polars as pl
from lightgbm import LGBMClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold

from jambo_ml.simulate.audit.tables import (
    VARIANT,
    VARIANT_DAY,
    Export,
    Result,
    Truth,
    compared,
    with_local_day,
)
from jambo_ml.simulate.weekly import on_the_list
from jambo_ml.simulate.world.supplier_stock import ANSWERS_IN_DAYS

# Two fits on the same rows differ by about this much with nothing to find. More is a side door.
MARGIN: Final = 0.01
_MOST_ROWS: Final = 60_000
# One shuffle moves the honest score by up to 0.02 in a run of 16 stores, so it is averaged.
SHUFFLES: Final = 5
# One sample of rows moves the difference by about 0.01 either way, as much as the margin. So every
# check with more rows than fit in one is done on this many, also when the first one holds.
SAMPLES: Final = 4

HONEST: Final = (
    "sold",
    "sold_7",
    "sold_28",
    "sold_ever_a_day",
    "record",
    "record_before",
    "came_in",
    "empty_28",
    "days_since_launch",
    "size_index",
    "weekday",
    "off",
    "list_price_cents",
    "style_sold_28",
    "store_sold",
    "store_sold_28",
    "size_sold",
    "size_empty",
)
NUMBERS: Final = (
    "count_number",
    "rows_today",
    "sales_numbers_span",
    "last_sale_micro",
    "last_sale_milli",
    "store_last_micro",
    "place_in_catalog",
)
BOOKS: Final = (
    "cash_cents",
    "payable_cents",
    "cash_moved",
    "bills_today",
    "payments_today",
    "credits_today",
    "refunds_today",
)
ORDERS: Final = (
    "ordered_tonight",
    "ordered_next_7",
    "order_place",
    "order_wait",
    "cost_against_list",
    "part_box",
    "cancelled",
    "adjusted",
    "adjusted_next_7",
)


def empty_shelf_days(export: Export) -> pl.DataFrame:
    """One row per variant and day that began or ended with nothing on the record.

    It has the honest columns and all the others. Every one comes from the export.
    """
    catalog = export.table("catalog").with_columns(
        place_in_catalog=pl.int_range(pl.len()).over("store_id")
    )
    sales = export.table("sales")
    sold = sales.group_by(VARIANT_DAY).agg(
        sold=pl.col("units").sum(),
        off=pl.col("discount_bps").max(),
        last_sale_micro=(pl.col("at").dt.microsecond() % 1000).last(),
        last_sale_milli=(pl.col("at").dt.microsecond() // 1000).last(),
    )
    store_day = sales.group_by("store_id", "day").agg(
        store_sold=pl.len(),
        sales_numbers_span=pl.col("sequence").max() - pl.col("sequence").min() - pl.len(),
        store_last_micro=(pl.col("at").dt.microsecond() % 1000).last(),
    )
    # A supplier that has none left says so within days, for weeks on end (supplier_stock). The
    # owner knows that, so it is no side door. Other orders are called off around the promised day.
    placed = export.table("purchase_orders").select("store_id", "order_id", placed="day")
    answered = (pl.col("day") - pl.col("placed")).dt.total_days() <= ANSWERS_IN_DAYS[1]
    came = (
        export.table("receipts")
        .join(placed, on=["store_id", "order_id"], how="left")
        .group_by(VARIANT_DAY)
        .agg(
            came_in=pl.col("received_units").sum(),
            part_box=pl.col("delivery_id").str.ends_with("/partial").any().cast(pl.Int64),
            cancelled=pl.col("cancelled_units")
            .filter(~answered.fill_null(False) | (pl.col("received_units") > 0))
            .sum(),
        )
    )
    adjusted = (
        export.table("adjustments").group_by(VARIANT_DAY).agg(adjusted=pl.col("delta_units").sum())
    )
    # Cost and full price are those of the day. With price_rises the catalog's are of the first one.
    ordered = (
        _on_the_list(export, export.table("purchase_orders"))
        .with_columns(order_place=pl.int_range(pl.len()).over("store_id", "day"))
        .group_by(VARIANT_DAY)
        .agg(
            ordered_tonight=pl.col("units").sum(),
            order_place=pl.col("order_place").min(),
            order_wait=(pl.col("promised_day") - pl.col("day")).dt.total_days().min(),
            cost_against_list=(pl.col("unit_cost_cents") / pl.col("cost_cents")).min(),
        )
    )
    kinds = {
        "bills_today": "invoice",
        "payments_today": "payment",
        "credits_today": "credit",
        "refunds_today": "refund",
    }
    books = (
        export.table("cash")
        .sort("store_id", "day")
        .select(
            "store_id",
            "day",
            "cash_cents",
            "payable_cents",
            cash_moved=pl.col("cash_cents").diff().over("store_id"),
        )
        .join(
            export.table("postings")
            .group_by("store_id", "day")
            .agg(**{name: (pl.col("kind") == kind).sum() for name, kind in kinds.items()}),
            on=["store_id", "day"],
            how="left",
        )
    )
    snapshots = export.table("snapshots").select(
        *VARIANT_DAY, record="recorded_units", count_number="sequence"
    )
    days = (
        _on_the_list(export, snapshots)
        .join(
            catalog.select(
                *VARIANT,
                "style_id",
                "color",
                "size_index",
                "launch_day",
                "place_in_catalog",
            ),
            on=VARIANT,
        )
        .join(sold, on=VARIANT_DAY, how="left")
        .join(came, on=VARIANT_DAY, how="left")
        .join(adjusted, on=VARIANT_DAY, how="left")
        .join(ordered, on=VARIANT_DAY, how="left")
        .join(store_day, on=["store_id", "day"], how="left")
        .join(books, on=["store_id", "day"], how="left")
        .with_columns(
            pl.col("sold", "came_in", "store_sold", "off", "ordered_tonight").fill_null(0)
        )
        .with_columns(pl.col("adjusted").fill_null(0))
        .sort(VARIANT_DAY)
    )

    def last(column: str, count: int) -> pl.Expr:
        return pl.col(column).rolling_sum(count, min_samples=1).over(VARIANT)

    def coming(column: str) -> pl.Expr:
        total = pl.col(column).cum_sum().over(VARIANT)
        ahead = total.shift(-7).over(VARIANT)
        return pl.coalesce(ahead, total.last().over(VARIANT)) - total

    day_count = pl.int_range(1, pl.len() + 1).over(VARIANT)
    numbers_today = pl.col("count_number").min().over("store_id", "day")
    return (
        days.with_columns(
            empty=(pl.col("record") <= 0).cast(pl.Int64),
            record_before=pl.col("record").shift(1).over(VARIANT),
            sold_7=last("sold", 7),
            sold_28=last("sold", 28),
            sold_ever_a_day=pl.col("sold").cum_sum().over(VARIANT) / day_count,
            days_since_launch=(pl.col("day") - pl.col("launch_day")).dt.total_days(),
            weekday=pl.col("day").dt.weekday(),
            ordered_next_7=coming("ordered_tonight"),
            adjusted_next_7=coming("adjusted"),
            first_number=numbers_today,
        )
        .with_columns(
            empty_28=last("empty", 28),
            style_sold_28=pl.col("sold_28").sum().over("store_id", "style_id", "color", "day"),
            store_sold_28=pl.col("sold_28").sum().over("store_id", "day"),
            size_sold=pl.col("sold").sum().over("store_id", "size_index", "day"),
            size_empty=pl.col("empty").mean().over("store_id", "size_index", "day"),
            rows_today=pl.col("first_number")
            - pl.col("first_number").shift(1).over(VARIANT)
            - pl.len().over("store_id", "day"),
        )
        .filter((pl.col("record") <= 0) | (pl.col("record_before") <= 0))
    )


def _on_the_list(export: Export, rows: pl.DataFrame) -> pl.DataFrame:
    return on_the_list(export.folder, rows.lazy()).collect()


def _fit(rows: pl.DataFrame, columns: Sequence[str], folds: int = 4) -> float:
    """The AUC on held-out stores, averaged over the folds. 0.5 is guessing, 1 is always right."""
    inputs = rows.select(pl.col(columns).cast(pl.Float64)).to_numpy()
    answer = rows["answer"].to_numpy()
    stores = rows["store_id"].to_numpy()
    scores = []
    for train, test in GroupKFold(min(folds, rows["store_id"].n_unique())).split(
        inputs, answer, stores
    ):
        if len(np.unique(answer[train])) < 2 or len(np.unique(answer[test])) < 2:
            continue
        model = LGBMClassifier(
            n_estimators=80, num_leaves=31, learning_rate=0.1, random_state=0, n_jobs=1, verbose=-1
        )
        model.fit(inputs[train], answer[train])
        scores.append(roc_auc_score(answer[test], model.predict_proba(inputs[test])[:, 1]))
    return float(np.mean(scores)) if scores else float("nan")


def _real_and_shuffled(
    rows: pl.DataFrame, columns: Sequence[str], extra: Sequence[str]
) -> tuple[float, list[float]]:
    """The fit with a group of columns, and the fits with that group shuffled in each store."""
    real = _fit(rows, columns)
    return real, [
        _fit(
            rows.with_columns(pl.struct(extra).shuffle(seed=seed).over("store_id").struct.unnest()),
            columns,
        )
        for seed in range(1, SHUFFLES + 1)
    ]


def _with_and_without(
    rows: pl.DataFrame, honest: Sequence[str], doors: dict[str, Sequence[str]], question: str
) -> list[Result]:
    """One result per group of columns: the fit with the group, and the same fit without what
    the group says.

    For the second fit the group's columns are shuffled among the rows of each store. So both
    fits have equally many columns, and what is left between them is what the columns know. It is
    done SHUFFLES times on each of SAMPLES samples of the rows, and the average decides. One
    sample alone, the first, decided until 29 Dec 2026. Each is in the detail.
    """
    if rows["store_id"].n_unique() < 2 or rows["answer"].n_unique() < 2:
        return [compared(name, question, "AUC", None, None, MARGIN) for name in doors]
    samples = (
        [rows.sample(_MOST_ROWS, seed=seed) for seed in range(SAMPLES)]
        if rows.height > _MOST_ROWS
        else [rows]
    )
    yes = float(np.mean([sample["answer"].mean() for sample in samples]))
    detail = f"{len(samples)} x {samples[0].height:,} rows, {yes:.1%} of them yes."
    results = []
    for name, extra in doors.items():
        columns = [*honest, *extra]
        with ThreadPoolExecutor(SAMPLES) as pool:
            fits = list(
                pool.map(
                    lambda sample, columns=columns, extra=extra: _real_and_shuffled(
                        sample, columns, extra
                    ),
                    samples,
                )
            )
        with_door = float(np.mean([real for real, _ in fits]))
        average = float(np.mean([shuffled for _, shuffled in fits]))
        if np.isnan(with_door) or np.isnan(average):
            results.append(compared(name, question, "AUC", None, None, MARGIN, detail))
            continue
        ahead = [real - float(np.mean(shuffled)) for real, shuffled in fits]
        spread = (
            f" Honest is the average of {SHUFFLES} shuffles of each sample. Ahead by sample: "
            f"{', '.join(f'{one:+.4f}' for one in ahead)}."
        )
        results.append(compared(name, question, "AUC", with_door, average, MARGIN, detail + spread))
    return results


def lost_shoppers(export: Export, truth: Truth) -> list[Result]:
    """On an empty shelf, do odd columns show better whether somebody asked and was turned away?"""
    missed = with_local_day(truth.wishes(), export.table("stores")).filter(
        pl.col("fulfilled_variant").is_null() | (pl.col("fulfilled_variant") != pl.col("wanted"))
    )
    asked = missed.select("store_id", "day", variant_id="wanted").unique()
    rows = empty_shelf_days(export)
    rows = rows.join(asked.with_columns(answer=pl.lit(1)), on=VARIANT_DAY, how="left").with_columns(
        pl.col("answer").fill_null(0)
    )
    return _with_and_without(
        rows,
        HONEST,
        {
            "lost shoppers from numbers and clocks": NUMBERS,
            "lost shoppers from the books": BOOKS,
            "lost shoppers from orders and counts": ORDERS,
            "lost shoppers from all of these": (*NUMBERS, *BOOKS, *ORDERS),
        },
        "On a day with an empty shelf, did a shopper want the item and not get it?",
    )


TILL_HONEST: Final = (
    "hour",
    "day_number",
    "number_in_day",
    "gap_before",
    "gap_after",
    "weekday",
    "discount_bps",
    "paid_cents",
    "size_index",
    "record_before",
    "sold_28",
    "peers_empty",
    "peers_empty_share",
    "peers",
)
TILL_DOORS: Final = (
    "sequence",
    "second",
    "milli",
    "micro",
    "keyed_in_late",
    "comes_back",
)


def sales_at_the_till(export: Export) -> pl.DataFrame:
    """One row per sale, with what the shelf looked like for the items in the same size."""
    catalog = export.table("catalog").select(*VARIANT, "size_index")
    sold = export.table("sales").group_by(VARIANT_DAY).agg(sold=pl.col("units").sum())
    shelf = (
        export.table("snapshots")
        .select(*VARIANT_DAY, record="recorded_units")
        .join(sold, on=VARIANT_DAY, how="left")
        .join(catalog, on=VARIANT)
        .with_columns(pl.col("sold").fill_null(0))
        .sort(VARIANT_DAY)
        .with_columns(sold_28=pl.col("sold").rolling_sum(28, min_samples=1).over(VARIANT))
        .with_columns(empty=pl.col("record") <= 0)
    )
    size_day = ["store_id", "size_index", "day"]
    peers = shelf.group_by(size_day).agg(
        peers=pl.len(),
        peers_empty=pl.col("empty").sum(),
        peers_empty_share=(pl.col("empty") * pl.col("sold_28")).sum()
        / (pl.col("sold_28").sum() + 1),
    )
    before = shelf.select(*VARIANT, "sold_28", pl.col("day").dt.offset_by("1d"), "record").rename(
        {"record": "record_before"}
    )
    returned = export.table("returns").select("store_id", event_id="sale_id", comes_back=pl.lit(1))
    at = pl.col("at")
    return (
        export.table("sales")
        .sort("store_id", "at")
        .with_columns(
            hour=at.dt.hour(),
            weekday=pl.col("day").dt.weekday(),
            day_number=pl.col("day").dt.epoch("d"),
            number_in_day=pl.int_range(pl.len()).over("store_id", "day"),
            second=at.dt.second(),
            milli=at.dt.microsecond() // 1000,
            micro=at.dt.microsecond() % 1000,
            gap_before=at.diff().over("store_id").dt.total_microseconds(),
            gap_after=at.diff(-1).over("store_id").dt.total_microseconds().abs(),
            keyed_in_late=(pl.col("available_at") > at).cast(pl.Int64),
        )
        .join(catalog, on=VARIANT)
        .join(before, on=VARIANT_DAY, how="left")
        .join(peers, on=size_day, how="left")
        .join(returned, on=["store_id", "event_id"], how="left")
        .with_columns(pl.col("comes_back").fill_null(0))
    )


def second_choices(export: Export, truth: Truth) -> list[Result]:
    """Does a line on the till show that the shopper had wanted something else?"""
    # What they took home, and not what the till says: a pair can be rung up as another one.
    asked = truth.wishes().select(
        "store_id", "wanted", took="fulfilled_variant", event_id="sale_event_id"
    )
    rows = (
        sales_at_the_till(export)
        .join(asked, on=["store_id", "event_id"])
        .with_columns(answer=(pl.col("wanted") != pl.col("took")).cast(pl.Int64))
    )
    return _with_and_without(
        rows,
        TILL_HONEST,
        {"second choices from numbers and clocks": TILL_DOORS},
        "Was this sale the shopper's second choice?",
    )
