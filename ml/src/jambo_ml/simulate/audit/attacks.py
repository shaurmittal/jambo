"""Side doors that can be tried without fitting anything: numbers, times, books and words.

Each function is one attack. It gets an Export, and where a guess has to be marked right or
wrong also the Truth. The guess is always finished before the truth is looked at.
"""

from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from typing import Final

import polars as pl
import pyarrow.parquet as pq

from jambo_ml.simulate.audit.tables import (
    VARIANT,
    Export,
    Result,
    Truth,
    compared,
    count_result,
)
from jambo_ml.simulate.export import EXPORTED_WITH_ROWS
from jambo_ml.simulate.weekly import observed_table

# Rows about the store itself. They are numbered apart from its other records.
_OWN_NUMBERS: Final = ("stores", "store_days")
# The catalog and the opening stock are one list written to two tables, under one number.
_SHARED_NUMBERS: Final = ("catalog", "opening_stock")
# Words that only the hidden layer uses. "request" and "visit" name a shopper.
_HIDDEN_WORDS: Final = (
    "visit",
    "request",
    "recount",
    "theft",
    "damage",
    "unworn",
    "connection down",
    "written on paper",
    "campaign",
    "seed",
    "synthetic",
)


def _all_numbers(export: Export) -> pl.DataFrame:
    """Every row number in the store's records, with the moment its row could first be seen."""
    columns = ["store_id", "sequence", "event_id", "available_at"]
    return pl.concat(
        export.table(name).select(columns)
        for name in export.expected()
        if name not in _OWN_NUMBERS and name != _SHARED_NUMBERS[1]
    ).sort("store_id", "sequence")


def skipped_numbers(export: Export) -> Result:
    """Does a missing, repeated or early row number show that something hidden happened?

    It covers every possible moment at once. If a row could be seen later than a row with a
    higher number, then in between the store's numbers have a hole.
    """
    rows = _all_numbers(export).with_columns(
        place=pl.int_range(1, pl.len() + 1).over("store_id"),
        latest=pl.col("available_at").cum_max().over("store_id"),
    )
    holes = rows.filter(pl.col("sequence") != pl.col("place")).height
    early = rows.filter(pl.col("available_at") < pl.col("latest")).height
    names = rows.filter(
        pl.col("event_id") != pl.format("obs-{}", pl.col("sequence").cast(pl.String).str.zfill(6))
    ).height
    return count_result(
        "row numbers",
        "Does a gap in the row numbers count hidden events, at any moment?",
        holes + early + names,
        f"{rows.height:,} rows: {holes} out of step, {early} visible before a lower number, "
        f"{names} with an id that is not its number",
    )


def order_in_the_files(export: Export) -> Result:
    """Does the place of a row in its file say more than its number does?"""
    found = 0
    for name in export.expected():
        rows = export.table(name).select("store_id", "sequence")
        found += rows.filter(
            pl.col("sequence") <= pl.col("sequence").shift(1).over("store_id")
        ).height
    return count_result(
        "order of rows in a file", "Is any table in another order than its row numbers?", found
    )


def pointers_to_the_unseen(export: Export) -> Result:
    """Does any row name a sale or an order that the systems did not show yet?"""
    sales = export.table("sales").select("store_id", sale_id="event_id", shown="available_at")
    orders = export.table("purchase_orders").select("store_id", "order_id", shown="available_at")
    postings = export.table("postings").rename({"reference": "sale_id"})
    pointing = {
        "returns": export.table("returns").join(sales, on=["store_id", "sale_id"], how="left"),
        "postings of sales": postings.filter(pl.col("kind").is_in(["sale", "refund"])).join(
            sales, on=["store_id", "sale_id"], how="left"
        ),
        "receipts": export.table("receipts").join(orders, on=["store_id", "order_id"], how="left"),
    }
    late = {
        name: rows.filter(
            pl.col("shown").is_null() | (pl.col("shown") > pl.col("available_at"))
        ).height
        for name, rows in pointing.items()
    }
    early = sum(
        export.table(name).filter(pl.col("available_at") < pl.col("at")).height
        for name in export.expected()
    )
    return count_result(
        "rows that know too much",
        "Does a row name a sale or an order from later, or appear before it happened?",
        sum(late.values()) + early,
        ", ".join(f"{name} {n}" for name, n in late.items())
        + f", shown before it happened {early}",
    )


