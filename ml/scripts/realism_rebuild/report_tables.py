"""The tables of the before-and-after report, as markdown, from the summaries of paired runs.

    uv run python scripts/realism_rebuild/report_tables.py SUMMARIES CONTROL NAMES PREFIX...

NAMES are runs with commas between them. One block for each, one row for each PREFIX (a seed). Every number is read as compare.py reads
it: the middle shop's change against the same shop in CONTROL, money as a share of that shop's
takings in CONTROL, and after it the shops that did better. A run that is not there is left out.
"""

import sys
from pathlib import Path

import polars as pl

VALUED = ("At cost", "26 weeks", "13 weeks", "Sold up")
RESULTS = ("result_at_cost_cents", "result_26w_cents", "result_13w_cents", "result_sold_up_cents")


def table(folder: Path, name: str) -> pl.DataFrame | None:
    if not (folder / f"{name}_stores.parquet").exists():
        return None
    stores = pl.read_parquet(folder / f"{name}_stores.parquet")
    score = pl.read_parquet(folder / f"{name}_score.parquet")
    keep = [c for c in score.columns if c not in stores.columns or c == "store_id"]
    return stores.join(score.select(keep), on="store_id")


def middle(values: pl.Series) -> float:
    return float(values.median())


def minus(value: float, digits: int = 1) -> str:
    """A change in percent with a real minus sign, as the report writes it."""
    text = f"{value * 100:+.{digits}f}%"
    return text.replace("-", "\u2212")


def row(folder: Path, prefix: str, control: str, name: str) -> str | None:
    base, run = table(folder, f"{prefix}_{control}"), table(folder, f"{prefix}_{name}")
    if base is None or run is None:
        return None
    both = run.join(base, on="store_id", suffix="_c")
    shops = both.height
    units = middle(both["units"] / both["units_c"] - 1)
    missed = middle(1 - run["got_first"].cast(pl.Float64) / run["requests"].cast(pl.Float64))
    cells = [prefix, minus(units), f"{missed * 100:.1f}%"]
    for column in RESULTS:
        change = (both[column] - both[f"{column}_c"]) / both["paid_cents_c"]
        cells.append(f"{minus(middle(change))}, {int((change > 0).sum())} of {shops}")
    cells.append(str(int(run["closed_day"].is_not_null().sum())))
    return "| " + " | ".join(cells) + " |"


def main(argv: list[str]) -> None:
    folder, control, names, *prefixes = argv
    for name in names.split(","):
        print(f"\n**{name}** against {control}\n")
        heads = ("Run", "Units", "First wishes missed", *VALUED, "Closed")
        print("| " + " | ".join(heads) + " |")
        print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
        for prefix in prefixes:
            line = row(Path(folder), prefix, control, name)
            if line is not None:
                print(line)


if __name__ == "__main__":
    main(sys.argv[1:])
