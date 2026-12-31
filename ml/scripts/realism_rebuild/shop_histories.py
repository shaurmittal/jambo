"""Single histories out of one generated dataset, as markdown: what the aggregates are made of.

    uv run python scripts/realism_rebuild/shop_histories.py DATASET

DATASET is a folder with `observed/` and `hidden/` (as `base_sample.py` writes). Each history is
picked by a rule that is printed with it, so that none is picked by eye. The hidden tables are
read: this is a look at the world, and nothing here may reach a model.
"""

import sys
from datetime import date
from pathlib import Path

import polars as pl


def read(folder: Path, part: str, name: str) -> pl.DataFrame:
    return pl.read_parquet(folder / part / f"synthetic_{part}_{name}.parquet")


MONTH = pl.col("day").dt.strftime("%Y-%m").alias("m")  # a run of a year touches 13 months


def by_month(table: pl.DataFrame, value: pl.Expr, name: str = "n") -> dict[str, int]:
    if not table.height:
        return {}
    rows = table.with_columns(MONTH).group_by("m").agg(value.alias(name))
    return {m: int(v) for m, v in rows.iter_rows()}


def months(folder: Path) -> tuple[list[str], list[str]]:
    """The months of the run in order, and a heading for each."""
    keys = sorted(read(folder, "observed", "store_days").select(MONTH)["m"].unique())
    heads = [date(int(k[:4]), int(k[5:]), 1).strftime("%b") for k in keys]
    if len(keys) > 12:
        heads[12:] = [date(int(k[:4]), int(k[5:]), 1).strftime("%b %Y") for k in keys[12:]]
    return keys, heads


def one_size(folder: Path, variant: str) -> str:
    """Month by month: who asked for it, what they got, what was written, bought and left."""
    outcomes = read(folder, "hidden", "outcomes").with_columns(pl.col("at").dt.date().alias("day"))
    asked = outcomes.filter(pl.col("first_choice") == variant)
    got = asked.filter(pl.col("fulfilled_variant") == variant)
    other = asked.filter(
        pl.col("fulfilled_variant").is_not_null() & (pl.col("fulfilled_variant") != variant)
    )
    nothing = asked.filter(pl.col("fulfilled_variant").is_null())
    notes = read(folder, "observed", "request_notes").filter(pl.col("variant_id") == variant)
    sales = read(folder, "observed", "sales").filter(pl.col("variant_id") == variant)
    orders = read(folder, "observed", "purchase_orders").filter(pl.col("variant_id") == variant)
    receipts = read(folder, "observed", "receipts").filter(pl.col("variant_id") == variant)
    snaps = (
        read(folder, "observed", "snapshots").filter(pl.col("variant_id") == variant).sort("day")
    )
    prices = (
        read(folder, "observed", "price_changes").filter(pl.col("variant_id") == variant).sort("at")
    )
    count = pl.len()
    columns = {
        "Asked for it first": by_month(asked, count, "n"),
        "Got it": by_month(got, count, "n"),
        "Bought another shoe": by_month(other, count, "n"),
        "Left with nothing": by_month(nothing, count, "n"),
        "Written in the book": by_month(notes, count, "n"),
        "Sold (all buyers)": by_month(sales, pl.col("units").sum(), "n"),
        "Sold at a markdown": by_month(
            sales.filter(pl.col("discount_bps") > 0), pl.col("units").sum(), "n"
        ),
        "Ordered": by_month(orders, pl.col("units").sum(), "n"),
        "Received": by_month(receipts, pl.col("received_units").sum(), "n"),
    }
    columns["On the record, month's end"] = by_month(
        snaps, pl.col("recorded_units").sort_by("day").last()
    )
    there = read(folder, "hidden", "balances").filter(pl.col("variant_id") == variant).sort("day")
    columns["Really there, month's end"] = by_month(
        there, pl.col("physical_units").sort_by("day").last()
    )
    keys, heads = months(folder)
    out = ["| | " + " | ".join(heads) + " | All |", "| --- |" + " ---: |" * (len(keys) + 1)]
    for name, values in columns.items():
        total = "" if "month's end" in name else str(sum(values.values()))
        out.append(
            f"| {name} | " + " | ".join(str(values.get(m, "")) for m in keys) + f" | {total} |"
        )
    cuts = [
        f"{day:%b %-d}: {price / 100:.2f}" + (f", {bps // 100}% off" if bps else ", full price")
        for day, price, bps in prices.select("day", "price_cents", "discount_bps").iter_rows()
    ]
    out.append("")
    out.append(
        "Tag changes: "
        + ("; ".join(cuts[:12]) + (" …" if len(cuts) > 12 else "") if cuts else "none")
        + "."
    )
    lines = [
        f"{day:%b %-d}: {units} ordered, promised {promised:%b %-d}"
        for day, units, promised in orders.sort("day")
        .select("day", "units", "promised_day")
        .iter_rows()
    ]
    out.append(
        "Orders: "
        + ("; ".join(lines[:14]) + (" …" if len(lines) > 14 else "") if lines else "none")
        + "."
    )
    return "\n".join(out)


