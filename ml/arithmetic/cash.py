"""Bills that are coming, running low, and what is free for stock (5.2, 5.4 and 5.8)."""

from dataclasses import dataclass
from datetime import date, timedelta

import polars as pl

from arithmetic.shop import Tables, between


def open_bills(known: Tables, evening: date) -> pl.DataFrame:
    """Bills that are not paid yet, the first due first. What a brand credited is taken off.

    A bill that was paid in part is not in it. The shop paid what it thinks it owes, and the rest
    is a question for the brand: `in_question`.
    """
    return _not_settled(known, evening).filter(pl.col("paid") == 0)


def in_question(known: Tables, evening: date) -> pl.DataFrame:
    """What is left of bills that were paid in part: ask the brand for a credit."""
    return _not_settled(known, evening).filter(pl.col("paid") > 0)


def _not_settled(known: Tables, evening: date) -> pl.DataFrame:
    lines = known["postings"]
    taken = lines.filter(pl.col("kind").is_in(["payment", "credit"]))
    paid = pl.col("cents").filter(pl.col("kind") == "payment").sum()
    taken = taken.group_by("reference").agg(off=pl.col("cents").sum(), paid=paid)
    return (
        lines.filter(pl.col("kind") == "invoice")
        .join(taken, on="reference", how="left")
        .with_columns(pl.col("off", "paid").fill_null(0))
        .with_columns(open_cents=pl.col("cents") - pl.col("off"))
        .filter(pl.col("open_cents") > 0)
        .with_columns(days_left=(pl.col("due_day") - evening).dt.total_days())
        .sort("due_day", "reference")
    )


def bills_due(known: Tables, evening: date, days: int) -> int:
    """Cents that fall due within so many days, and those that are overdue."""
    return open_bills(known, evening).filter(pl.col("days_left") <= days)["open_cents"].sum()


def bank(known: Tables, evening: date) -> int:
    return known["cash"].filter(pl.col("day") == evening)["cash_cents"].item()


def _moved(known: Tables, evening: date, days: int, *kinds: str) -> int:
    rows = between(known["postings"], evening, -days, 0)
    return rows.filter(pl.col("kind").is_in(kinds))["cents"].sum()


def weeks_in_the_bank(known: Tables, evening: date, look_back: int = 91) -> float | None:
    """How many usual weeks of payments the bank holds, if nothing more came in.

    A young shop is judged by the days it has. None in its first four weeks: no rent was paid yet.
    """
    days = min(look_back, (evening - known["store_days"]["day"].min()).days + 1)
    out = _moved(known, evening, days, "payment", "owner", "refund")
    return bank(known, evening) / (out / (days / 7)) if out > 0 and days >= 28 else None


@dataclass(frozen=True)
class Free:
    bank: int
    takings: int  # as in the days before
    refunds: int
    bills: int  # in the books and due
    other: int  # rent, wages and the like: as in the days before, less the bills already counted
    owner: int
    on_the_way: int  # ordered, not billed, and due in time by the brand's usual terms
    reserve: int

    @property
    def left(self) -> int:
        """What is left after all of it. Below zero the shop is that much short."""
        out = self.refunds + self.bills + self.other + self.owner + self.on_the_way + self.reserve
        return self.bank + self.takings - out

    @property
    def cents(self) -> int:
        return max(0, self.left)

    @property
    def short_cents(self) -> int:
        return max(0, -self.left)


def free_for_stock(known: Tables, evening: date, reserve_cents: int, days: int = 30) -> Free:
    """Money that is not spoken for. The owner picks the reserve."""
    due = open_bills(known, evening).filter(pl.col("days_left") <= days)
    goods = pl.col("reference").str.contains("/receipt/", literal=True)
    paid = between(known["postings"], evening, -days, 0).filter(pl.col("kind") == "payment", ~goods)
    other = max(0, paid["cents"].sum() - due.filter(~goods)["open_cents"].sum())
    return Free(
        bank=bank(known, evening),
        takings=_moved(known, evening, days, "sale"),
        refunds=_moved(known, evening, days, "refund"),
        bills=due["open_cents"].sum(),
        other=other,
        owner=_moved(known, evening, days, "owner"),
        on_the_way=_on_the_way(known, evening, days),
        reserve=reserve_cents,
    )


def _on_the_way(known: Tables, evening: date, days: int, usual_terms: int = 30) -> int:
    bills = known["postings"].filter(
        pl.col("kind") == "invoice", pl.col("reference").str.contains("/receipt/", literal=True)
    )
    terms = bills.group_by(supplier_id=pl.col("reference").str.split("/receipt/").list.first()).agg(
        terms=(pl.col("due_day") - pl.col("day")).dt.total_days().median()
    )
    done = (
        known["receipts"]
        .group_by("order_id")
        .agg(done=pl.col("received_units").sum() + pl.col("cancelled_units").sum())
    )
    rows = (
        known["purchase_orders"]
        .join(done, on="order_id", how="left")
        .join(terms, on="supplier_id", how="left")
        .with_columns(rest=(pl.col("units") - pl.col("done").fill_null(0)).clip(lower_bound=0))
        # An overdue box may come tomorrow.
        .with_columns(comes=pl.max_horizontal("promised_day", pl.lit(evening + timedelta(days=1))))
    )
    falls = pl.col("comes") + pl.duration(days=pl.col("terms").fill_null(usual_terms))
    rows = rows.filter(falls <= evening + timedelta(days=days))
    return rows.select((pl.col("rest") * pl.col("unit_cost_cents")).sum()).item()


def cannot_wait(known: Tables, evening: date, days: int = 14) -> int:
    """Cents for rent, wages and the like in the next days, which come before any brand.

    Few of these bills are in the books before their day. So it is the larger of two: what is in
    the books, and what was paid on the same days of last month.
    """
    goods = pl.col("reference").str.contains("/receipt/", literal=True)
    booked = open_bills(known, evening).filter(~goods, pl.col("days_left") <= days)
    before = between(known["postings"], evening, -30, days - 30)
    before = before.filter(pl.col("kind") == "payment", ~goods)
    return max(booked["open_cents"].sum(), before["cents"].sum())


def overdue(known: Tables, evening: date) -> pl.DataFrame:
    """Overdue bills of brands, the oldest first, and whether each can be paid with those before it.

    What cannot wait for the next two weeks is set aside first. Most bills in our world go late with
    the money in the bank: nobody had got round to them. What a shop disputes before it pays
    anything is in the list too: no record says so.
    """
    goods = pl.col("reference").str.contains("/receipt/", literal=True)
    late = open_bills(known, evening).filter(pl.col("days_left") < 0, goods)
    has = bank(known, evening) - cannot_wait(known, evening)
    return late.with_columns(can_pay_now=pl.col("open_cents").cum_sum() <= has)
