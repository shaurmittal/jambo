"""What will be wanted, and what to order (4.1's plain rule, 4.3, 4.6, 4.8 and 4.9)."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from math import ceil, floor

import polars as pl

from arithmetic.shop import Tables, days_on_sale, shoes, sizes


def usual_demand(known: Tables, evening: date, days: int) -> pl.DataFrame:
    """How many of each shoe will be wanted in the next days, by the rule that a model has to beat.

    Half the pace of the last 13 weeks, half what sold in the same days of last year. A shoe that
    was not there a year ago, or a shop without a year of sales, goes by the recent pace, and a
    shoe younger than 13 weeks by its own days on sale.
    """
    first = known["store_days"]["day"].min()
    a_year_ago = evening - timedelta(days=364)
    rows = shoes(known, evening, {"recent": (-91, 0), "last_year": (-364, -364 + days)})
    there = (pl.col("launch_day") <= a_year_ago) & pl.lit(first <= a_year_ago)
    recent = pl.col("recent") * days / days_on_sale(known, evening, 91)
    both = (recent + pl.col("last_year")) / 2
    return rows.with_columns(expected=pl.when(there).then(both).otherwise(recent))


def share_out(units: int, weights: Mapping[str, float]) -> dict[str, int]:
    """Whole pairs by weight. What rounding leaves goes to the largest remainders, in order."""
    total = sum(weights.values())
    if units < 0 or total <= 0 or min(weights.values()) < 0:
        raise ValueError("needs units of zero or more, and weights of which one is above zero")
    exact = {k: units * w / total for k, w in weights.items()}
    out = {k: floor(x) for k, x in exact.items()}
    rest = units - sum(out.values())
    for k in sorted(exact, key=lambda k: out[k] - exact[k])[:rest]:
        out[k] += 1
    return out


def size_shares(known: Tables, evening: date) -> pl.DataFrame:
    """Which part of the shop's own sales of a year each size had, within its kind of sizes.

    A size that was often sold out looks smaller than it is.
    """
    kind = pl.col("size").str.extract(r"^([a-z]+)", 1).fill_null("-")
    year = known["sales"].filter(pl.col("day") > evening - timedelta(days=364))
    rows = year.join(sizes(known).select("variant_id", "size"), on="variant_id")
    rows = rows.group_by(kind.alias("kind"), "size").agg(pl.col("units").sum())
    share = pl.col("units") / pl.col("units").sum().over("kind")
    return rows.with_columns(share=share).sort("kind", "size")


@dataclass(frozen=True)
class Reorder:
    units: int
    weeks: float | None  # how long the stock then lasts at this pace. None: nothing sells
    too_much: bool  # whole packs make it last longer than the owner wants to hold


def how_many(
    a_week: float,
    lead_days: float,
    weeks_to_cover: float,
    have: int,
    coming: int,
    pack: int = 1,
    most_weeks: float = 26,
) -> Reorder:
    """Pairs to order now, so that the stock lasts until the order comes and some weeks after.

    Where a brand sells whole packs only, the smallest one can be years of a slow size. Then the
    answer says so, and the owner decides whether to wait or to do without.
    """
    if min(a_week, lead_days, weeks_to_cover) < 0 or pack < 1:
        raise ValueError("needs no figure below zero, and a pack of one or more")
    short = a_week * (lead_days / 7 + weeks_to_cover) - max(have, 0) - coming
    units = pack * ceil(round(short / pack, 9)) if short > 0 else 0
    weeks = (max(have, 0) + coming + units) / a_week if a_week else None
    return Reorder(units, weeks, units > 0 and weeks is not None and weeks > most_weeks)


@dataclass(frozen=True)
class Line:
    name: str
    units: int  # what we want to order
    have: int  # on record and on the way
    a_week: float
    cost_cents: int
    pack: int = 1


def fill_up(
    lines: Sequence[Line], minimum_cents: int, most_weeks: float
) -> tuple[Line, ...] | None:
    """The order with enough on it for the brand's minimum, or None when it is better to wait.

    Packs go one by one to the size that would run out first. None gets over `most_weeks` of stock.
    """
    order = list(lines)
    while sum(x.units * x.cost_cents for x in order) < minimum_cents:
        room = [
            (((x.have + x.units) / x.a_week), i)
            for i, x in enumerate(order)
            if x.a_week > 0 and (x.have + x.units + x.pack) / x.a_week <= most_weeks
        ]
        if not room:
            return None
        _, i = min(room)
        order[i] = replace(order[i], units=order[i].units + order[i].pack)
    return tuple(order)


def closeout(
    expected: float, have: int, coming: int, on_offer: int, usual_cents: int, offer_cents: int
) -> tuple[int, int]:
    """Pairs of a cheap offer that would be needed anyway, and the cents that they save.

    `expected` is what will be wanted of that size in the time one is ready to hold it. A pair
    beyond that is no saving, however cheap.
    """
    if offer_cents >= usual_cents:
        return 0, 0
    need = max(0, floor(expected) - max(have, 0) - coming)
    take = min(need, on_offer)
    return take, take * (usual_cents - offer_cents)
