"""Missed first wishes, apart by the kind of shoe, beside row 6 of the gate and not in its place.

Row 6 counts every first wish alike. A winter boot that is sold out in its last weeks is what an
owner hopes for, and an evergreen shoe that is gone is not. Asked for by Ishnoor on 30 December
2026. It judges nothing: no limit is set here, and row 6 stays as it is.

It reads the hidden layer, so nothing here may ever become a feature. A shoe is evergreen when it
truly is, whatever its owner takes it for. With baskets a person counts once, by the first wish,
with comes_again by the first time they ask, and whoever stayed at home is not in it: as in row 6.

    uv run python -m jambo_ml.simulate.realism.misses_apart <run folder> ...
"""

import argparse
import json
from collections.abc import Mapping
from datetime import date, timedelta
from pathlib import Path
from typing import Final

import polars as pl

from jambo_ml.simulate.realism.gate import MOST_MISSED, troubles
from jambo_ml.simulate.weekly import observed_table
from jambo_ml.simulate.world.collections import LAUNCH_DAYS
from jambo_ml.simulate.world.core_styles import StyleSeasons, season_of, style_seasons
from jambo_ml.simulate.world.demand_habits import USUAL
from jambo_ml.simulate.world.lifecycle import product_lifecycle

# The first two thirds of a season are its main weeks. Ishnoor's text says 60 to 75%.
MAIN_WEEKS: Final = 2 / 3
KINDS: Final = (
    "evergreen",
    "seasonal, main weeks",
    "seasonal, last third",
    "seasonal, out of season",
)
_LATER: Final = r"/(2|again-\d+|exchange)$"  # as in the gate: not a first wish


def kind_on(begins: date | None, length: int, day: date) -> str:
    """What kind of wish it is to want a shoe that day. begins is None for an evergreen one."""
    if begins is None:
        return KINDS[0]
    start, end = season_of(begins, length, day)
    if not start <= day <= end:
        return KINDS[3]
    return KINDS[1] if (day - start).days < MAIN_WEEKS * length else KINDS[2]


def count(wishes: pl.DataFrame, shoes: pl.DataFrame) -> pl.DataFrame:
    """Per store and kind: how many were asked for, missed, and left the person with nothing.

    wishes has store_id, wanted, day and fulfilled_variant. shoes has store_id, wanted, begins (none
    for an evergreen shoe) and length.
    """
    found = wishes.join(shoes, on=["store_id", "wanted"], how="left")
    if unknown := found["length"].null_count():
        raise ValueError(f"{unknown} wishes are for a shoe that the store does not have")
    days = found.select("begins", "length", "day").unique()
    kinds = [kind_on(*row) for row in days.iter_rows()]
    return (
        found.join(
            days.with_columns(kind=pl.Series(kinds, dtype=pl.String)),
            on=["begins", "length", "day"],
            nulls_equal=True,
        )
        .group_by("store_id", "kind")
        .agg(
            asked=pl.len().cast(pl.Int64),
            missed=pl.col("wanted")
            .eq_missing(pl.col("fulfilled_variant"))
            .not_()
            .sum()
            .cast(pl.Int64),
            nothing=pl.col("fulfilled_variant").is_null().sum().cast(pl.Int64),
        )
        .sort("store_id", "kind")
    )


def first_wishes(run_dir: Path) -> pl.DataFrame:
    """Every first wish of a run by what was wanted, on the store's own day."""

    def hidden(table_name: str) -> pl.LazyFrame:
        rows = pl.scan_parquet(run_dir / "hidden" / f"synthetic_hidden_{table_name}.parquet")
        return rows.filter(~pl.col("event_id").str.contains(_LATER))

    ids = ["store_id", "event_id"]
    asked = hidden("outcomes").select(*ids, "at", "first_choice", "fulfilled_variant")
    if (run_dir / "hidden" / "synthetic_hidden_not_on_the_wall.parquet").is_file():
        changed = hidden("not_on_the_wall")
        silent = changed.filter(pl.col("asked_for").is_null())
        asked = pl.concat(
            [
                asked.join(changed.select(*ids, "wanted"), on=ids, how="left").with_columns(
                    wanted=pl.coalesce("wanted", "first_choice")
                ),
                silent.select(*ids, "at", "wanted"),
            ],
            how="diagonal",
        )
    else:
        asked = asked.with_columns(wanted=pl.col("first_choice"))
    zones = observed_table(run_dir, "stores").select("store_id", "timezone").unique().collect()
    rows = asked.select("store_id", "at", "wanted", "fulfilled_variant").collect(engine="streaming")
    return pl.concat(
        rows.filter(pl.col("store_id") == store)
        .with_columns(day=pl.col("at").dt.convert_time_zone(zone).dt.date())
        .drop("at")
        for store, zone in zones.iter_rows()
    )


