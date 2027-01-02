"""What a run did to each shop's worth, with the stock that is left valued at what it could fetch.

A comparison of two ways to run a shop needs one number that neither can game. Gross margin on
what was sold is not it: a shop that never marks down has the best margin on every sale and a
back room full of shoes nobody wants, and a shop that buys three times the stock sells more and
is not charged for what it holds (reality audit, Agent 3, findings 1 and 2). So this adds up the
whole run:

    trading result = sales - refunds + what leftovers fetched in bulk
                     - goods bought (supplier bills less the suppliers' credits)
                     - rent, wages, freight, card fees, interest on a credit line and every
                       other bill of trading
                     + stock at the end - stock at the start

and it values the stock at the end three ways, side by side, because nobody has measured which is
right for a small shop:

- **at cost**: every unit is worth what it cost. Kind to whoever holds dead stock.
- **what it could fetch**: the units that the shop's own shoppers would ask for within so many
  weeks (26, and 13 beside it) are worth their cost. The rest fetch what a bulk buyer pays this
  shop for leftovers. How fast a variant is asked for is the truth of the run: first choices in
  the last 91 days, or over the whole run when that is faster (a seasonal item out of its season).
- **sold up**: every unit fetches only what the bulk buyer pays.

**A shop that closed has only the last of these.** Its stock is worth what a bulk buyer pays and
nothing else, so all four results of a closed shop are the sold-up one. Without that a shop that
bought ten times its stock and went under in March scored better at cost than one that traded all
year (found by an audit, Dec 31, 2026).

Money the owner took home, a loan, what is paid back on it, and a bill that the owner paid from
their own pocket are not in the trading result: they move money between the shop and the people
behind it, and say nothing of how it traded. They are listed beside it. **The interest of a loan
is inside its repayments and cannot be told apart, so it is not in the result either:** a plan
that only works with a loan is flattered by that much.

A bill from somebody this does not know stops it. The first version took every unknown name for
a supplier, and everything from the bank for financing, which left the card fees (1 to 3% of
takings) out of every result.

This reads the hidden layer. It is for judging the simulator and the ways to run a shop in it,
after the fact. Nothing here may become a model's feature or an owner's knowledge.

OUR ASSUMPTIONS: the 26 and 13 weeks, the 91 days, and that a unit which will sell is worth its
cost and no more. The bulk buyer's price is each shop's own draw (level_shelves), 25% of cost for
a shop without one.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path
from typing import Final

import polars as pl

from jambo_ml.simulate.observations.hidden import HiddenLog
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.storage.parquet import tables_of, to_arrow

HORIZONS_WEEKS: Final = (26, 13)
LOOKS_BACK_DAYS: Final = 91
USUAL_SALVAGE_PCT: Final = 25
# Whose every bill is a cost of trading. "events" is what a shop spends to win shoppers back.
_TRADING: Final = ("landlord", "staff", "carrier", "premises", "events")
# What the bank bills. The first two are costs of trading: what cards cost, and the interest on
# a credit line. The rest moves money to and from the bank.
_BANK_COSTS: Final = {"cards": "card fees", "line": "interest"}
_BANK_MONEY: Final = ("loan", "new-loan", "line-taken", "line-back")
_FINANCING: Final = ("bank", "owner")
_UNKNOWN: Final = "unknown"


@dataclass(frozen=True)
class InMemory:
    """One shop's run that was never written to a folder, for audit/paired.py."""

    observed: ObservedLog
    hidden: HiddenLog
    resolved: Mapping[str, object]  # what the manifest says of the shop

    def table(self, layer: str, name: str) -> pl.DataFrame:
        log = getattr(self, layer)
        return pl.from_arrow(to_arrow(tables_of(type(log))[name], getattr(log, name)))


Run = Path | InMemory


def _observed(run: Run, table: str) -> pl.DataFrame:
    if isinstance(run, InMemory):
        return run.table("observed", table)
    return pl.read_parquet(run / "observed" / f"synthetic_observed_{table}.parquet")


def _hidden(run: Run, table: str, empty: Mapping[str, pl.DataType] | None = None) -> pl.DataFrame:
    if isinstance(run, InMemory):
        return run.table("hidden", table)
    file = run / "hidden" / f"synthetic_hidden_{table}.parquet"
    if not file.exists():  # a table with no rows in the whole run is not written at all
        return pl.DataFrame(schema=empty)
    return pl.read_parquet(file)


def _shops(run: Run) -> pl.DataFrame:
    """Of each shop what the manifest says: its money on the first morning and its bulk price."""
    if isinstance(run, InMemory):
        (shop,) = run.observed.stores
        about = {"store_id": shop.store_id, "currency": shop.currency}
        shops = [about | {"source": {"resolved": run.resolved}}]
    else:
        shops = json.loads((run / "manifest.json").read_text())["scenario"]["stores"]
    rows = []
    for shop in shops:
        resolved = shop.get("source", {}).get("resolved", {})
        shelves = resolved.get("level_shelves") or {}
        rows.append(
            {
                "store_id": shop["store_id"],
                "currency": shop["currency"],
                "opening_cash_cents": resolved.get("opening_cash_cents"),
                "salvage_pct": shelves.get("clearing_pct", USUAL_SALVAGE_PCT),
            }
        )
    schema = {
        "store_id": pl.Utf8,
        "currency": pl.Utf8,
        "opening_cash_cents": pl.Int64,
        "salvage_pct": pl.Int64,
    }
    return pl.DataFrame(rows, schema=schema)