def most_missed_with_a_note(folder: Path) -> str:
    outcomes = read(folder, "hidden", "outcomes")
    missed = outcomes.filter(
        pl.col("fulfilled_variant").is_null()
        | (pl.col("fulfilled_variant") != pl.col("first_choice"))
    )
    noted = read(folder, "observed", "request_notes")["variant_id"].unique()
    rows = (
        missed.filter(pl.col("first_choice").is_in(noted.implode()))
        .group_by("first_choice")
        .len()
        .sort(["len", "first_choice"], descending=[True, False])
    )
    return rows["first_choice"][0]


def most_asked_never_sold(folder: Path) -> str:
    outcomes = read(folder, "hidden", "outcomes")
    sold = read(folder, "observed", "sales")["variant_id"].unique()
    rows = (
        outcomes.filter(~pl.col("first_choice").is_in(sold.implode()))
        .group_by("first_choice")
        .len()
        .sort(["len", "first_choice"], descending=[True, False])
    )
    return rows["first_choice"][0]


LASTING = (
    14  # days: a lower tag that stands longer is taken for a markdown, a shorter one for an offer
)


def most_reordered_while_cut(folder: Path) -> str:
    """Pairs ordered while the tag stood lowered for more than two weeks on end."""
    prices = read(folder, "observed", "price_changes").sort("variant_id", "at")
    cut = pl.col("discount_bps") > 0
    began = cut & ~cut.shift(1).over("variant_id").fill_null(False)
    prices = prices.with_columns(
        began.cum_sum().over("variant_id").alias("spell"),
        pl.col("day").shift(-1).over("variant_id").alias("until"),
    )
    spells = (
        prices.filter(cut)
        .group_by("variant_id", "spell")
        .agg(pl.col("day").min().alias("from"), pl.col("until").sort_by("day").last().alias("to"))
        .with_columns((pl.col("to") - pl.col("from")).dt.total_days().fill_null(999).alias("days"))
        .filter(pl.col("days") > LASTING)
    )
    orders = read(folder, "observed", "purchase_orders").select("variant_id", "day", "units")
    inside = orders.join(spells, on="variant_id").filter(
        (pl.col("day") >= pl.col("from"))
        & (pl.col("to").is_null() | (pl.col("day") < pl.col("to")))
    )
    rows = (
        inside.group_by("variant_id")
        .agg(pl.col("units").sum())
        .sort(["units", "variant_id"], descending=[True, False])
    )
    return rows["variant_id"][0]