def opening_until(store: dict) -> date:
    """The last day on which a launch still belongs to the opening range, as the world has it."""
    first = date.fromisoformat(store["first_day"])
    if store["source"]["options"].get("steady_start"):
        return first
    return first + timedelta(days=LAUNCH_DAYS)


def agrees(seasons: StyleSeasons, recorded: Mapping[str, float], styles: int) -> bool:
    """Whether the manifest can have come from these seasons.

    It also counts styles that were planned for a day after the run. The store never had them, so
    they are not in its catalog, and which of the others are evergreen does not depend on them.
    """
    never_came = recorded["core"] + recorded["seasonal"] - styles
    return (
        seasons.rule.season_days == recorded["season_days"]
        and 0 <= recorded["core"] - len(seasons.core) <= never_came
        and 0 <= recorded["called_core"] - len(seasons.called_core) <= never_came
    )


def shoes_of(run_dir: Path, manifest: dict) -> pl.DataFrame:
    """When the season of every variant begins, worked out again by the world's own code."""
    catalog = (
        observed_table(run_dir, "catalog")
        .select("store_id", "variant_id", "style_id", "color", "launch_day")
        .unique(["store_id", "variant_id"])
        .collect()
        .partition_by("store_id", as_dict=True)
    )
    rows = []
    for store in manifest["scenario"]["stores"]:
        seed, name = store["source"]["seed"], store["store_id"]
        resolved, first = store["source"]["resolved"], date.fromisoformat(store["first_day"])
        mine = catalog[(name,)]
        launches = {(s, c): day for _, _, s, c, day in mine.iter_rows()}
        demand = resolved.get("demand_habits") or {}
        mix = (resolved.get("product_rules") or {}).get("mix")
        profiles = {
            item: product_lifecycle(
                seed,
                name,
                *item,
                tuple(mix) if mix else None,
                spread=demand.get("appeal_spread", USUAL.appeal_spread),
                pace=demand.get("ageing_pace", USUAL.ageing_pace),
            )
            for item in launches
        }
        seasons = style_seasons(seed, name, profiles, launches, first, opening_until(store))
        styles = {style for style, _ in launches}
        if not agrees(seasons, resolved["core_styles"], len(styles)):
            raise ValueError(f"{name}: the manifest has other evergreen styles than worked out")
        rows += [
            (name, v, None if s in seasons.core else seasons.begins[s, c], seasons.rule.season_days)
            for _, v, s, c, _ in mine.iter_rows()
        ]
    return pl.DataFrame(
        rows,
        schema={"store_id": str, "wanted": str, "begins": pl.Date, "length": pl.Int64},
        orient="row",
    )


def apart(run_dir: Path, manifest: dict) -> pl.DataFrame:
    """The count of one run, held against the gate's own: together it has to miss as many."""
    counted = count(first_wishes(run_dir), shoes_of(run_dir, manifest))
    together = counted.group_by("store_id").agg(
        again=pl.col("missed").sum() / pl.col("asked").sum()
    )
    off = (
        troubles(run_dir)
        .join(together, on="store_id", how="left")
        .filter((pl.col("missed").fill_null(-1) - pl.col("again").fill_null(-1)).abs() > 1e-9)
    )
    if off.height:
        raise ValueError(f"{off.height} stores miss another share here than in the gate")
    return counted


def table(counted: pl.DataFrame) -> str:
    """The counts in words, of all stores together."""
    whole = counted["asked"].sum()
    lines = [
        "| First wishes for | Of all wishes | Missed, all together | Missed, average store | "
        "Left with nothing | Stores that miss over half of these |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for kind in (*KINDS, None):
        rows = counted if kind is None else counted.filter(pl.col("kind") == kind)
        stores = rows.group_by("store_id").agg(pl.col("asked", "missed", "nothing").sum())
        name = kind or "all first wishes"
        if not stores.height:
            lines.append(f"| {name} | 0% | - | - | - | 0 of 0 |")
            continue
        asked, missed, nothing = (stores[c].sum() for c in ("asked", "missed", "nothing"))
        shares = stores["missed"] / stores["asked"]
        lines.append(
            f"| {name} | {asked / whole:.0%} | {missed / asked:.0%} | {shares.mean():.0%} | "
            f"{nothing / asked:.0%} | {(shares > MOST_MISSED).sum()} of {stores.height} |"
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path)
    runs = parser.parse_args().runs
    found = []
    for number, run in enumerate(runs):
        manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        found.append(
            apart(run, manifest).with_columns(
                store_id=pl.concat_str(pl.lit(f"{number}/"), pl.col("store_id"))
            )
        )
    print(table(pl.concat(found)))


if __name__ == "__main__":
    main()