def _who(reference: pl.Expr) -> pl.Expr:
    """Who a line of the books is about, by the first parts of its name.

    "goods" for a supplier's or a second seller's (two_sellers.py), "bank" and "owner" for money
    that only moves, and the name of the cost for every bill of trading.
    """
    parts = reference.str.split("/")
    first, second = parts.list.first(), parts.list.get(1, null_on_oob=True)
    bank = (
        pl.when(second.is_in(list(_BANK_COSTS)))
        .then(second.replace_strict(_BANK_COSTS, default=None, return_dtype=pl.Utf8))
        .when(second.is_in(_BANK_MONEY))
        .then(pl.lit("bank"))
        .otherwise(pl.lit(_UNKNOWN))
    )
    return (
        pl.when(first.str.contains(r"^(wholesaler-of-)?supplier-"))
        .then(pl.lit("goods"))
        .when(first == "bank")
        .then(bank)
        .when(first == "owner")
        .then(pl.lit("owner"))
        .when(first.is_in(_TRADING))
        .then(first)
        .otherwise(pl.lit(_UNKNOWN))
    )


def money(run: Run) -> pl.DataFrame:
    """One row per shop: every kind of line in its books, added up over the run."""
    postings = _observed(run, "postings").with_columns(_who(pl.col("reference")).alias("who"))
    # A sale, a refund and a sale to the bulk buyer are named by their own line. Everything else
    # has to be somebody's.
    named = pl.col("kind").is_in(("invoice", "credit", "payment", "loan", "owner"))
    strangers = postings.filter(named & (pl.col("who") == _UNKNOWN))
    if strangers.height:
        some = sorted(strangers["reference"].unique().to_list())[:5]
        raise ValueError(f"The scorecard does not know who these are from: {some}")

    def total(name: str, *, kind: str, who: str | None = None, but: bool = False) -> pl.Expr:
        rows = pl.col("kind") == kind
        if who is not None:
            rows &= (pl.col("who") != who) if but else (pl.col("who") == who)
        return pl.col("cents").filter(rows).sum().alias(name)

    trading_bill = (pl.col("kind") == "invoice") & ~pl.col("who").is_in(("goods", *_FINANCING))
    return postings.group_by("store_id").agg(
        total("sales_cents", kind="sale"),
        total("refunds_cents", kind="refund"),
        total("clearing_cents", kind="clearing"),
        total("goods_billed_cents", kind="invoice", who="goods"),
        # A credit on a supplier's bill is the supplier's. A credit on any other bill is the owner
        # paying it from their own pocket: the bill stays a cost, and the money is the owner's.
        total("credits_cents", kind="credit", who="goods"),
        total("owner_paid_bills_cents", kind="credit", who="goods", but=True),
        pl.col("cents").filter(trading_bill).sum().alias("bills_cents"),
        total("wages_cents", kind="invoice", who="staff"),
        total("rent_cents", kind="invoice", who="landlord"),
        total("card_fees_cents", kind="invoice", who="card fees"),
        total("interest_cents", kind="invoice", who="interest"),
        total("bank_billed_cents", kind="invoice", who="bank"),
        total("paid_cents_out", kind="payment"),
        total("loans_cents", kind="loan"),
        total("owner_cents", kind="owner"),
    )


