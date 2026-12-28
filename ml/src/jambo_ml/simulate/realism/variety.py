"""How different the stores of one run are, whether any two are near copies, and why.

    uv run python -m jambo_ml.simulate.realism.variety --run <run folder> --out <new folder>

It writes variety.csv (one row per store) and variety.md. The measures come from the observed
tables. The settings they are set against come from manifest.json and from the store profiles,
which are hidden: they explain the measures and are never part of one.
"""

import argparse
import json
from collections.abc import Sequence
from datetime import date, timedelta
from math import isclose, log
from pathlib import Path
from typing import Final

import numpy as np
import polars as pl

from jambo_ml.simulate.realism.compare import generated_sales
from jambo_ml.simulate.realism.measures import measure_stores
from jambo_ml.simulate.weekly import observed_table
from jambo_ml.simulate.world.business import Store, business
from jambo_ml.simulate.world.environment import environment
from jambo_ml.simulate.world.shopper import preferences

SETTLING_DAYS: Final = 90

# What each measure says, in the order of the report.
TRAITS: Final[dict[str, str]] = {
    "units": "units sold",
    "products": "products that sold, one style in one colour each",
    "sell_through": "units sold, as a share of starting stock, units received and returns put back",
    "empty_share": "share of size-days (one size, one day) with no units recorded at closing",
    "zero_weeks": "share of product-weeks without a sale",
    "weekday_swing": "busiest minus quietest weekday, as a multiple of the average day",
    "month_swing": "busiest minus quietest month, as a multiple of the average week",
}

# The requests a week that low_traffic_floor lifts a store to, as in simulate/assembly.py.
LOW_FLOOR_REQUESTS: Final = (4, 6)


def window(first: date, last: date) -> tuple[date, int]:
    """The first Monday after the settling days, and the whole weeks from there to the end."""
    settled = first + timedelta(days=SETTLING_DAYS)
    start = settled + timedelta(days=-settled.weekday() % 7)
    weeks = ((last - start).days + 1) // 7
    if weeks < 1:
        raise ValueError(f"{first} to {last} leaves no whole week after {SETTLING_DAYS} days")
    return start, weeks


def store_traits(run_dir: Path) -> pl.DataFrame:
    """One row per store with every trait, from the observed tables alone."""
    days = observed_table(run_dir, "store_days").select(
        first=pl.col("day").min(), last=pl.col("day").max()
    )
    start, weeks = window(*days.collect().row(0))
    end = start + timedelta(days=7 * weeks - 1)
    in_window = pl.col("day").is_between(start, end)
    closing = observed_table(run_dir, "snapshots").select("store_id", "day", "recorded_units")
    shelf = closing.group_by("store_id").agg(
        empty_share=(pl.col("recorded_units") <= 0).filter(in_window).mean(),
        at_start=pl.col("recorded_units")
        .filter(pl.col("day") == start - timedelta(days=1))
        .clip(0)
        .sum(),
    )
    received = (
        observed_table(run_dir, "receipts")
        .filter(in_window)
        .group_by("store_id")
        .agg(received=pl.col("received_units").sum())
    )
    # A returned unit that goes back on the shelf can be sold again, so it is supply too.
    put_back = (
        observed_table(run_dir, "returns")
        .filter(in_window, pl.col("restocked"))
        .group_by("store_id")
        .agg(put_back=pl.len())
    )
    stock = (
        shelf.join(received, on="store_id", how="left")
        .join(put_back, on="store_id", how="left")
        .with_columns(pl.col("received", "put_back").fill_null(0))
        .collect(engine="streaming")
    )
    return (
        measure_stores(generated_sales(run_dir), start, weeks)
        .join(stock, on="store_id", how="left", validate="1:1")
        .with_columns(
            sell_through=pl.col("units") / pl.sum_horizontal("at_start", "received", "put_back")
        )
        .select("store_id", *TRAITS)
        .sort("store_id")
    )


