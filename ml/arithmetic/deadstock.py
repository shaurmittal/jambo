"""Slow shoes and broken size runs (3.1 and 3.6 of the readiness matrix)."""

from datetime import date

import polars as pl

from arithmetic.shop import SHOE, Tables, shoes

HALF_YEAR = 26  # weeks
WINDOWS = {"last_13_weeks": (-91, 0), "season_last_year": (-364, -182), "whole_year": (-364, 0)}


def slow_shoes(known: Tables, evening: date) -> pl.DataFrame:
    """Shoes in stock, the most money likely to be left first.

    `weeks` is how long the stock lasts at the best pace we know: the last 13 weeks, the same half
    of last year, or the whole year. Half a pair is added, so that nothing sold is not endless.
    `likely_left` is what the last 13 weeks or the same half of last year would not sell in 26
    weeks. It comes out too low as a rule, because old shoes fade.
    """
    recent, season = pl.col("last_13_weeks") * 2, pl.col("season_last_year")
    pace = pl.max_horizontal(recent, season, pl.col("whole_year") / 2)
    left = (pl.col("stock") - pl.max_horizontal(recent, season)).clip(lower_bound=0)
    return (
        shoes(known, evening, WINDOWS)
        .filter(pl.col("stock") > 0)
        .with_columns(weeks=HALF_YEAR * pl.col("stock") / (pace + 0.5), likely_left=left)
        .with_columns(left_cents=pl.col("likely_left") * pl.col("cost_cents"))
        .sort(["left_cents", "weeks", *SHOE], descending=[True, True, False, False])
    )


def broken_runs(
    known: Tables, evening: date, under: float = 1 / 3, least_sizes: int = 4
) -> pl.DataFrame:
    """Shoes of which some sizes are there, and under a third of the run."""
    share = pl.col("sizes_left") / pl.col("sizes")
    return (
        shoes(known, evening, {})
        .with_columns(run_left=share)
        .filter(
            pl.col("sizes") >= least_sizes, pl.col("sizes_left") > 0, pl.col("run_left") < under
        )
        .sort(["run_left", *SHOE])
    )
