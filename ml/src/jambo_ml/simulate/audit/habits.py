"""What a habit of the simulator is worth to somebody who knows it.

    uv run python -m jambo_ml.simulate.audit.habits --run <a run's name or folder>

A habit is something that is true in every generated store and not in every real one. Each one is
turned into a rule of a line or two, and scored next to the same rule without the habit. The gap is
what a model would win by learning the habit. It exports the run first, and the rules see the
export only. The hidden layer marks them, and gives the yardstick in ceiling.py.

Two scores, both "lower is better":

- wrmsse: the score of the leaderboard, day by day, against what sold.
- four-week miss: for each item, the units forecast for 28 days against the units shoppers asked
  for first. All the misses added up, as a share of all the units. This is close to what an owner
  needs for a reorder.
"""

import argparse
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import polars as pl

from jambo_ml.backtest.run import Forecaster, run_backtest
from jambo_ml.experiments.synthetic_baselines import (
    WRMSSE_LEVELS,
    LoadedRun,
    find_run,
    load_run,
    morning_of,
)
from jambo_ml.metrics.evaluate import evaluate
from jambo_ml.simulate.audit.ceiling import KnowsTheShoppers
from jambo_ml.simulate.audit.tables import Export
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.truth import daily_true_demand

YEAR = 365.2425
# A new store sells little while it finds its feet, so the wave is drawn through later days.
SETTLED = 90

# Days and units of one store: which days (as day numbers), a row per day and a column per item
# (nan before the item is on sale), and the days to forecast.
Whole = Callable[[np.ndarray, np.ndarray, np.ndarray], np.ndarray]


def weekday(days: np.ndarray) -> np.ndarray:
    """0 for Monday to 6 for Sunday, from day numbers."""
    return (days - 1) % 7


# --- How much the whole store sells ---


def week_shape(days: np.ndarray, units: np.ndarray, shape: str) -> np.ndarray:
    """How busy each weekday is next to the average day, over everything seen so far.

    "flat": all the same. "weekend": one number for Saturday and Sunday and one for the rest,
    which is how the simulator makes a week. "seven": a number for each day, as anybody would.
    """
    seven = np.ones(7)
    if shape != "flat" and units.sum() > 0:
        level = np.convolve(units, np.ones(7) / 7, "same")
        of = weekday(days)
        seven = np.array([units[of == d].sum() / max(level[of == d].sum(), 1e-9) for d in range(7)])
        if shape == "weekend":
            seven = np.repeat([seven[:5].mean(), seven[5:].mean()], [5, 2])
    return seven / max(seven.mean(), 1e-9)


def recent_total(last: int, shape: str) -> Whole:
    """The average of the last days, with a week of this shape."""

    def total(days: np.ndarray, units: np.ndarray, ahead: np.ndarray) -> np.ndarray:
        sold = np.nansum(units, axis=1)
        return sold[-last:].mean() * week_shape(days, sold, shape)[weekday(ahead)]

    return total


def along_a_wave(last: int, year: float = YEAR) -> Whole:
    """The same, carried along one smooth wave a year, which is how the simulator makes a year."""

    def wave(at: np.ndarray) -> np.ndarray:
        turn = 2 * np.pi * at / year
        return np.stack([np.ones(len(at)), np.cos(turn), np.sin(turn)], axis=1)

    def total(days: np.ndarray, units: np.ndarray, ahead: np.ndarray) -> np.ndarray:
        # The shortest valid history ends on the settling day. With fewer settled days
        # than coefficients, use the same weekend rule without a seasonal adjustment.
        if len(days) < SETTLED + 3:
            return recent_total(last, "weekend")(days, units, ahead)
        # Now and then a day has six times the shoppers. It must not bend the wave.
        sold = np.nansum(units, axis=1)
        calm = np.minimum(sold, np.quantile(sold, 0.97))
        fit = np.linalg.lstsq(wave(days[SETTLED:]), calm[SETTLED:], rcond=None)[0]
        least = max(0.15 * calm[SETTLED:].mean(), 1e-9)
        then = np.maximum(wave(ahead) @ fit, least)
        now = np.maximum(wave(days[-last:]) @ fit, least).mean()
        return recent_total(last, "weekend")(days, units, ahead) * then / now

    return total


# --- How the store's sales are divided over its items ---


def recent_shares(last: int) -> Whole:
    def shares(days: np.ndarray, units: np.ndarray, ahead: np.ndarray) -> np.ndarray:
        return np.nansum(units[-last:], axis=0) / np.maximum((~np.isnan(units[-last:])).sum(0), 1)

    return shares


