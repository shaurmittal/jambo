"""The answer tables: what was really so, for the five questions that are ready (1.1, 3.2, 3.4, 4.1
and 4.5). They read the hidden layer. Only scoring may use them, and no column here is an input.
"""

from datetime import date, timedelta
from pathlib import Path

import polars as pl

from arithmetic.shop import SHOE, Tables, between, load
from jambo_ml.simulate.truth import first_wishes, local_day


def wishes(run: Path, store_id: str, catalog: pl.DataFrame) -> pl.DataFrame:
    """Everybody's first wish, met or not, on the shop's own day."""
    rows = first_wishes(run).with_columns(day=local_day(run))
    rows = rows.filter(pl.col("store_id") == store_id)
    rows = rows.select("day", variant_id="first_choice").collect()
    return rows.join(catalog.select("variant_id", *SHOE).unique(), on="variant_id")


def wanted(asked: pl.DataFrame, evening: date, first: int, last: int) -> pl.DataFrame:
    """4.1: wishes for each shoe in a window after the evening. A shoe without one is not in it."""
    return between(asked, evening, first, last).group_by(SHOE).agg(wanted=pl.len())


def left_over(stock: pl.DataFrame, asked: pl.DataFrame, evening: date) -> pl.DataFrame:
    """3.2 and 3.4: of the pairs in stock, how many nobody asks for in 26 weeks."""
    rows = stock.select(*SHOE, "stock").join(
        wanted(asked, evening, 0, 182), on=SHOE, how="left", maintain_order="left"
    )
    rows = rows.with_columns(wanted=pl.col("wanted").fill_null(0).cast(pl.Int64))
    return rows.with_columns(
        left=(pl.col("stock") - pl.col("wanted")).clip(lower_bound=0),
        wakes=pl.col("wanted") >= pl.col("stock") / 2,
    )


def after_two_weeks(asked: pl.DataFrame, launch: date) -> pl.DataFrame:
    """4.5: wishes for a shoe in weeks 3 to 13 on sale."""
    return wanted(asked, launch - timedelta(days=1), 14, 91)


def wrong_records(run: Path, store_id: str, shop: Tables, evening: date) -> pl.DataFrame:
    """1.1: units on record less units in the building, boxes that stand in the back with them."""
    truth = load(run, store_id, ("balances",), "hidden")["balances"]
    truth = truth.filter(pl.col("day") == evening).select("variant_id", "physical_units")
    rows = shop["snapshots"].filter(pl.col("day") == evening)
    rows = rows.select("variant_id", "recorded_units").join(truth, on="variant_id")
    back = unpacked(run, store_id, evening)
    rows = rows.join(back, on="variant_id", how="left").with_columns(pl.col("back").fill_null(0))
    return rows.with_columns(
        gap=pl.col("recorded_units") - pl.col("physical_units") - pl.col("back")
    )


def unpacked(run: Path, store_id: str, evening: date) -> pl.DataFrame:
    """Pairs that are booked in and stand in the back. They are in the building, so no mistake."""
    hidden = load(run, store_id, ("waiting_boxes",), "hidden")
    if "waiting_boxes" not in hidden:
        return pl.DataFrame(schema={"variant_id": pl.String, "back": pl.Int64})
    came, shelf = pl.col("at").dt.date(), pl.col("on_shelf_at").dt.date()
    rows = hidden["waiting_boxes"].filter("booked_at_the_door", came <= evening, shelf > evening)
    return rows.group_by("variant_id").agg(back=pl.col("units").sum().cast(pl.Int64))


def why_missing(run: Path, store_id: str, shop: Tables) -> pl.DataFrame:
    """2.4: who ended each order line that did not come in full, as the simulator knows it."""
    off = load(run, store_id, ("owner_cancellations",), "hidden")
    off = off["owner_cancellations"]["delivery_id"].to_list() if off else []
    no = shop["supplier_answers"]["order_id"].to_list() if "supplier_answers" in shop else []
    rows = shop["receipts"].filter(pl.col("cancelled_units") > 0)
    why = (
        pl.when(pl.col("delivery_id").is_in(off))
        .then(pl.lit("called off"))
        .when(pl.col("order_id").is_in(no))
        .then(pl.lit("refused"))
        .otherwise(pl.lit("short"))
    )
    return rows.select("delivery_id", why=why)


