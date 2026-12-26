"""What is in a run: how big it is, how often nothing sells, how often the shelf is empty.

We look at these numbers before making more data. A simulator can run without an error and
still make stores that sell nothing, or never run out, and a model trained on those would
learn the wrong things. The numbers describe the simulator only. They say nothing about real
stores.

There are always two sets of numbers, kept apart:

- observed: what the store's own records show. A real store could work these out too.
- hidden: what really happened. Only the simulator knows.

One store is read at a time, so memory depends on the largest store and not on how many
there are.
"""

import json
from collections import Counter
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import mean, median
from typing import Final

import polars as pl

from jambo_ml.simulate.storage.parquet import read_manifest
from jambo_ml.simulate.truth import hidden_table
from jambo_ml.simulate.weekly import observed_table, weekly_sales_table


@dataclass(frozen=True)
class Stockouts:
    """How often, and for how long, a variant had no units left at closing time.

    A variant-day is one variant on one day it was on offer. A stockout is a row of empty days
    without a gap. One that was already going when the run began, or was still going when it
    ended, is cut short here, so the real lengths are longer than these.
    """

    variant_days: int
    empty_variant_days: int
    empty_share: float | None
    stockouts: int
    median_days: float | None
    mean_days: float | None
    longest_days: int | None
    still_empty_at_the_end: int


@dataclass(frozen=True)
class SizeShare:
    """How much of a store's sales one size makes up."""

    size_index: int  # the size's place in the size run, smallest first
    size: str
    units: int
    share: float | None


@dataclass(frozen=True)
class ObservedMeasures:
    """What the store's own records show."""

    variants_listed: int  # in the catalog, with launches that are still to come
    variants_on_offer: int  # launched before the run ended
    units_sold: int
    paid_cents: dict[str, int]  # per currency, because dollars of two countries do not add up
    variant_days: int
    variant_days_without_a_sale: int
    zero_sales_day_share: float | None
    style_color_weeks: int
    style_color_weeks_without_a_sale: int
    zero_sales_week_share: float | None
    stockouts: Stockouts
    # Both are left empty for a whole run: the smallest size of a clothing store and of a shoe
    # store have nothing in common, so adding them up would mean nothing.
    best_size_share: float | None
    sizes: tuple[SizeShare, ...]


@dataclass(frozen=True)
class HiddenMeasures:
    """What really happened. Only the simulator knows."""

    visits: int | None  # None when the run did not count them
    requests: int
    substitutions: int
    walk_aways: int
    unmet_first_choices: int
    conversion: float | None
    substitution_rate: float | None
    walk_away_rate: float | None
    unmet_first_choice_share: float | None
    stockouts: Stockouts


@dataclass(frozen=True)
class StoreMeasures:
    store_id: str
    days: int
    observed: ObservedMeasures
    hidden: HiddenMeasures


@dataclass(frozen=True)
class Variation:
    """How far apart the stores are on one number. A store that has no such number is left out."""

    measure: str
    stores: int  # how many stores have the number
    smallest: float | None
    median: float | None
    largest: float | None


@dataclass(frozen=True)
class RunMeasures:
    run_id: str
    stores: int
    days: int  # per store
    observed: ObservedMeasures
    hidden: HiddenMeasures
    observed_variation: tuple[Variation, ...]
    hidden_variation: tuple[Variation, ...]
    by_store: tuple[StoreMeasures, ...]

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2)

    def to_markdown(self) -> str:
        """A short report, with one sentence on what each number means."""
        return _markdown(self)


# The numbers that are compared between stores. Money is not one of them: currencies differ.
_OBSERVED_COMPARED: Final = (
    "variants_on_offer",
    "units_sold",
    "zero_sales_day_share",
    "zero_sales_week_share",
    "best_size_share",
    "stockouts.empty_share",
    "stockouts.median_days",
)
_HIDDEN_COMPARED: Final = (
    "visits",
    "requests",
    "conversion",
    "substitution_rate",
    "walk_away_rate",
    "unmet_first_choice_share",
    "stockouts.empty_share",
    "stockouts.median_days",
)