def usual_shares(blocks: int, starts: int) -> Whole:
    """An item's middle share over the last blocks of fourteen days, so that one trend counts less.

    The simulator's trends change on days whose number divides by 14. With starts=0 the blocks are
    exactly its own, and with 7 they are half a block off.
    """

    def shares(days: np.ndarray, units: np.ndarray, ahead: np.ndarray) -> np.ndarray:
        of = (days - starts) // 14
        sold = np.nansum(units, axis=1)
        parts = []
        for block in np.unique(of)[-blocks:]:
            here = of == block
            on_sale = ~np.isnan(units[here])
            chance = (on_sale * sold[here][:, None]).sum(axis=0)
            part = np.nansum(units[here], axis=0) / np.maximum(chance, 1e-9)
            parts.append(np.where(chance > 0, part, np.nan))
        seen = np.array(parts)
        empty = np.isnan(seen).all(axis=0)
        return np.where(empty, 0.0, np.nanmedian(np.where(empty, 0.0, seen), axis=0))

    return shares


@dataclass(frozen=True)
class Rule:
    """A forecast in two steps: what the store sells in all, and each item's part of that."""

    name: str
    total: Whole
    shares: Whole

    @property
    def settings(self) -> dict[str, object]:
        return {"rule": self.name}

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        coming = future["date"].unique().sort()
        ahead = coming.dt.epoch("d").to_numpy() + date(1970, 1, 1).toordinal()
        answers = []
        store = pl.col("series_id").str.split("|").list.first()
        asked = history.join(future.select("series_id").unique(), on="series_id", how="semi")
        for _, rows in asked.group_by(store, maintain_order=True):
            wide = rows.pivot(on="series_id", index="date", values="y").sort("date")
            names = wide.columns[1:]
            days = wide["date"].dt.epoch("d").to_numpy() + date(1970, 1, 1).toordinal()
            units = wide.select(names).to_numpy()
            part = self.shares(days, units, ahead)
            part = part / max(part.sum(), 1e-9)
            guess = np.outer(part, self.total(days, units, ahead))
            answers.append(
                pl.DataFrame(
                    {
                        "series_id": np.repeat(names, len(coming)),
                        "date": pl.concat([coming] * len(names)),
                        "y_hat": np.maximum(guess, 0.0).reshape(-1),
                    }
                )
            )
        return future.select("series_id", "date").join(
            pl.concat(answers), on=["series_id", "date"], how="left"
        )


RULES = (
    Rule("last 28 days", recent_total(28, "flat"), recent_shares(28)),
    Rule("+ seven weekday numbers", recent_total(28, "seven"), recent_shares(28)),
    Rule("+ one weekend number", recent_total(28, "weekend"), recent_shares(28)),
    Rule("store over 56 days", recent_total(56, "weekend"), recent_shares(28)),
    Rule("store on a yearly wave", along_a_wave(56), recent_shares(28)),
    Rule("store on a wave of 250 days", along_a_wave(56, 250.0), recent_shares(28)),
    Rule("trend blocks, right start", recent_total(28, "weekend"), usual_shares(5, 0)),
    Rule("trend blocks, wrong start", recent_total(28, "weekend"), usual_shares(5, 7)),
)


# --- Scoring ---


def four_week_miss(forecasts: pl.DataFrame, truth: str) -> float:
    """All the misses of 28-day totals, item by item, as a share of all the units."""
    totals = forecasts.group_by("fold", "series_id").agg(pl.col("y_hat", truth).sum())
    return (totals["y_hat"] - totals[truth]).abs().sum() / totals[truth].sum()


def score(methods: Sequence[Forecaster], run: LoadedRun, wanted: pl.DataFrame) -> pl.DataFrame:
    """Both scores of each method. wanted: series_id, date and the first choices of that day."""
    rows = []
    for method in methods:
        made = run_backtest(method, run.data, run.folds, histories=run.histories)
        made = made.join(wanted, on=["series_id", "date"], how="left")
        daily = evaluate(made, run.data, WRMSSE_LEVELS).overall["wrmsse"]
        rows.append((method.name, daily, four_week_miss(made, "wanted")))
    return pl.DataFrame(rows, schema=["rule", "wrmsse", "four_week_miss"], orient="row")