def deepest_at_first_cut(folder: Path) -> str:
    prices = read(folder, "observed", "price_changes").filter(pl.col("discount_bps") > 0).sort("at")
    first = prices.group_by("variant_id").agg(pl.col("day").first())
    snaps = read(folder, "observed", "snapshots").select("variant_id", "day", "recorded_units")
    rows = first.join(snaps, on=["variant_id", "day"]).sort(
        ["recorded_units", "variant_id"], descending=[True, False]
    )
    return rows["variant_id"][0]


def shop_by_month(folder: Path, store: str) -> str:
    cash = read(folder, "observed", "cash").filter(pl.col("store_id") == store).sort("day")
    sales = read(folder, "observed", "sales").filter(pl.col("store_id") == store)
    orders = read(folder, "observed", "purchase_orders").filter(pl.col("store_id") == store)
    outcomes = (
        read(folder, "hidden", "outcomes")
        .filter(pl.col("store_id") == store)
        .with_columns(pl.col("at").dt.date().alias("day"))
    )
    missed = outcomes.filter(
        pl.col("fulfilled_variant").is_null()
        | (pl.col("fulfilled_variant") != pl.col("first_choice"))
    )
    ends = (
        cash.with_columns(MONTH)
        .group_by("m")
        .agg(
            pl.col("cash_cents").sort_by("day").last(),
            pl.col("payable_cents").sort_by("day").last(),
            pl.col("cash_cents").min().alias("least"),
        )
    )
    bank = {m: (c, p, low) for m, c, p, low in ends.iter_rows()}
    takings = by_month(sales, pl.col("paid_cents").sum(), "n")
    bought = by_month(orders, (pl.col("units") * pl.col("unit_cost_cents")).sum(), "n")
    asked, miss = by_month(outcomes, pl.len(), "n"), by_month(missed, pl.len(), "n")
    MONTHS, heads = months(folder)
    out = ["| | " + " | ".join(heads) + " |", "| --- |" + " ---: |" * len(MONTHS)]
    money = lambda cents: f"{cents / 100:,.0f}".replace("-", "\u2212")  # noqa: E731
    out.append("| Takings | " + " | ".join(money(takings.get(m, 0)) for m in MONTHS) + " |")
    out.append("| Ordered, at cost | " + " | ".join(money(bought.get(m, 0)) for m in MONTHS) + " |")
    out.append(
        "| In the bank, month's end | "
        + " | ".join(money(bank[m][0]) if m in bank else "" for m in MONTHS)
        + " |"
    )
    out.append(
        "| Lowest in the month | "
        + " | ".join(money(bank[m][2]) if m in bank else "" for m in MONTHS)
        + " |"
    )
    out.append(
        "| Owed to suppliers | "
        + " | ".join(money(bank[m][1]) if m in bank else "" for m in MONTHS)
        + " |"
    )
    out.append(
        "| First wishes missed, of 100 | "
        + " | ".join(
            f"{100 * miss.get(m, 0) / asked[m]:.0f}" if asked.get(m) else "" for m in MONTHS
        )
        + " |"
    )
    return "\n".join(out)


def main(folder: Path) -> None:
    picks = (
        (
            "The size most often missed, among those with a line in the request book",
            most_missed_with_a_note,
        ),
        ("The size most often asked for that never sold a pair", most_asked_never_sold),
        (
            "The size most bought again while its tag stood lowered for over two weeks",
            most_reordered_while_cut,
        ),
        (
            "The size with the most pairs on the record on the day of its first markdown",
            deepest_at_first_cut,
        ),
    )
    for title, pick in picks:
        variant = pick(folder)
        print(f"**{title}: `{variant}`**\n")
        print(one_size(folder, variant))
        print()
    stores = read(folder, "observed", "stores")
    takings = (
        read(folder, "observed", "sales")
        .group_by("store_id")
        .agg(pl.col("paid_cents").sum())
        .sort("paid_cents")
    )
    least = takings["store_id"][0]
    print(f"**The shop with the lowest takings of the {stores.height}: `{least}`**\n")
    print(shop_by_month(folder, least))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
