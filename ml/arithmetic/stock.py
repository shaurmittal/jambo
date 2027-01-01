"""Deliveries typed wrong, what vanishes, and what to count next (1.5, 1.6 and 1.7)."""

from datetime import date

import polars as pl

from arithmetic.shop import Tables, on_record, sizes


def delivery_lines(known: Tables) -> pl.DataFrame:
    """Every line that was typed in, beside its order and its bill."""
    orders = known["purchase_orders"].select(
        "order_id", "supplier_id", "promised_day", "unit_cost_cents", ordered="units"
    )
    bills = known["postings"].filter(pl.col("kind") == "invoice")
    bills = bills.group_by("reference").agg(bill_cents=pl.col("cents").sum())
    return (
        known["receipts"]
        .join(orders, on="order_id")
        .with_columns(reference=pl.col("supplier_id") + "/receipt/" + pl.col("delivery_id"))
        .join(bills, on="reference", how="left")
    )


def check_deliveries(known: Tables) -> pl.DataFrame:
    """`ask`: order and bill both say another number, or there is no bill and the order does.

    `look`: one of the two says another number. Mostly a part of the order comes later.
    """
    # What came or was called off up to that minute, this line with it. Later lines do not count:
    # on the morning itself nobody has them.
    lines = delivery_lines(known).sort("order_id", "at")
    done = (pl.col("received_units") + pl.col("cancelled_units")).cum_sum().over("order_id")
    rows = lines.with_columns(done=done).with_columns(pl.col("done").max().over("order_id", "at"))
    # A line of none that has a bill is the worst mistake of all: a box that nobody booked in.
    rows = rows.filter((pl.col("received_units") > 0) | (pl.col("bill_cents") > 0))
    left = pl.col("ordered") - (pl.col("done") - pl.col("received_units"))
    bill = pl.col("bill_cents") != pl.col("received_units") * pl.col("unit_cost_cents")
    rows = rows.with_columns(off_order=pl.col("received_units") != left, off_bill=bill)
    both = pl.col("off_order") & pl.col("off_bill").fill_null(True)
    one = pl.col("off_order") | pl.col("off_bill").fill_null(False)
    return rows.with_columns(
        verdict=pl.when(both).then(pl.lit("ask")).when(one).then(pl.lit("look")).otherwise(None)
    )


def usually_held(known: Tables) -> float:
    """Units on record on a middle day of all that the shop can look back on."""
    units = (
        known["snapshots"].group_by("day").agg(pl.col("recorded_units").clip(lower_bound=0).sum())
    )
    return float(units["recorded_units"].median() or 0)


def vanished(known: Tables) -> float | None:
    """Units that counts took off, less those they added, for 100 units usually held.

    What a bulk buyer took is no loss: the books have money for that size on that day.
    """
    books = known["postings"].filter(pl.col("kind") == "clearing")
    name = pl.col("reference").str.strip_prefix("clearing/").str.replace(r"/[0-9-]{10}$", "")
    bought = books.select("day", variant_id=name)
    counts = known["adjustments"].join(bought, on=["day", "variant_id"], how="anti")
    held = usually_held(known)
    return -100 * counts["delta_units"].sum() / held if held else None


def count_next(known: Tables, evening: date, how_many: int = 20) -> pl.DataFrame:
    """The sizes with the most money on record, which is where a wrong number costs most."""
    worth = pl.col("recorded_units").clip(lower_bound=0) * pl.col("cost_cents")
    rows = on_record(known, evening).join(sizes(known), on="variant_id").with_columns(worth=worth)
    return rows.sort(["worth", "variant_id"], descending=[True, False]).head(how_many)