def size_forecasts(sales: pl.DataFrame, items: pl.DataFrame, cutoff: date) -> pl.DataFrame:
    """The next 28 days of every size, in two ways, from the sales the store knows of so far.

    own: what this size sold in the last 28 days.
    curve: what the style and colour sold in the last 28 days, divided over its sizes the way
        the whole store sells sizes. The simulator gives a store one size curve for everything.

    sales: variant_id, day, units. items: store_id, variant_id, size, launch_day.
    """
    whole, sizes = ["store_id", "colour"], ["store_id", "size"]
    recent = pl.col("day") >= cutoff - timedelta(days=28)
    sold = sales.group_by("variant_id").agg(
        own=pl.col("units").filter(recent).sum().cast(pl.Float64), ever=pl.col("units").sum()
    )
    return (
        items.filter(pl.col("launch_day") < cutoff)
        .with_columns(colour=pl.col("variant_id").str.replace(r"/[^/]*$", ""))
        .join(sold, on="variant_id", how="left")
        .with_columns(pl.col("own", "ever").fill_null(0))
        .with_columns(weight=pl.col("ever").mean().over(sizes) + 1e-6)
        .with_columns(
            curve=pl.col("own").sum().over(whole)
            * pl.col("weight")
            / pl.col("weight").sum().over(whole)
        )
        .select("variant_id", "own", "curve")
        .sort("variant_id")
    )


def score_sizes(export: Export, run: LoadedRun, wanted: pl.DataFrame) -> pl.DataFrame:
    """The four-week miss per size. wanted: series_id, date and the first choices of that day."""
    items = export.table("catalog").select("store_id", "variant_id", "size", "launch_day")
    parts = []
    for fold in run.folds:
        known = export.table("sales").filter(
            pl.col("available_at") < morning_of(export.folder, fold.cutoff)
        )
        until = fold.cutoff + timedelta(days=fold.horizon - 1)
        asked = (
            wanted.filter(pl.col("date").is_between(fold.cutoff, until))
            .group_by(variant_id=pl.col("series_id").str.split("|").list.last())
            .agg(pl.col("wanted").sum())
        )
        # Apply the same eligibility as the backtest after producing predictions.
        # Hidden demand can include a partial window for a store that shut for good.
        eligible = (
            run.data.filter(pl.col("date").is_between(fold.cutoff, until))
            .select("store_id")
            .unique()
        )
        scored_items = items.join(eligible, on="store_id", how="semi").select("variant_id")
        forecasts = size_forecasts(known, items, fold.cutoff)
        parts.append(
            forecasts.join(scored_items, on="variant_id", how="semi").join(asked, on="variant_id")
        )
    made = pl.concat(parts)
    rows = [
        (name, (made[column] - made["wanted"]).abs().sum() / made["wanted"].sum())
        for name, column in (("size's own last 28 days", "own"), ("one size curve", "curve"))
    ]
    return pl.DataFrame(rows, schema=["rule", "four_week_miss"], orient="row")


def measure(run_dir: Path, *, rules_only: bool = False) -> tuple[pl.DataFrame, pl.DataFrame]:
    """The scores of every rule on an export of this run: per colour, and per size."""

    def wanted(level: str) -> pl.DataFrame:
        asked = pl.col("first_choice_requests").cast(pl.Float64)
        return daily_true_demand(run_dir, level=level).select("series_id", "date", wanted=asked)

    with TemporaryDirectory(prefix="habits-") as folder:
        place = export_run(run_dir, Path(folder) / "whole")
        run = load_run(place, "style_color")
        colours = score(RULES, run, wanted("style_color"))
        sizes = score_sizes(Export(place), run, wanted("variant"))
        if rules_only:
            return colours, sizes
        yardstick = score([KnowsTheShoppers(run_dir)], run, wanted("style_color"))
    return pl.concat([colours, yardstick]), sizes


def as_table(colours: pl.DataFrame, sizes: pl.DataFrame) -> str:
    lines = ["| Rule, per style and colour | wrmsse | Four-week miss |", "|---|---:|---:|"]
    lines += [f"| {name} | {a:.3f} | {b:.1%} |" for name, a, b in colours.rows()]
    lines += ["", "| Rule, per size | Four-week miss |", "|---|---:|"]
    lines += [f"| {name} | {miss:.1%} |" for name, miss in sizes.rows()]
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="What the simulator's habits are worth.")
    parser.add_argument("--run", required=True, help="the run, with its hidden folder")
    parser.add_argument(
        "--rules-only",
        action="store_true",
        help="omit the hidden yardstick on settings it cannot model",
    )
    given = parser.parse_args(argv)
    try:
        result = measure(find_run(given.run), rules_only=given.rules_only)
        if given.rules_only:
            print("Hidden yardstick omitted (--rules-only).")
        print(as_table(*result))
    except ValueError as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