def season_size(seed: int, profile: Store) -> float:
    """How much the visits a store was drawn to expect change over a year.

    The busiest Monday minus the quietest, as a multiple of the average Monday, before weather,
    holidays and chance. 0 for a store whose year is flat.
    """
    mondays = [date(2026, 1, 5) + timedelta(days=7 * n) for n in range(52)]
    visits = [sum(environment(seed, profile, monday).expected_visits) for monday in mondays]
    return (max(visits) - min(visits)) / (sum(visits) / len(visits))


def profile_as_run(seed: int, index: int, options: dict) -> Store:
    """The store as the run had it. The floor raises the visits of the quietest stores."""
    changed = {"floor_requests": LOW_FLOOR_REQUESTS} if options.get("low_traffic_floor") else {}
    if options.get("flat_weekends_27"):
        changed["flat_weekends_27"] = True
    return business(seed, index, traffic_floor=options["traffic_floor"], **changed)


def store_settings(manifest: dict) -> pl.DataFrame:
    """What was drawn for each store: from the manifest, and its profile from the seed."""
    rows = []
    for store in manifest["scenario"]["stores"]:
        source = store["source"]
        resolved, interim = source["resolved"], source["interim"]
        terms = list(resolved["supplier_terms"].values())
        # A store where nothing is ever lost has no settings for losses.
        losses = interim.get("shrinkage") or {"daily_loss_chance_per_unit": 0.0}
        profile = profile_as_run(source["seed"], source["index"], source["options"])
        shoppers = preferences(source["seed"], profile)
        requests = profile.weekly_visits * shoppers.conversion
        if not isclose(requests, resolved.get("weekly_requests", requests)):
            raise ValueError(f"{store['store_id']} was not made with the traffic worked out here")
        rows.append(
            {
                "store_id": store["store_id"],
                "weekly_visits": profile.weekly_visits,
                "weekly_requests": requests,
                # How far weekends are from ordinary days, whether quieter or busier.
                "weekend_lean": abs(log(profile.weekend_weight)),
                "season_size": season_size(source["seed"], profile),
                "return_probability": shoppers.return_probability,
                "segment": profile.segment,
                "styles": resolved["styles"],
                "timezone": store["timezone"],
                "hours_open": store["close_hour"] - store["open_hour"],
                "opening_units": store["opening_units"],
                "opening_cash": resolved["opening_cash_cents"],
                "pack_limit": resolved["opening_pack_limit"],
                "mean_promised_wait": sum(t["lead_days"] for t in terms) / len(terms),
                "daily_loss_chance": losses["daily_loss_chance_per_unit"],
            }
        )
    return pl.DataFrame(rows)


def explained(traits: pl.DataFrame, settings: pl.DataFrame) -> pl.DataFrame:
    """The share of each trait's differences that goes with each setting, one at a time.

    Traits and number settings are turned into places in the order of stores first, so one huge
    store does not decide the answer. For numbers this is the squared correlation of the places.
    For names, such as the time zone, it is the share of the variance between the groups. Shares
    of different settings overlap and do not add up.
    """
    both = traits.join(settings, on="store_id", how="inner", validate="1:1")
    if both.height != traits.height:
        raise ValueError("Some stores have no settings")
    rows = []
    for trait in (c for c in traits.columns if c != "store_id"):
        row: dict[str, object] = {"trait": trait}
        for setting in (c for c in settings.columns if c != "store_id"):
            known = both.select(trait, setting).drop_nulls()
            place = known[trait].rank()
            if known.schema[setting] == pl.String:
                group = pl.DataFrame({"g": known[setting], "p": place})
                between = group.select(pl.col("p").mean().over("g")).to_series()
                row[setting] = _share(between.var(), place.var())
            else:
                other = known[setting].rank()
                same = other.n_unique() < 2 or place.n_unique() < 2
                row[setting] = None if same else float(np.corrcoef(place, other)[0, 1] ** 2)
        rows.append(row)
    return pl.DataFrame(rows, infer_schema_length=None)


