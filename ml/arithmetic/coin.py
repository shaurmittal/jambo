"""What a first markdown does, read from runs with markdown_coin on (3.8).

    PYTHONPATH=src python -m arithmetic.coin RUN [RUN ...]

Shoes are compared by what the coin said, inside their own shop, over the 13 weeks after it. Beside
it stands what a shop would work out without the coin: the same shoes before and after their cut.
Nothing is fitted.
"""

import sys
from collections.abc import Sequence
from pathlib import Path
from random import Random
from statistics import median

import polars as pl

from arithmetic.check import ROOT
from arithmetic.shop import SHOE, Tables, load

TABLES = ("store_days", "catalog", "sales", "snapshots")
DAYS = 91
LEAST = 8  # shoes on each side, or the shop's own ratio says nothing


def coins_of(shop: Tables, coins: pl.DataFrame) -> pl.DataFrame:
    """Each coin with the pairs on record that evening, and what sold in 13 weeks before and after.

    Coins that had less than 13 weeks to run are left out, whatever they said.
    """
    last = shop["store_days"]["day"].max()
    rows = coins.select(*SHOE, "cut", "markdown_bps", tossed="day")
    rows = rows.filter(pl.col("tossed") + pl.duration(days=DAYS) <= last)
    shoe = shop["catalog"].select("variant_id", *SHOE).unique()
    there = shop["snapshots"].join(shoe, on="variant_id").rename({"day": "tossed"})
    there = there.group_by(*SHOE, "tossed").agg(
        stock=pl.col("recorded_units").clip(lower_bound=0).sum()
    )
    sold = shop["sales"].join(shoe, on="variant_id").join(rows.select(*SHOE, "tossed"), on=SHOE)
    after = (pl.col("day") - pl.col("tossed")).dt.total_days()
    sold = sold.group_by(SHOE).agg(
        after=pl.col("units").filter(after.is_between(1, DAYS)).sum(),
        before=pl.col("units").filter(after.is_between(1 - DAYS, 0)).sum(),
    )
    rows = rows.join(there, on=[*SHOE, "tossed"], how="left").join(sold, on=SHOE, how="left")
    return rows.with_columns(pl.col("stock", "after", "before").fill_null(0)).filter(
        pl.col("stock") > 0
    )


def times(rows: pl.DataFrame) -> tuple[float, float] | None:
    """How many times as much a cut shoe sells, for a pair in stock: by the coin, and by eye."""
    cut, kept = rows.filter("cut"), rows.filter(~pl.col("cut"))
    a, b, was = cut["after"].sum(), kept["after"].sum(), cut["before"].sum()
    if not (cut.height and kept.height and b and was):
        return None
    return a / cut["stock"].sum() / (b / kept["stock"].sum()), a / was


def likely(parts: Sequence[pl.DataFrame], draws: int = 1000) -> tuple[float, float]:
    """Where the coin's answer for all shops together lands in 90 of 100 draws of shops."""
    dice = Random(1)
    got = [times(pl.concat(dice.choices(parts, k=len(parts)))) for _ in range(draws)]
    got = sorted(x[0] for x in got if x is not None)
    return got[int(0.05 * len(got))], got[int(0.95 * len(got)) - 1]


def main(names: Sequence[str]) -> None:
    parts = []
    for name in names:
        file = Path(ROOT / name / "hidden/synthetic_hidden_markdown_coins.parquet")
        if not file.exists():
            raise ValueError(f"{name} was made without markdown_coin")
        coins = pl.read_parquet(file)
        for (store,), mine in coins.group_by("store_id", maintain_order=True):
            parts.append(coins_of(load(ROOT / name, store, TABLES), mine))
    rows = pl.concat(parts)
    print(f"{len(parts)} shops, {rows.height} shoes")
    for name, part in (("cut", rows.filter("cut")), ("kept", rows.filter(~pl.col("cut")))):
        share = [100 * part[k].sum() / part["stock"].sum() for k in ("before", "after")]
        print(
            f"{name}: {part.height} shoes, of 100 pairs {share[0]:.0f} before, {share[1]:.0f} after"
        )
    by_coin, by_eye = times(rows)
    low, high = likely(parts)
    print(f"All shops: {by_coin:.2f} times as much ({low:.2f} to {high:.2f}). By eye {by_eye:.2f}")
    enough = [p for p in parts if min(p["cut"].sum(), (~p["cut"]).sum()) >= LEAST]
    got = [t for p in enough if (t := times(p)) is not None]
    if got:
        coin, eye = (median(t[i] for t in got) for i in (0, 1))
        print(f"Middle of {len(got)} shops with enough shoes: {coin:.2f}. By eye {eye:.2f}")


if __name__ == "__main__":
    main(sys.argv[1:])
