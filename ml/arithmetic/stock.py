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

    Pairs that were typed in and never came are taken off: a count misses them too, and nobody
    took them.

    What a bulk buyer took is no loss: the books have money for that size on that day. Nor is what
    went back to a brand. Only `brand_deals` says which that was, and an export has no such table:
    without it those pairs look lost.
    """
    books = known["postings"].filter(pl.col("kind") == "clearing")
    name = pl.col("reference").str.strip_prefix("clearing/").str.replace(r"/[0-9-]{10}$", "")
    bought = books.select("day", variant_id=name)
    counts = known["adjustments"].join(bought, on=["day", "variant_id"], how="anti")
    if "brand_deals" in known:
        agreed = known["brand_deals"].filter("agreed").select("variant_id", asked="day")
        gone = counts.join(agreed, on="variant_id")
        after = (pl.col("day") - pl.col("asked")).dt.total_days()
        # It leaves on the next morning on which the shop is open.
        gone = gone.filter(after.is_between(1, 4), pl.col("delta_units") < 0)
        counts = counts.join(gone, on=["day", "variant_id"], how="anti")
    held = usually_held(known)
    gone = -counts["delta_units"].sum() - typed_too_many(known)
    return 100 * gone / held if held else None


def typed_too_many(known: Tables) -> float:
    """Pairs that were typed in beyond those on the brand's bill, less those typed in too few.

    Only of lines that differ from the order as well: a bill alone can be the one that is wrong.
    """
    if not {"receipts", "purchase_orders", "postings"} <= known.keys():
        return 0.0
    odd = check_deliveries(known).filter(pl.col("verdict") == "ask", pl.col("bill_cents") > 0)
    return (odd["received_units"] - odd["bill_cents"] / odd["unit_cost_cents"]).sum()


def since_counted(known: Tables, evening: date) -> pl.DataFrame:
    """Each size on record with its cost, its last count and what moved since."""
    counts = known["adjustments"].group_by("variant_id").agg(counted=pl.col("day").max())
    rows = on_record(known, evening).join(
        sizes(known).select("variant_id", "cost_cents", "launch_day"), on="variant_id"
    )
    rows = rows.join(counts, on="variant_id", how="left")
    came = known["receipts"].filter(pl.col("received_units") > 0)
    moves = pl.concat([x.select("variant_id", "day") for x in (known["sales"], came)])
    moves = moves.join(counts, on="variant_id", how="left")
    moves = moves.filter(pl.col("counted").is_null() | (pl.col("day") > pl.col("counted")))
    moved = moves.group_by("variant_id").agg(moves=pl.len())
    rows = rows.join(moved, on="variant_id", how="left")
    opened = known["store_days"]["day"].min()
    since = pl.coalesce("counted", pl.max_horizontal("launch_day", pl.lit(opened)))
    return rows.with_columns(
        pl.col("moves").fill_null(0).cast(pl.Int64),
        days=(pl.lit(evening) - since).dt.total_days().clip(lower_bound=0),
        units=pl.col("recorded_units").clip(lower_bound=0),
    )


# Money on record, and how often it moved since somebody last looked. A size that was counted and
# did not move since is as right as it was.
FIRST = (pl.col("moves") * (pl.col("units") + 1)).sqrt() * pl.col("cost_cents")


def count_next(known: Tables, evening: date, how_many: int = 20) -> pl.DataFrame:
    """The sizes to count next: much money on record, and many movements since the last count.

    Our records also have the counts that found nothing wrong. A real system may not keep those, and
    then a size that was found right would come again.
    """
    rows = since_counted(known, evening).with_columns(first=FIRST)
    rows = rows.filter(pl.col("first") > 0)
    return rows.sort(["first", "variant_id"], descending=[True, False]).head(how_many)
