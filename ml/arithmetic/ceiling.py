"""How much room is there above the plain rule? Experiment 1, with a forecaster who knows it all.

    PYTHONPATH=src python -m arithmetic.ceiling RUN [RUN ...]

`knows all` has the rate at which every shoe will be asked for (rate.py), so only luck and the
owner's markdowns are left to it. `knows today` has the true rate of the last four weeks and nothing
of what comes: it is a perfect look at the present. No model is either of them. What lies between
the rule and `knows all` is all that a model can ever win.
"""

import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import timedelta
from multiprocessing import get_context
from statistics import median

import polars as pl

from arithmetic import bench, rate
from arithmetic.shop import SHOE, load

RULE = "half and half"
WHO = {"the rule": "expected", "knows today": "now", "knows all": "will"}


def with_rates(job: tuple[tuple[str, str], pl.DataFrame]) -> pl.DataFrame:
    (name, store), rows = job
    first = load(rate.ROOT / name, store, ("store_days",))["store_days"]["day"].min()
    known, parts = rate.shop_rates((name, store)), []
    for (evening, ahead), part in rows.group_by("evening", "ahead"):
        day = first + timedelta(evening)
        will = rate.expected(known, day, 0, ahead).select(*SHOE, will="expected")
        now = rate.expected(known, day, -28, 0).select(*SHOE, now=pl.col("expected") * ahead / 28)
        parts.append(part.join(will, on=SHOE, how="left").join(now, on=SHOE, how="left"))
    return pl.concat(parts).with_columns(pl.col("will", "now").fill_null(0.0))


def misses(rows: pl.DataFrame, column: str) -> list[float]:
    """Of each shop with something wanted: pairs off for each pair wanted."""
    off = (pl.col(column) - pl.col("wanted")).abs().sum() / pl.col("wanted").sum()
    shops = rows.group_by("shop").agg(off=off, wanted=pl.col("wanted").sum())
    return shops.filter(pl.col("wanted") > 0)["off"].to_list()


def main(names: list[str]) -> None:
    rows = bench.run_bench([bench.ROOT / n for n in names], {RULE: bench.RULES[RULE]})
    shops = [
        (name, store)
        for name in names
        for store in sorted(
            pl.read_parquet(bench.ROOT / name / "observed/synthetic_observed_stores.parquet")[
                "store_id"
            ]
        )
    ]
    jobs = [(shops[n], part) for (n,), part in rows.group_by("shop")]
    with ProcessPoolExecutor(2, mp_context=get_context("spawn")) as pool:
        rows = pl.concat(pool.map(with_rates, jobs))
    print(f"{rows['shop'].n_unique()} shops. Pairs off for each pair wanted, middle shop")
    print("| Shoes | Days ahead | " + " | ".join(WHO) + " | Room above the rule |")
    print("| --- | ---: |" + " ---: |" * (len(WHO) + 1))
    for label, which in {
        "All": pl.lit(True),
        "On sale under 13 weeks": pl.col("age") < 91,
        "13 weeks to a year": pl.col("age").is_between(91, 363),
        "Over a year": pl.col("age") >= 364,
    }.items():
        for ahead in bench.HORIZONS:
            part = rows.filter(which, pl.col("ahead") == ahead)
            got = [median(misses(part, column)) for column in WHO.values()]
            room = 100 * (1 - got[-1] / got[0])
            numbers = " | ".join(f"{x:.2f}" for x in got)
            print(f"| {label} | {ahead} | {numbers} | {room:.0f} of 100 |")


if __name__ == "__main__":
    main(sys.argv[1:])
