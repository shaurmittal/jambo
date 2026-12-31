"""Set paired runs beside their control, shop by shop.

    uv run python scripts/realism_rebuild/compare.py SUMMARIES PREFIX CONTROL NAME [NAME ...]

SUMMARIES is the folder that summarise.py wrote to. Shops have different currencies, so nothing is
added up across shops: each line counts the shops that did better and gives the middle shop's
change. A change in money is a share of that shop's takings in the control run.
"""

import sys
from pathlib import Path

import polars as pl

RESULTS = ("result_at_cost_cents", "result_26w_cents", "result_13w_cents", "result_sold_up_cents")


def table(folder: Path, name: str) -> pl.DataFrame:
    stores = pl.read_parquet(folder / f"{name}_stores.parquet")
    score = pl.read_parquet(folder / f"{name}_score.parquet")
    keep = [c for c in score.columns if c not in stores.columns or c == "store_id"]
    return stores.join(score.select(keep), on="store_id")


def middle(values: pl.Series) -> float:
    return float(values.median()) if len(values) else float("nan")


def main(argv: list[str]) -> None:
    folder, prefix, control, *names = argv
    base = table(Path(folder), f"{prefix}_{control}")
    takings = base.select("store_id", pl.col("paid_cents").alias("base_paid"))
    print(f"{prefix}: {base.height} shops, control {control}")
    head = f"{'run':<16}{'units':>8}{'missed':>8}{'margin':>9}"
    for name in RESULTS:
        head += f"{name.removeprefix('result_').removesuffix('_cents'):>16}"
    print(head + f"{'closed':>8}{'below 0':>9}")
    for name in [control, *names]:
        run = table(Path(folder), f"{prefix}_{name}").join(takings, on="store_id")
        both = run.join(base, on="store_id", suffix="_c")
        units = middle(both["units"] / both["units_c"] - 1)
        missed = middle(1 - run["got_first"] / run["requests"])
        margin = (run["paid_cents"] - run["cost_of_sold_cents"]) / run["paid_cents"]
        line = f"{name:<16}{units:>+8.1%}{missed:>8.1%}{middle(margin):>9.1%}"
        for column in RESULTS:
            change = (both[column] - both[f"{column}_c"]) / both["base_paid"]
            better = int((change > 0).sum())
            line += f"{middle(change):>+9.1%} {better:>2}/{both.height:<3}"
        closed = int(run["closed_day"].is_not_null().sum())
        below = int((run["days_below_zero"] > 0).sum()) if "days_below_zero" in run.columns else -1
        print(line + f"{closed:>8}{below:>9}")


if __name__ == "__main__":
    main(sys.argv[1:])
