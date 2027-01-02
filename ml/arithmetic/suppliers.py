"""Overdue boxes, wrong bills and a score for each brand (2.2, 2.6 and 2.7)."""

from datetime import date, timedelta

import polars as pl

from arithmetic.shop import Tables
from arithmetic.stock import delivery_lines

GRACE = 2  # days after the promised day that do not count as late: few boxes come at a weekend
GAVE_UP = 7  # days late from which a line that ends without a box was called off by the shop
ANSWER = 5  # days within which a brand says that it does not have something


def check_bills(known: Tables) -> pl.DataFrame:
    """Every goods bill against the order's price times the units typed in."""
    due = pl.col("received_units") * pl.col("unit_cost_cents")
    rows = delivery_lines(known).filter(pl.col("bill_cents").is_not_null())
    return rows.with_columns(off_cents=pl.col("bill_cents") - due)


def why_missing(known: Tables) -> pl.DataFrame:
    """Order lines with pairs that will not come (2.4), and why, worked out from the dates.

    The records have one column for three things. `short`: the box came and the pairs were not in
    it. `called off`: the shop gave up on a line that was a week late. `refused`: the brand said no
    within days of the order. A shop that notes who cancelled does better than this.
    A box that was lost on the way and a brand that shut down are called `short` too.
    """
    made = ("supplier_id", "promised_day")
    orders = known["purchase_orders"].select("order_id", *made, "units", ordered="day")
    lines = known["receipts"].join(orders, on="order_id")
    box = ("supplier_id", "ordered", "promised_day", "day")
    landed = lines.filter(pl.col("received_units") > 0).select(box).unique()
    gone = lines.filter(pl.col("cancelled_units") > 0)
    rows = gone.join(landed.with_columns(box=pl.lit(True)), on=box, how="left")
    why = (
        pl.when(pl.col("box").fill_null(False))
        .then(pl.lit("short"))
        .when((pl.col("day") - pl.col("promised_day")).dt.total_days() >= GAVE_UP)
        .then(pl.lit("called off"))
        .when((pl.col("day") - pl.col("ordered")).dt.total_days() <= ANSWER)
        .then(pl.lit("refused"))
        .otherwise(pl.lit("short"))
    )
    keep = ("order_id", "delivery_id", "supplier_id", "day", "cancelled_units")
    return rows.with_columns(why=why).select(*keep, "why")


def boxes(known: Tables) -> pl.DataFrame:
    """What was ordered from a brand on one day for one day. Booked in on `came`, or null.

    The day is the one on which somebody typed it in. The box may have stood in the back before.
    Lines that were refused or called off are in no box. `short` says whether a line was short.
    """
    booked = pl.col("day").filter(pl.col("received_units") > 0).min()
    got = known["receipts"].group_by("order_id").agg(booked=booked)
    why = why_missing(known).group_by("order_id").agg(short=(pl.col("why") == "short").any())
    rows = known["purchase_orders"].join(got, on="order_id", how="left")
    rows = rows.join(why, on="order_id", how="left")
    in_it = pl.col("booked").is_not_null() | pl.col("short").fill_null(True)
    return (
        rows.filter(in_it)
        .group_by("supplier_id", "day", "promised_day")
        .agg(
            came=pl.col("booked").median().cast(pl.Date),
            lines=pl.len(),
            short=pl.col("short").fill_null(False).any(),
        )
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