def near_copies(traits: pl.DataFrame, within: float) -> pl.DataFrame:
    """Every pair of stores whose places differ by at most `within` on every trait.

    A place runs from 0 (the lowest of all stores) to 1 (the highest). Stores that lack a trait
    are left out.
    """
    known = traits.drop_nulls()
    names = known["store_id"].to_list()
    columns = [c for c in known.columns if c != "store_id"]
    places = np.column_stack([(known[c].rank() - 1) / max(known.height - 1, 1) for c in columns])
    pairs = []
    for i in range(len(names) - 1):
        gap = np.abs(places[i + 1 :] - places[i]).max(axis=1)
        pairs += [
            (names[i], names[i + 1 + j], float(gap[j])) for j in np.flatnonzero(gap <= within)
        ]
    schema = {"store": pl.String, "other": pl.String, "gap": pl.Float64}
    return pl.DataFrame(pairs, schema=schema, orient="row").sort("gap", "store", "other")


def same_catalogs(*run_dirs: Path) -> int:
    """How many stores have exactly the items, costs and prices of an earlier store.

    A variant's name starts with its store's name, which is left out here.
    """
    item = pl.col("variant_id").str.strip_prefix(pl.col("store_id") + "/")
    columns = [item, "launch_day", "cost_cents", "list_price_cents"]
    stores, seen = 0, set()
    for run_dir in run_dirs:
        catalogs = (
            observed_table(run_dir, "catalog")
            .select("store_id", *columns)
            .sort("store_id", "variant_id")
            .group_by("store_id", maintain_order=True)
            .agg(pl.struct(pl.exclude("store_id")).alias("rows"))
            .collect()
        )
        stores += catalogs.height
        seen |= {str(rows.to_list()) for rows in catalogs["rows"]}
    return stores - len(seen)


def _share(part: float | None, whole: float | None) -> float | None:
    return part / whole if part is not None and whole else None


def _shown(value: float | None) -> str:
    if value is None:
        return "-"
    return f"{value:,.0f}" if value >= 100 else f"{value:.3f}"


def markdown(
    name: str, traits: pl.DataFrame, why: pl.DataFrame, copies: dict[float, int], repeated: int
) -> str:
    """The tables of the report. The sentences about them are written by hand elsewhere."""
    points = [0.0, 0.05, 0.25, 0.5, 0.75, 0.95, 1.0]
    lines = [f"# How different the stores are: {name}", "", "Generated data, no real store.", ""]
    lines += ["| Trait | Lowest | 5% | 25% | Middle | 75% | 95% | Highest | What it is |"]
    lines += ["|---|" + "---:|" * len(points) + "---|"]
    for trait, meaning in TRAITS.items():
        cells = [_shown(traits[trait].quantile(p, "linear")) for p in points]
        lines.append(f"| {trait} | {' | '.join(cells)} | {meaning} |")
    settings = [c for c in why.columns if c != "trait"]
    lines += ["", "Share of the differences that goes with each setting, one at a time:", ""]
    lines += [f"| Trait | {' | '.join(settings)} |", "|---|" + "---:|" * len(settings)]
    for row in why.iter_rows(named=True):
        cells = ["-" if row[s] is None else f"{row[s]:.0%}" for s in settings]
        lines.append(f"| {row['trait']} | {' | '.join(cells)} |")
    lines += ["", "| Places apart on every trait, at most | Pairs of stores |", "|---:|---:|"]
    lines += [f"| {within:.0%} | {count:,} |" for within, count in copies.items()]
    lines += ["", f"Stores with exactly the catalog of another: {repeated}", ""]
    return "\n".join(lines)


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    chosen = parser.parse_args(arguments)
    manifest = json.loads((chosen.run / "manifest.json").read_text(encoding="utf-8"))
    traits = store_traits(chosen.run)
    settings = store_settings(manifest)
    copies = {within: near_copies(traits, within).height for within in (0.02, 0.05, 0.1)}
    text = markdown(
        chosen.run.name, traits, explained(traits, settings), copies, same_catalogs(chosen.run)
    )
    chosen.out.mkdir(parents=True)
    traits.join(settings, on="store_id", how="left").write_csv(chosen.out / "variety.csv")
    (chosen.out / "variety.md").write_text(text, encoding="utf-8")
    print(f"Measured {traits.height} stores. Read {chosen.out / 'variety.md'}")


if __name__ == "__main__":
    main()