def stock_worth(run: Run) -> pl.DataFrame:
    """One row per shop: what was really on the shelf at both ends, and what the end is worth."""
    catalog = _observed(run, "catalog")
    cost = catalog.group_by("store_id", "variant_id").agg(pl.col("cost_cents").first())
    balances = _hidden(run, "balances")
    last = balances.group_by("store_id").agg(pl.col("day").max().alias("last_day"))
    end = (
        balances.join(last, on="store_id")
        .filter(pl.col("day") == pl.col("last_day"))
        .select("store_id", "variant_id", "last_day", pl.col("physical_units").alias("units"))
    )
    opening = _hidden(run, "opening_balances").select(
        "store_id", "variant_id", pl.col("physical_units").alias("opening_units")
    )
    # How fast each variant was asked for as a first choice, met or not. The shop's own day would
    # be more exact than the UTC date, and over 91 days the few evening requests do not matter.
    asked = _hidden(run, "outcomes").select(
        "store_id", pl.col("first_choice").alias("variant_id"), pl.col("at").dt.date().alias("day")
    )
    first_day = balances.group_by("store_id").agg(pl.col("day").min().alias("first_day"))
    asked = asked.join(last, on="store_id").join(first_day, on="store_id")
    lately = pl.col("day") > pl.col("last_day") - timedelta(days=LOOKS_BACK_DAYS)
    weeks_run = ((pl.col("last_day") - pl.col("first_day")).dt.total_days() + 1) / 7
    pace = asked.group_by("store_id", "variant_id").agg(
        (lately.sum() / (LOOKS_BACK_DAYS / 7)).alias("lately_a_week"),
        (pl.len() / weeks_run.first()).alias("run_a_week"),
    )
    rows = (
        end.join(cost, on=["store_id", "variant_id"], how="left")
        .join(pace, on=["store_id", "variant_id"], how="left")
        .join(_shops(run).select("store_id", "salvage_pct"), on="store_id", how="left")
        .with_columns(
            pl.max_horizontal(
                pl.col("lately_a_week").fill_null(0.0), pl.col("run_a_week").fill_null(0.0)
            ).alias("a_week")
        )
    )
    at_cost = pl.col("units") * pl.col("cost_cents")
    salvage = pl.col("salvage_pct") / 100

    def sells(weeks: int) -> pl.Expr:
        return pl.min_horizontal(pl.col("units"), pl.col("a_week") * weeks)

    def fetches(weeks: int) -> pl.Expr:
        cents = sells(weeks) * pl.col("cost_cents")
        cents += (pl.col("units") - sells(weeks)) * pl.col("cost_cents") * salvage
        return cents.sum().round().cast(pl.Int64).alias(f"end_stock_{weeks}w_cents")

    beyond = (pl.col("units") - sells(HORIZONS_WEEKS[0])).sum().round().cast(pl.Int64)
    ends = rows.group_by("store_id").agg(
        pl.col("units").sum().alias("end_units"),
        at_cost.sum().alias("end_stock_cost_cents"),
        *(fetches(weeks) for weeks in HORIZONS_WEEKS),
        (at_cost * salvage).sum().round().cast(pl.Int64).alias("end_stock_sold_up_cents"),
        beyond.alias(f"end_units_beyond_{HORIZONS_WEEKS[0]}w"),
    )
    begins = (
        opening.join(cost, on=["store_id", "variant_id"], how="left")
        .group_by("store_id")
        .agg(
            pl.col("opening_units").sum(),
            (pl.col("opening_units") * pl.col("cost_cents"))
            .sum()
            .alias("opening_stock_cost_cents"),
        )
    )
    return ends.join(begins, on="store_id", how="left")


def scorecard(run: Run) -> pl.DataFrame:
    """One row per shop: its trading result with the end stock valued each way, and what is beside.

    Every sum is in the shop's own currency, in cents. Never add two currencies.
    """
    cash = _observed(run, "cash").sort("day")
    closings = _hidden(run, "closings", {"store_id": pl.Utf8, "day": pl.Date})
    table = (
        _shops(run)
        .join(money(run), on="store_id", how="left")
        .join(stock_worth(run), on="store_id", how="left")
        .join(
            cash.group_by("store_id").agg(
                pl.col("cash_cents").last().alias("cash_end_cents"),
                pl.col("cash_cents").min().alias("cash_least_cents"),
                # An evening with less than nothing in the bank. No shop here pays for that, so a
                # policy with many such evenings borrowed for nothing: read its result with that.
                (pl.col("cash_cents") < 0).sum().alias("days_below_zero"),
                pl.col("payable_cents").last().alias("payable_end_cents"),
            ),
            on="store_id",
            how="left",
        )
        .join(
            closings.group_by("store_id").agg(pl.col("day").first().alias("closed_day")),
            on="store_id",
            how="left",
        )
        .with_columns(pl.selectors.numeric().fill_null(0))
    )
    before_stock = (
        pl.col("sales_cents")
        - pl.col("refunds_cents")
        + pl.col("clearing_cents")
        - (pl.col("goods_billed_cents") - pl.col("credits_cents"))
        - pl.col("bills_cents")
        - pl.col("opening_stock_cost_cents")
    )

    def result(end_stock: str) -> pl.Expr:
        # A closed shop's stock goes to the bulk buyer, whichever way the result is read.
        worth = (
            pl.when(pl.col("closed_day").is_null())
            .then(pl.col(end_stock))
            .otherwise(pl.col("end_stock_sold_up_cents"))
        )
        return before_stock + worth

    return table.with_columns(
        result("end_stock_cost_cents").alias("result_at_cost_cents"),
        *(
            result(f"end_stock_{weeks}w_cents").alias(f"result_{weeks}w_cents")
            for weeks in HORIZONS_WEEKS
        ),
        result("end_stock_sold_up_cents").alias("result_sold_up_cents"),
        # What the bank account did, set beside what the books say went in and out of it.
        (
            pl.col("sales_cents")
            - pl.col("refunds_cents")
            + pl.col("clearing_cents")
            + pl.col("loans_cents")
            - pl.col("paid_cents_out")
            - pl.col("owner_cents")
        ).alias("cash_change_by_the_books_cents"),
    )


if __name__ == "__main__":
    import sys

    pl.Config.set_tbl_rows(100)
    pl.Config.set_tbl_cols(40)
    print(scorecard(Path(sys.argv[1])))
