"""Overdue boxes, wrong bills and a score for each brand (2.2, 2.6 and 2.7)."""

from datetime import date, timedelta

import polars as pl

from arithmetic.shop import Tables
from arithmetic.stock import delivery_lines

GRACE = 2  # days after the promised day that do not count as late: few boxes come at a weekend


def check_bills(known: Tables) -> pl.DataFrame:
    """Every goods bill against the order's price times the units typed in."""
    due = pl.col("received_units") * pl.col("unit_cost_cents")
    rows = delivery_lines(known).filter(pl.col("bill_cents").is_not_null())
    return rows.with_columns(off_cents=pl.col("bill_cents") - due)


def boxes(known: Tables) -> pl.DataFrame:
    """What was ordered from a brand on one day for one day. Booked in on `came`, or null.

    The day is the one on which somebody typed it in. The box may have stood in the back before.
    """
    got = (
        known["receipts"]
        .group_by("order_id")
        .agg(
            booked=pl.col("day").filter(pl.col("received_units") > 0).min(),
            got=pl.col("received_units").sum(),
            gone=pl.col("cancelled_units").sum(),
        )
    )
    rows = known["purchase_orders"].join(got, on="order_id", how="left")
    called_off = (pl.col("gone") > 0) & (pl.col("got") == 0)  # refused or called off: no short box
    rows = rows.with_columns(called_off=called_off.fill_null(False))
    return (
        rows.filter(~pl.col("called_off"))
        .group_by("supplier_id", "day", "promised_day")
        .agg(came=pl.col("booked").median().cast(pl.Date), short=(pl.col("gone") > 0).any())
        .with_columns(short=pl.col("short").fill_null(False))
        .sort("supplier_id", "day", "promised_day")
    )


def brand_scores(known: Tables, evening: date, pull: int = 10, least: int = 8) -> pl.DataFrame:
    """Late and short boxes of each brand, pulled to the shop's average as if by ten more boxes."""
    last = evening - timedelta(days=GRACE)
    # A box that is due and not there is late already.
    rows = boxes(known).filter((pl.col("promised_day") < last) | pl.col("came").is_not_null())
    days = (pl.col("came").fill_null(evening) - pl.col("promised_day")).dt.total_days()
    rows = rows.with_columns(late=days > GRACE)
    usual = rows.select(pl.col("late", "short").mean())
    if rows.is_empty():
        return rows.group_by("supplier_id").agg(boxes=pl.len())
    marks = [
        ((pl.col(k).sum() + pull * usual[k].item()) / (pl.len() + pull)).alias(k)
        for k in ("late", "short")
    ]
    out = rows.group_by("supplier_id").agg(pl.len().alias("boxes"), *marks)
    return out.with_columns(too_few=pl.col("boxes") < least).sort("supplier_id")


def further_wait(known: Tables, over: int, least: int = 10) -> tuple[float, float] | None:
    """Of this shop's boxes that were `over` days overdue: the middle and 9-in-10 further wait.

    None when there were too few. Boxes that never came are not in it, so it is a little hopeful.
    """
    rows = boxes(known).filter(pl.col("came").is_not_null())
    wait = rows.select(w=(pl.col("came") - pl.col("promised_day")).dt.total_days() - over)["w"]
    wait = wait.filter(wait > 0)
    if len(wait) < least:
        return None
    return float(wait.median()), float(wait.quantile(0.9, "nearest"))