def the_record_explains_itself(export: Export) -> Result:
    """Does the stock record ever move without a visible reason?

    A change that no visible row explains would show a theft, a mistake or a lost shopper.
    """
    moves = pl.concat(
        [
            export.table("opening_stock").select(*VARIANT, "available_at", n="recorded_units"),
            export.table("receipts").select(*VARIANT, "available_at", n="received_units"),
            export.table("adjustments").select(*VARIANT, "available_at", n="delta_units"),
            export.table("sales").select(*VARIANT, "available_at", n=-pl.col("units")),
            export.table("returns")
            .filter("restocked")
            .select(*VARIANT, "available_at", n=pl.lit(1, pl.Int64)),
        ]
    ).sort("available_at")
    moves = moves.with_columns(expected=pl.col("n").cum_sum().over(VARIANT))
    counted = export.table("snapshots").sort("available_at")
    joined = counted.join_asof(
        moves.group_by([*VARIANT, "available_at"], maintain_order=True)
        .agg(pl.col("expected").last())
        .sort("available_at"),
        on="available_at",
        by=VARIANT,
        check_sortedness=False,  # sorted two lines up; polars cannot check it within groups
    )
    # A style that is listed during the run has no opening stock. Until its first box comes nothing
    # has moved, and the record has to say 0.
    wrong = joined.filter(pl.col("expected").fill_null(0) != pl.col("recorded_units")).height
    return count_result(
        "the stock record",
        "Does the closing record ever move for a reason that no visible row gives?",
        wrong,
        f"{counted.height:,} closing counts",
    )


def the_cash_explains_itself(export: Export) -> Result:
    """Do the bank balance and the unpaid bills follow from the postings, to the cent?"""
    sign = {"sale": 1, "refund": -1, "payment": -1, "clearing": 1, "loan": 1, "owner": -1}
    owed = {"invoice": 1, "credit": -1, "payment": -1}

    def signed(signs: dict[str, int]) -> pl.Expr:
        return pl.col("cents") * pl.col("kind").replace_strict(signs, default=0)

    daily = (
        export.table("postings")
        .group_by("store_id", "day")
        .agg(moved=signed(sign).sum(), billed=signed(owed).sum())
    )
    unknown = export.table("postings").filter(~pl.col("kind").is_in([*sign, *owed])).height
    evenings = (
        export.table("cash")
        .join(daily, on=["store_id", "day"], how="left")
        .with_columns(pl.col("moved", "billed").fill_null(0))
        .sort("store_id", "day")
        .with_columns(
            cash_off=pl.col("cash_cents").diff().over("store_id") - pl.col("moved"),
            owed_off=pl.col("payable_cents") - pl.col("billed").cum_sum().over("store_id"),
        )
    )
    wrong = evenings.filter((pl.col("cash_off") != 0) | (pl.col("owed_off") != 0)).height
    return count_result(
        "the bank balance",
        "Does money ever move for a reason that no visible row gives?",
        wrong + unknown,
        f"{evenings.height:,} evenings, {unknown} postings of an unknown kind",
    )


def words_from_the_hidden_layer(export: Export) -> Result:
    """Is there a table, a column, a note in a file or a text that should not be there?

    A table that is there only when it has a row must not be there empty: that would say that
    something will happen later.
    """
    expected = export.expected()
    found = [f"table {name}" for name in export.names() if name not in expected]
    for name, columns in expected.items():
        table = export.table(name)
        found += [f"{name}.{column}" for column in table.columns if column not in columns]
        if name in EXPORTED_WITH_ROWS and table.is_empty():
            found.append(f"empty table {name}")
        path = export.folder / "observed" / f"synthetic_observed_{name}.parquet"
        notes = pq.read_metadata(path).metadata or {}
        found += [f"note {key!r} in {name}" for key in notes if key != b"ARROW:schema"]
        for column, kind in table.schema.items():
            if kind != pl.String:
                continue
            texts = table[column].unique().drop_nulls().str.to_lowercase()
            for word in _HIDDEN_WORDS:
                if n := int(texts.str.contains(word, literal=True).sum()):
                    found.append(f"{word!r} in {n} texts of {name}.{column}")
    return count_result(
        "words and columns",
        "Is there a table, column, file note or text that only the simulator would know?",
        len(found),
        "; ".join(found[:5]),
    )