def measure_run(run_dir: Path) -> RunMeasures:
    """Measure a saved run, store by store and as a whole."""
    manifest = read_manifest(run_dir)
    settings = manifest["scenario"]["stores"]
    weeks = weekly_sales_table(run_dir).with_columns(
        store_id=pl.col("series_id").str.split("|").list.first()
    )
    parts = [_count_store(run_dir, store["store_id"], weeks) for store in settings]
    by_store = tuple(
        StoreMeasures(
            store_id=store["store_id"],
            days=store["days"],
            observed=_observed_measures([part], part.sizes),
            hidden=_hidden_measures([part]),
        )
        for store, part in zip(settings, parts, strict=True)
    )
    return RunMeasures(
        run_id=manifest["run_id"],
        stores=len(by_store),
        days=max((store.days for store in by_store), default=0),
        observed=_observed_measures(parts, ()),
        hidden=_hidden_measures(parts),
        observed_variation=_variation([s.observed for s in by_store], _OBSERVED_COMPARED),
        hidden_variation=_variation([s.hidden for s in by_store], _HIDDEN_COMPARED),
        by_store=by_store,
    )


# --- Counting one store ---


@dataclass(frozen=True)
class _Shelf:
    """The closing units of one store, from the record or from the truth."""

    variant_days: int
    stockout_days: tuple[int, ...]  # the length of each stockout
    still_empty: int


@dataclass(frozen=True)
class _StoreCounts:
    """Plain counts, which can be added up over stores. Shares are only worked out at the end."""

    counts: Counter[str]
    paid_cents: Counter[str]
    recorded: _Shelf
    physical: _Shelf
    sizes: tuple[SizeShare, ...]


def _count_store(run_dir: Path, store_id: str, weeks: pl.DataFrame) -> _StoreCounts:
    def observed(table: str, *columns: str) -> pl.DataFrame:
        rows = observed_table(run_dir, table)
        return rows.filter(pl.col("store_id") == store_id).select(columns).collect()

    def hidden(table: str, *columns: str) -> pl.DataFrame:
        rows = hidden_table(run_dir, table)
        return rows.filter(pl.col("store_id") == store_id).select(columns).collect()

    catalog = observed("catalog", "variant_id", "size_index", "size")
    snapshots = observed("snapshots", "variant_id", "day", "recorded_units")
    sales = observed("sales", "variant_id", "day", "units", "paid_cents", "currency")
    balances = hidden("balances", "variant_id", "day", "physical_units")
    outcomes = hidden("outcomes", "first_choice", "fulfilled_variant")
    traffic = hidden("traffic", "visits", "requests")

    sold = sales.filter(pl.col("units") > 0).select("variant_id", "day").unique()
    store_weeks = weeks.filter(pl.col("store_id") == store_id)
    bought = outcomes["fulfilled_variant"]
    return _StoreCounts(
        counts=Counter(
            variants_listed=catalog.height,
            variants_on_offer=snapshots["variant_id"].n_unique(),
            units_sold=sales["units"].sum(),
            variant_days=snapshots.height,
            days_without_a_sale=snapshots.join(sold, on=["variant_id", "day"], how="anti").height,
            weeks=store_weeks.height,
            weeks_without_a_sale=store_weeks.filter(pl.col("y") <= 0).height,
            days_with_traffic=traffic.height,
            visits=traffic["visits"].sum(),
            requests_of_visitors=traffic["requests"].sum(),
            requests=outcomes.height,
            substitutions=(bought != outcomes["first_choice"]).sum(),
            walk_aways=bought.null_count(),
        ),
        paid_cents=Counter(
            dict(sales.group_by("currency").agg(pl.col("paid_cents").sum()).sort("currency").rows())
        ),
        recorded=_shelf(snapshots, "recorded_units"),
        physical=_shelf(balances, "physical_units"),
        sizes=_sizes(catalog, sales),
    )


def _shelf(closing: pl.DataFrame, units: str) -> _Shelf:
    """Find the stockouts of every variant: the days in a row with no units at closing time."""
    empty = closing.filter(pl.col(units) <= 0).sort("variant_id", "day")
    # Number a variant's empty days 1, 2, 3 and take that number off the date. Days in a row
    # all land on the same date, and a gap moves the next ones to another.
    number = pl.duration(days=pl.int_range(pl.len()).over("variant_id"))
    stockouts = (
        empty.with_columns(together=pl.col("day") - number)
        .group_by("variant_id", "together")
        .agg(days=pl.len(), until=pl.col("day").max())
    )
    return _Shelf(
        variant_days=closing.height,
        stockout_days=tuple(stockouts["days"]),
        still_empty=stockouts.filter(pl.col("until") == closing["day"].max()).height,
    )


def _sizes(catalog: pl.DataFrame, sales: pl.DataFrame) -> tuple[SizeShare, ...]:
    """Every size the store lists, smallest first, with its share of the units sold."""
    units = sales.group_by("variant_id").agg(pl.col("units").sum())
    by_size = (
        catalog.join(units, on="variant_id", how="left")
        .group_by("size_index", "size")
        .agg(pl.col("units").sum())
        .sort("size_index")
    )
    total = by_size["units"].sum()
    return tuple(
        SizeShare(size_index=index, size=size, units=sold, share=_share(sold, total))
        for index, size, sold in by_size.rows()
    )