def why_late(run: Path, store_id: str, shop: Tables, ahead: int | None = None) -> pl.DataFrame:
    """5.5: every goods bill that was paid late or never, and what stood in the way on its day.

    `no money`: the bank held less than the bill once the evening's other bills were paid.
    `no time`: the money was there, and the owner did not get to all bills that evening.
    `kept back`: the money was there, and with what usually comes in it would have been missing for
    the rent and the wages of the next days, or for the brand the shop buys most from. The owner
    looks `ahead` that many days, and None is an owner who pays the pile as it lies.
    `other`: none of them. Mostly a bill that the shop disputes, or one that may wait by agreement.
    """
    lines = shop["postings"]
    goods = pl.col("reference").str.contains("/receipt/", literal=True)
    paid = lines.filter(pl.col("kind") == "payment").group_by("reference")
    every = lines.filter(pl.col("kind") == "invoice").select("reference", "cents", "due_day")
    bills = every.filter(goods)
    bills = bills.join(paid.agg(paid=pl.col("day").min()), on="reference", how="left")
    last = shop["cash"]["day"].max()
    over = (pl.col("paid").fill_null(last) - pl.col("due_day")).dt.total_days()
    bills = bills.with_columns(days_late=over).filter(pl.col("days_late") > 0)
    evenings = load(run, store_id, ("owner_evenings",), "hidden")
    left = pl.DataFrame(schema={"due_day": pl.Date, "bills_left": pl.Int64})
    if "owner_evenings" in evenings:
        left = evenings["owner_evenings"].select("bills_left", due_day="day")
    bank = shop["cash"].select("cash_cents", due_day="day")
    bills = bills.join(bank, on="due_day").join(left, on="due_day", how="left")
    free = _to_spare(lines, every, goods, bills["due_day"].unique().to_list(), ahead)
    bills = bills.join(free, on="due_day", how="left")
    spare = pl.col("cash_cents") + pl.col("spare").fill_null(0)
    why = (
        pl.when(pl.col("cash_cents") < pl.col("cents"))
        .then(pl.lit("no money"))
        .when(pl.col("bills_left").fill_null(0) > 0)
        .then(pl.lit("no time"))
        .when(spare < pl.col("cents"))
        .then(pl.lit("kept back"))
        .otherwise(pl.lit("other"))
    )
    return bills.with_columns(why=why).drop("spare")


def _to_spare(
    lines: pl.DataFrame, every: pl.DataFrame, goods: pl.Expr, days: list[date], ahead: int | None
) -> pl.DataFrame:
    """What the next days leave of tonight's money on their worst day: 0, or so many cents less."""
    empty = pl.DataFrame(schema={"due_day": pl.Date, "spare": pl.Float64})
    if ahead is None or not days:
        return empty
    brand = pl.col("reference").str.split("/receipt/").list.first()
    bought = every.filter(goods).group_by(brand.alias("brand")).agg(pl.col("cents").sum())
    main = bought.sort("cents", "brand", descending=[True, False])["brand"].head(1).to_list()
    first = every.filter(~goods | brand.is_in(main))
    due = dict(first.group_by("due_day").agg(pl.col("cents").sum()).iter_rows())
    sold = lines.filter(pl.col("kind") == "sale").group_by("day").agg(pl.col("cents").sum())
    sold = dict(sold.iter_rows())
    rows = []
    for day in days:
        a_day = sum(sold.get(day - timedelta(n), 0) for n in range(28)) / 28
        gone, worst = 0.0, 0.0
        for n in range(1, ahead + 1):
            gone += due.get(day + timedelta(n), 0)
            worst = min(worst, n * a_day - gone)
        rows.append((day, worst))
    return pl.DataFrame(rows, schema=empty.schema, orient="row")


def why_left(stock: pl.DataFrame, asked: pl.DataFrame, evening: date) -> pl.DataFrame:
    """3.5: for shoes of which over half is left after 26 weeks, what the wishes say went wrong.

    It reads what people asked for and not why they stopped: `faded` can be age, a new version or
    a price. It needs a year of wishes before the evening, and a shoe that was there by then.

    `never wanted`: under two wishes in its best half-year of the last two.
    `faded`: under half of what the same 26 weeks of last year had.
    `season over`: as last year, and under half of the 26 weeks before. It comes back.
    `too many`: wanted as before. There are simply more pairs than that.
    `too few to say`: it fell or it did not, and luck alone could have done either.
    """
    rows = left_over(stock, asked, evening).filter(~pl.col("wakes"))
    for name, first, last in (("before", -182, 0), ("then", -364, -182)):
        was = wanted(asked, evening, first, last).rename({"wanted": name})
        rows = rows.join(was, on=SHOE, how="left", maintain_order="left")
    rows = rows.with_columns(pl.col("before", "then").fill_null(0).cast(pl.Int64))
    return rows.with_columns(why=reason("wanted"))


ENOUGH = 10  # wishes in 26 weeks, before which nobody can say that a shoe is as wanted as ever


def reason(ahead: str) -> pl.Expr:
    """Why, from the wishes of a year ago (`then`), of the last 26 weeks and of the next 26.

    A slow shoe has so few wishes that half of last year is soon reached by luck. So a fall counts
    only when it is more than twice what luck does to two such counts.
    """
    x, best = pl.col(ahead), pl.max_horizontal("before", "then")

    def fell(was: str) -> pl.Expr:
        luck = (pl.col(was) + x).sqrt()
        return (x < pl.col(was) / 2) & (pl.col(was) - x > 2 * luck)

    return (
        pl.when(best < 2)
        .then(pl.lit("never wanted"))
        .when(fell("then"))
        .then(pl.lit("faded"))
        .when(fell("before"))
        .then(pl.lit("season over"))
        .when(best >= ENOUGH, x >= best / 2)
        .then(pl.lit("too many"))
        .otherwise(pl.lit("too few to say"))
    )