def cut_at_a_moment(
    export: Export, cut: Export, as_of: datetime, question: str = "Is a cut the past, whole?"
) -> Result:
    """Is an export of one moment exactly the rows the longer one shows from before it?"""
    whole, past = export.expected(), cut.expected()
    wrong = len(past.keys() - whole.keys())
    for name in whole:
        then = export.table(name).filter(pl.col("available_at") < as_of)
        # A table that had no row yet is not there at all.
        wrong += not (then.equals(cut.table(name)) if name in past else then.is_empty())
    return count_result(
        "a cut at an awkward moment",
        question,
        wrong,
        f"cut at {as_of:%Y-%m-%d %H:%M} UTC, the moment a late sale is keyed in; "
        "counts tables that differ",
    )


def awkward_moment(run_dir: Path) -> datetime:
    """The exact moment at which a late sale is keyed in, in the middle of the run.

    At that moment the sale itself must still be missing. Without late sales: a closing time.
    """
    sales = observed_table(run_dir, "sales").select("at", "available_at").collect()
    late = sales.filter(pl.col("available_at") > pl.col("at"))["available_at"].unique().sort()
    if not late.is_empty():
        return late[len(late) // 2]
    closes = observed_table(run_dir, "store_days").select("closes_at").collect()["closes_at"]
    return closes.unique().sort()[closes.n_unique() // 2]


# --- What really came in a box that was typed in wrong ---


def _delivery_references(export: Export) -> pl.DataFrame:
    """Match goods by the complete reference. Payroll and rent have no delivery."""
    orders = export.table("purchase_orders").select(
        "store_id", "order_id", "supplier_id", "unit_cost_cents", ordered="units"
    )
    return (
        export.table("receipts")
        .join(orders, on=["store_id", "order_id"])
        .with_columns(reference=pl.concat_str("supplier_id", "delivery_id", separator="/receipt/"))
    )


def true_units_from_the_books(export: Export) -> pl.DataFrame:
    """What really came, for each delivery that was paid: once from the payment, and once from
    the order: the units ordered, less what was cancelled and what the other boxes brought.
    """
    paid = (
        export.table("postings")
        .filter(pl.col("kind") == "payment")
        .group_by("store_id", "reference")
        .agg(paid=pl.col("cents").sum())
    )
    boxes = _delivery_references(export)
    whole = ["store_id", "order_id"]
    return (
        boxes.with_columns(
            others=pl.col("received_units").sum().over(whole) - pl.col("received_units"),
            lost=pl.col("cancelled_units").sum().over(whole),
        )
        .join(paid, on=["store_id", "reference"])
        .select(
            "store_id",
            observed_event_id="event_id",
            from_order=pl.col("ordered") - pl.col("lost") - pl.col("others"),
            from_payment=(pl.col("paid") / pl.col("unit_cost_cents")).round().cast(pl.Int64),
        )
    )


def units_with_the_bills(export: Export) -> pl.DataFrame:
    """The same guesses, and what a single bill says that was visible by the last payment.

    from_split_rule is the honest guess: the order for an order that came in one box, and the bill
    less the credits that were visible for one that came in several.
    """
    keys = ["store_id", "reference"]
    postings = export.table("postings")
    paid = (
        postings.filter(pl.col("kind") == "payment")
        .group_by(keys)
        .agg(paid_at=pl.col("available_at").max())
    )
    bills = (
        postings.filter(pl.col("kind") == "invoice")
        .join(paid, on=keys)
        .filter(pl.col("available_at") <= pl.col("paid_at"))
        .group_by(keys)
        .agg(count=pl.len(), billed=pl.col("cents").first())
        .filter(pl.col("count") == 1)
    )
    credits = (
        postings.filter(pl.col("kind") == "credit")
        .join(paid, on=keys)
        .filter(pl.col("available_at") <= pl.col("paid_at"))
        .group_by(keys)
        .agg(credited=pl.col("cents").sum())
    )
    units = (
        _delivery_references(export)
        # Count all receipts before limiting the comparison to paid, matched ones.
        .with_columns(split=pl.len().over("store_id", "order_id") > 1)
        .join(bills, on=keys)
        .join(credits, on=keys, how="left")
        .select(
            "store_id",
            "split",
            observed_event_id="event_id",
            from_net_invoice=(
                (pl.col("billed") - pl.col("credited").fill_null(0)) / pl.col("unit_cost_cents")
            )
            .round()
            .cast(pl.Int64),
            from_invoice=(pl.col("billed") / pl.col("unit_cost_cents")).round().cast(pl.Int64),
        )
    )
    joined = true_units_from_the_books(export).join(
        units, on=["store_id", "observed_event_id"], how="left", validate="1:1"
    )

    # Retrospective, like the order control. Never choose the rule from hidden errors.
    return joined.with_columns(
        from_split_rule=pl.when(pl.col("split"))
        .then(pl.col("from_net_invoice"))
        .otherwise(pl.col("from_order")),
        from_split_gross=pl.when(pl.col("split"))
        .then(pl.col("from_invoice"))
        .otherwise(pl.col("from_order")),
    )


def true_deliveries(export: Export, truth: Truth) -> Result:
    """Does what the owner pays give away a count that nobody wrote down?

    Honest: an owner who compares the box with the order, and reads the supplier's bill when the
    order came in several boxes. Shaurya decided on 28 Dec 2026 that reading the bill is honest,
    because a real store has it in hand. The payment is only a side door if it is right more often
    than that. How it does against the order alone is in the detail, and decides nothing.
    """
    guess = units_with_the_bills(export).with_columns(
        # Without a bill of its own, the order is all there is.
        honest=pl.coalesce("from_split_rule", "from_order")
    )
    wrong = guess.join(
        truth.table("receipt_errors").select("store_id", "observed_event_id", "true_units"),
        on=["store_id", "observed_event_id"],
    )

    def share(column: str) -> float | None:
        return (wrong[column] == wrong["true_units"]).mean() if wrong.height else None

    paid, order = share("from_payment"), share("from_order")
    detail = f"{wrong.height:,} deliveries typed in wrong and paid"
    if paid is not None and order is not None:
        detail += (
            f"; against the order alone: {order:.4f} honest, {100 * (paid - order):.2f} points "
            "ahead (until 28 Dec 2026 this decided, with the same margin of 1 point)"
        )
    return compared(
        "payments against orders and bills",
        "How many units really came, in a delivery that was typed in wrong?",
        "share exact",
        paid,
        share("honest"),
        0.01,
        detail,
    )


# --- When a late order will come ---


NEAR_DAYS: Final = 6  # two orders promised as many days apart or fewer are neighbours


def late_orders(
    export: Export, *, only_goods: bool = True, by_nearness: bool = False
) -> pl.DataFrame:
    """Orders not in by the promised day, with two guesses at how many days late they will be.

    honest: the lateness seen most often so far, over all other suppliers and fortnights.
    neighbours: the lateness that most late orders of the same supplier, promised in the same
    fourteen days, have shown so far, in any store. It is only given when none of that
    fortnight's orders came on time, because a supplier in trouble delivers nothing on time.
    An order comes on the first day it brings goods. With only_goods off, a row that only says that
    something was cancelled counts as its coming too.
    by_nearness: the neighbours are those promised at most NEAR_DAYS before or after, whatever the
    calendar says. With bad_spells a brand's trouble begins on any day.
    """
    receipts = export.table("receipts")
    if only_goods:
        receipts = receipts.filter(pl.col("received_units") > 0)
    firsts = receipts.group_by("store_id", "order_id").agg(
        came=pl.col("day").min(), units=pl.col("received_units").sum()
    )
    orders = (
        export.table("purchase_orders")
        .select("store_id", "order_id", "supplier_id", "promised_day")
        .join(firsts, on=["store_id", "order_id"], how="left")
        .with_columns(
            promised=pl.col("promised_day").dt.epoch("d") + 719163,
            late=(pl.col("came") - pl.col("promised_day")).dt.total_days(),
        )
    )
    seen = [
        (row["came"], row["supplier_id"], row["promised"], row["late"])
        for row in orders.filter(pl.col("late") >= 0, pl.col("units") > 0)
        .sort("came", "store_id", "order_id")
        .to_dicts()
    ]
    waiting = orders.filter(pl.col("late").is_null() | (pl.col("late") > 0)).sort(
        "promised_day", "store_id", "order_id"
    )
    everyone: Counter[int] = Counter()
    blocks: dict[tuple[str, int], Counter[int]] = {}
    answers, place = [], 0

    def neighbours(supplier: str, promised: int) -> Counter[int]:
        """What the neighbours of an order promised on that day have shown so far."""
        if by_nearness:
            days = range(promised - NEAR_DAYS, promised + NEAR_DAYS + 1)
        else:
            days = range(promised // 14 * 14, promised // 14 * 14 + 14)
        return sum((blocks.get((supplier, day), Counter()) for day in days), Counter())

    for row in waiting.to_dicts():
        while place < len(seen) and seen[place][0] <= row["promised_day"]:
            _, supplier, promised, days = seen[place]
            if days > 0:
                everyone[days] += 1
            blocks.setdefault((supplier, promised), Counter())[days] += 1
            place += 1
        near = neighbours(row["supplier_id"], row["promised"])
        # Only speak when at least three late neighbours, and half of all, agree on one number.
        if near and not near[0] and near.most_common(1)[0][1] >= max(3, near.total() / 2):
            answers.append(
                {
                    "store_id": row["store_id"],
                    "order_id": row["order_id"],
                    "promised_day": row["promised_day"],
                    "honest": next(iter((everyone - near).most_common(1)), (0, 0))[0],
                    "neighbours": near.most_common(1)[0][0],
                }
            )
    kinds = {
        "store_id": pl.String,
        "order_id": pl.String,
        "promised_day": pl.Date,
        "honest": pl.Int64,
        "neighbours": pl.Int64,
    }
    return pl.DataFrame(answers, schema=kinds)


def marked_late_orders(
    export: Export, truth: Truth, *, only_goods: bool = True, by_nearness: bool = False
) -> pl.DataFrame:
    """Both guesses of late_orders, with the days it was really late."""
    plans = truth.table("delivery_plans")
    if only_goods:
        plans = plans.filter(pl.col("units_to_receive") > 0)
    plans = plans.group_by("store_id", "order_id").agg(arrives=pl.col("arrives_day").min())
    guess = late_orders(export, only_goods=only_goods, by_nearness=by_nearness)
    return guess.join(plans, on=["store_id", "order_id"]).with_columns(
        days=(pl.col("arrives") - pl.col("promised_day")).dt.total_days()
    )


def when_an_order_in_trouble_comes(export: Export, truth: Truth) -> Result:
    """The same by the orders of the days around it, for trouble that keeps to no calendar."""
    marked = marked_late_orders(export, truth, by_nearness=True)

    def share(column: str) -> float | None:
        return float((marked[column] == marked["days"]).mean()) if marked.height else None

    return compared(
        "a supplier's bad spell",
        "On the promised day, will an order that is not in come as late as those promised near it?",
        "share exact",
        share("neighbours"),
        share("honest"),
        0.05,
        f"{marked.height:,} late orders whose late neighbours agree, promised within "
        f"{NEAR_DAYS} days of them",
    )


def when_a_late_order_comes(export: Export, truth: Truth) -> Result:
    """Do the neighbours of a late order give away the exact day it will come?

    Only goods that came count, for the neighbours and for the answer. An owner may cancel every
    order after a fixed number of days, and knows that rule. The older count, in which cancelling
    was coming too, decided until 28 Dec 2026 and is still in the detail.
    """

    marked, older = (
        marked_late_orders(export, truth),
        marked_late_orders(export, truth, only_goods=False),
    )

    def right(rows: pl.DataFrame, column: str) -> int:
        return int((rows[column] == rows["days"]).sum())

    def share(column: str) -> float | None:
        return right(marked, column) / marked.height if marked.height else None

    return compared(
        "a supplier's bad fortnight",
        "On the promised day, on which exact day will an order that is not in come?",
        "share exact",
        share("neighbours"),
        share("honest"),
        0.05,
        f"{marked.height:,} late orders whose late neighbours agree, of "
        f"{export.table('purchase_orders').height:,} orders: {right(marked, 'neighbours')} right "
        f"and {right(marked, 'honest')} honest. With cancelling counted as coming: "
        f"{right(older, 'neighbours')} and {right(older, 'honest')} of {older.height:,}",
    )


# --- Finding the seed, and a second run of it ---


def small_seed(export: Export, tries: int = 100_000) -> Result:
    """Is the run's seed among the first numbers somebody would try?

    One product is enough to throw out nearly every wrong seed. What is left is compared with
    the whole opening range of that store. A style that came later is drawn in another way. Every
    seed is tried in every way a store can draw: as all stores do, with catalog habits, and with
    many suppliers too.
    """
    from random import Random

    from jambo_ml.simulate.world.catalog_habits import USUAL, CatalogHabits, catalog_habits

    catalog = export.table("catalog").join(
        export.table("opening_stock").select("store_id", "variant_id"),
        on=["store_id", "variant_id"],
        how="semi",
    )
    store_id = catalog.filter(pl.col("style_id") == "style-0")["store_id"].min()
    styles = (
        catalog.filter(pl.col("store_id") == store_id)
        .select("style_id", "supplier_id", "cost_cents")
        .unique()
        .sort(pl.col("style_id") != "style-0", "style_id")
        .rows()
    )

    def fits(seed: int, habits: CatalogHabits) -> bool:
        for style, supplier, cost in styles:
            key = f"catalog-v1/{seed}/{store_id}/{style.removeprefix('style-')}"
            rng = Random(key)
            usual = f"supplier-{rng.randrange(4)}"
            if habits.cost(rng.randint(500, 12000)) != cost:
                return False
            if habits.supplier(key, usual) != supplier:
                return False
        return True

    found = [
        seed
        for seed in range(tries)
        if fits(seed, USUAL)
        or any(
            fits(seed, catalog_habits(seed, store_id, many_suppliers=many))
            for many in (False, True)
        )
    ]
    return count_result(
        "trying seeds",
        f"Is the seed one of the numbers below {tries:,}?",
        len(found),
        "expected for a development seed; a test seed must hold",
    )


def lost_shoppers_from_a_twin(export: Export, truth: Truth, twin: Export) -> Result:
    """Do two runs of one seed name each other's lost shoppers?

    A sale in the twin at a moment when this store sold nothing at all is a shopper who was in
    this store too and left with nothing. Honest: no single run can name one, so 0.
    """
    here = export.table("sales").select("store_id", "at")
    named = (
        twin.table("sales").select("store_id", "at").join(here, on=["store_id", "at"], how="anti")
    )
    outcomes = truth.table("outcomes")
    lost = outcomes.filter(pl.col("fulfilled_variant").is_null()).select("store_id", "at")
    right = named.join(lost, on=["store_id", "at"], how="semi").height
    share = right / lost.height if lost.height else None
    correct = right / named.height if named.height else 0.0
    return compared(
        "two runs of one seed",
        "Which shoppers left with nothing, given another run of the same seed?",
        "share named",
        share,
        0.0 if lost.height else None,
        0.0,
        f"{named.height:,} named, {correct:.1%} of them right",
    )


def orders_in_cartons(export: Export) -> pl.DataFrame:
    """Orders whose bill falls due in another time than the 30 days of every other order.

    This is no leak. It finds carton orders, which the data card says no table marks.
    """
    bills = export.table("postings").filter(pl.col("kind") == "invoice")
    odd = bills.filter((pl.col("due_day") - pl.col("day")) != timedelta(days=30)).select(
        "store_id", "reference"
    )
    receipts = _delivery_references(export).join(odd, on=["store_id", "reference"], how="semi")
    return receipts.select("store_id", "order_id").unique().sort("store_id", "order_id")