# --- From counts to measures, for one store or for all of them ---


def _observed_measures(
    parts: Sequence[_StoreCounts], sizes: tuple[SizeShare, ...]
) -> ObservedMeasures:
    n = _total([part.counts for part in parts])
    shares = [size.share for size in sizes if size.share is not None]
    return ObservedMeasures(
        variants_listed=n["variants_listed"],
        variants_on_offer=n["variants_on_offer"],
        units_sold=n["units_sold"],
        paid_cents=dict(sorted(_total([part.paid_cents for part in parts]).items())),
        variant_days=n["variant_days"],
        variant_days_without_a_sale=n["days_without_a_sale"],
        zero_sales_day_share=_share(n["days_without_a_sale"], n["variant_days"]),
        style_color_weeks=n["weeks"],
        style_color_weeks_without_a_sale=n["weeks_without_a_sale"],
        zero_sales_week_share=_share(n["weeks_without_a_sale"], n["weeks"]),
        stockouts=_stockouts([part.recorded for part in parts]),
        best_size_share=max(shares, default=None),
        sizes=sizes,
    )


def _hidden_measures(parts: Sequence[_StoreCounts]) -> HiddenMeasures:
    n = _total([part.counts for part in parts])
    unmet = n["substitutions"] + n["walk_aways"]
    return HiddenMeasures(
        visits=n["visits"] if n["days_with_traffic"] else None,
        requests=n["requests"],
        substitutions=n["substitutions"],
        walk_aways=n["walk_aways"],
        unmet_first_choices=unmet,
        conversion=_share(n["requests_of_visitors"], n["visits"]),
        substitution_rate=_share(n["substitutions"], n["requests"]),
        walk_away_rate=_share(n["walk_aways"], n["requests"]),
        unmet_first_choice_share=_share(unmet, n["requests"]),
        stockouts=_stockouts([part.physical for part in parts]),
    )


def _stockouts(shelves: Sequence[_Shelf]) -> Stockouts:
    lengths = [days for shelf in shelves for days in shelf.stockout_days]
    variant_days = sum(shelf.variant_days for shelf in shelves)
    return Stockouts(
        variant_days=variant_days,
        empty_variant_days=sum(lengths),
        empty_share=_share(sum(lengths), variant_days),
        stockouts=len(lengths),
        median_days=float(median(lengths)) if lengths else None,
        mean_days=float(mean(lengths)) if lengths else None,
        longest_days=max(lengths, default=None),
        still_empty_at_the_end=sum(shelf.still_empty for shelf in shelves),
    )


def _variation(stores: Sequence[object], names: Sequence[str]) -> tuple[Variation, ...]:
    rows = []
    for name in names:
        values = [value for store in stores if (value := _get(store, name)) is not None]
        rows.append(
            Variation(
                measure=name,
                stores=len(values),
                smallest=min(values, default=None),
                median=median(values) if values else None,
                largest=max(values, default=None),
            )
        )
    return tuple(rows)


def _get(measures: object, name: str) -> float | None:
    """A number by its name. "stockouts.empty_share" is the empty_share inside stockouts."""
    for part in name.split("."):
        measures = getattr(measures, part)
    return measures


def _total(counters: Sequence[Counter[str]]) -> Counter[str]:
    return sum(counters, Counter())


def _share(part: int, whole: int) -> float | None:
    """A share of nothing is unknown. Writing 0 would say something was measured."""
    return part / whole if whole else None


# --- The written report ---

_NAMES: Final = {
    "variants_on_offer": "Variants on offer",
    "units_sold": "Units sold",
    "zero_sales_day_share": "Days without a sale, per variant",
    "zero_sales_week_share": "Weeks without a sale, per style and colour",
    "best_size_share": "Share of the best-selling size",
    "visits": "Visits",
    "requests": "Requests",
    "conversion": "Conversion",
    "substitution_rate": "Took something else",
    "walk_away_rate": "Left with nothing",
    "unmet_first_choice_share": "First choice not met",
    "stockouts.empty_share": "Empty shelves",
    "stockouts.median_days": "Median stockout, in days",
}


def _markdown(run: RunMeasures) -> str:
    seen, true = run.observed, run.hidden
    lines = [
        f"## What is in {run.run_id}",
        "",
        f"{run.stores} generated stores, {run.days} days each. These numbers describe the "
        "simulator, not real stores.",
        "",
        "A variant is one style in one colour and one size. The median is the middle value when "
        "all are put in order.",
        "",
        "### What the stores' own records show (observed)",
        "",
        "| Number | Value | What it means |",
        "|---|---:|---|",
        _row("Variants listed", seen.variants_listed, "In the catalogs, launched or still to come"),
        _row("Variants on offer", seen.variants_on_offer, "Launched before the run ended"),
        _row("Units sold", seen.units_sold, "One line on the till is one unit"),
        *(
            _row(f"Money taken, {currency}", f"{cents / 100:,.2f}", "What shoppers paid")
            for currency, cents in seen.paid_cents.items()
        ),
        _row(
            "Days without a sale",
            _percent(seen.zero_sales_day_share),
            f"Of {seen.variant_days:,} variant-days on offer, the share on which none sold",
        ),
        _row(
            "Weeks without a sale",
            _percent(seen.zero_sales_week_share),
            f"Of {seen.style_color_weeks:,} weeks of one style and colour in one store, sizes "
            "together, the share in which none sold",
        ),
        *_stockout_rows(seen.stockouts, "the record said 0 units or fewer"),
        "",
        "### What really happened (hidden)",
        "",
        "Only the simulator knows these. They are never shown to a model.",
        "",
        "| Number | Value | What it means |",
        "|---|---:|---|",
        _row("Visits", _number(true.visits), "Everyone who came in"),
        _row("Requests", true.requests, "Shoppers who asked for one product"),
        _row("Conversion", _percent(true.conversion), "The share of visits that made a request"),
        _row(
            "Took something else",
            _percent(true.substitution_rate),
            "The share of requests that ended in the sale of another variant",
        ),
        _row(
            "Left with nothing",
            _percent(true.walk_away_rate),
            "The share of requests that ended without a sale",
        ),
        _row(
            "First choice not met",
            _percent(true.unmet_first_choice_share),
            "The two above added together",
        ),
        *_stockout_rows(true.stockouts, "the shelf was really empty"),
        "",
        "### How different the stores are",
        "",
        "Each number is worked out per store first. A store without the number is left out.",
        "",
        "| Layer | Number | Smallest | Median | Largest |",
        "|---|---|---:|---:|---:|",
        *(_variation_row("observed", row) for row in run.observed_variation),
        *(_variation_row("hidden", row) for row in run.hidden_variation),
        "",
        "### Sizes, per store (observed)",
        "",
        "The share of a store's units sold in each size, from the smallest size to the largest.",
        "",
        "| Store | Units sold | Best-selling size | Every size |",
        "|---|---:|---:|---|",
        *(
            f"| {store.store_id} | {store.observed.units_sold:,} "
            f"| {_percent(store.observed.best_size_share)} "
            f"| {', '.join(f'{s.size}: {_percent(s.share)}' for s in store.observed.sizes)} |"
            for store in run.by_store
        ),
    ]
    return "\n".join(lines) + "\n"


def _row(name: str, value: int | str, meaning: str) -> str:
    return f"| {name} | {value if isinstance(value, str) else _number(value)} | {meaning} |"


def _stockout_rows(stockouts: Stockouts, empty: str) -> list[str]:
    return [
        _row(
            "Empty shelves",
            _percent(stockouts.empty_share),
            f"Of {stockouts.variant_days:,} variant-days, the share on which {empty} at closing",
        ),
        _row(
            "Stockouts",
            stockouts.stockouts,
            f"Rows of empty days without a gap. {stockouts.still_empty_at_the_end:,} were still "
            "going when the run ended, so they really last longer than counted here",
        ),
        _row(
            "Median stockout, in days",
            _number(stockouts.median_days),
            "The middle length: at least half last this long",
        ),
        _row(
            "Mean stockout, in days",
            _number(stockouts.mean_days),
            "The ordinary average, which a few very long ones pull up",
        ),
        _row("Longest stockout, in days", _number(stockouts.longest_days), "The worst one"),
    ]


def _variation_row(layer: str, row: Variation) -> str:
    show = _percent if row.measure.endswith(("_share", "_rate", "conversion")) else _number
    values = " | ".join(show(value) for value in (row.smallest, row.median, row.largest))
    return f"| {layer} | {_NAMES[row.measure]} | {values} |"


def _percent(share: float | None) -> str:
    return "nothing to measure" if share is None else f"{share:.1%}"


def _number(value: float | None) -> str:
    if value is None:
        return "nothing to measure"
    return f"{value:,.1f}".removesuffix(".0")
