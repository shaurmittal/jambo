"""The bench for the first experiment: how many of each shoe will be wanted. From ml/:

    PYTHONPATH=src python -m arithmetic.bench RUN [RUN ...]

There is no trained method in here. Plain rules go in, and a later method has to enter the same
way and beat them. Nothing is written to disk but short-lived exports, which are deleted again.

What keeps a method honest:
- It is given exports, which have nothing hidden, and no run folder. Two exports from one seed
  stop the bench.
- It is called once for each shop and evening, with the rows that had reached the shop by then.
- It never sees a shop's or a run's name, and `style_id` only names the rows it answers for.
- The answers are read after every forecast of a shop is in.
"""

import sys
from collections.abc import Callable, Iterable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from datetime import date, timedelta
from math import comb
from multiprocessing import get_context
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory

import polars as pl

from arithmetic import answers
from arithmetic.check import agree
from arithmetic.shop import SHOE, Tables, load, seen, shoes, sizes
from jambo_ml.simulate.export import export_run, exports_that_share_a_seed

ROOT = Path("data/synthetic_v1")
TABLES = ("stores", "store_days", "catalog", "sales", "snapshots", "adjustments")
# The first 90 days of a run are a shop finding its feet. Half a year later a rule has a season.
EVENINGS = range(180, 720, 60)
HORIZONS = (28, 91, 182)
ID = ["shop", "evening", *SHOE]

# A method gets the tables, the evening and the days ahead. It answers with one row for each shoe
# on sale: SHOE, `expected`, and the ends `low` and `high` of a range that should hold 8 of 10.
Method = Callable[[Tables, date, int], pl.DataFrame]


# ---- plain rules, which are what a model has to beat


def _range(rows: pl.DataFrame) -> pl.DataFrame:
    """The range that pure chance leaves around an average. Real demand swings more."""
    x = pl.col("expected")
    side = 1.28 * (x + 0.25).sqrt()
    low, high = (x - side).clip(lower_bound=0).floor(), (x + side).ceil()
    return rows.select(*SHOE, "expected", low=low, high=high)


def nothing(known: Tables, evening: date, days: int) -> pl.DataFrame:
    return _range(shoes(known, evening, {}).with_columns(expected=pl.lit(0.0)))


def last_four_weeks(known: Tables, evening: date, days: int) -> pl.DataFrame:
    rows = shoes(known, evening, {"recent": (-28, 0)})
    return _range(rows.with_columns(expected=pl.col("recent") * days / _on_sale(evening, 28)))


def last_quarter(known: Tables, evening: date, days: int) -> pl.DataFrame:
    rows = shoes(known, evening, {"recent": (-91, 0)})
    return _range(rows.with_columns(expected=pl.col("recent") * days / _on_sale(evening, 91)))


def _on_sale(evening: date, most: int) -> pl.Expr:
    """Days of the window on which the shoe was on sale, at least a week."""
    days = (pl.lit(evening) - pl.col("launch_day")).dt.total_days() + 1
    return days.clip(7, most)


def half_and_half(known: Tables, evening: date, days: int) -> pl.DataFrame:
    """Half the last days, half the same days of last year, where there was a last year."""
    a_year_ago = evening - timedelta(364)
    old = known["store_days"]["day"].min() <= a_year_ago
    rows = shoes(known, evening, {"recent": (-91, 0), "then": (-364, -364 + days)})
    recent = pl.col("recent") * days / _on_sale(evening, 91)
    there = (pl.col("launch_day") <= a_year_ago) & pl.lit(old)
    x = pl.when(there).then((recent + pl.col("then")) / 2).otherwise(recent)
    return _range(rows.with_columns(expected=x))


def while_in_stock(known: Tables, evening: date, days: int) -> pl.DataFrame:
    """The last quarter again, by size, over the days on which the record had the size.

    A size that is gone sells nothing, and that says nothing about who asked for it. A size needs
    two weeks on the shelf to be read that way.
    """
    first = evening - timedelta(91)
    there = known["snapshots"].filter(pl.col("day") > first, pl.col("recorded_units") > 0)
    there = there.group_by("variant_id").agg(there=pl.len())
    sold = known["sales"].filter(pl.col("day") > first)
    sold = sold.group_by("variant_id").agg(sold=pl.col("units").sum())
    rows = sizes(known).filter(pl.col("launch_day") <= evening)
    rows = rows.join(there, on="variant_id", how="left").join(sold, on="variant_id", how="left")
    rows = rows.with_columns(pl.col("there", "sold").fill_null(0))
    # Everything that was sold on the last day of a size was on the shelf that morning.
    shelf = pl.max_horizontal("there", pl.min_horizontal(pl.lit(14), _on_sale(evening, 91)))
    pace = (pl.col("sold") / shelf).sum() * days
    return _range(rows.group_by(SHOE, maintain_order=True).agg(expected=pace))


RULES: Mapping[str, Method] = {
    "nothing": nothing,
    "last four weeks": last_four_weeks,
    "last quarter": last_quarter,
    "half and half": half_and_half,
    "while in stock": while_in_stock,
}


# ---- the bench


@dataclass(frozen=True)
class Job:
    shop: int  # a number of our own: neither the store's nor the run's name
    export: Path
    run: Path
    store: str
    methods: Mapping[str, Method]
    diagnose: bool = False  # what the plain rules would do if a shop heard every wish


def forecasts(job: Job) -> pl.DataFrame:
    """Every method's answer for every evening of one shop, from its export alone."""
    return _forecasts(job, load(job.export, job.store, TABLES))


def _forecasts(job: Job, everything: Tables) -> pl.DataFrame:
    days = everything["store_days"]["day"]
    first, last = days.min(), days.max()
    out = []
    for number in EVENINGS:
        evening = first + timedelta(number)
        if evening + timedelta(min(HORIZONS)) > last:
            break
        known = seen(everything, evening)
        about = shoes(known, evening, {}).select(
            *SHOE, "stock", age=(pl.lit(evening) - pl.col("launch_day")).dt.total_days()
        )
        for ahead in HORIZONS:
            if evening + timedelta(ahead) > last:
                continue
            for name, method in job.methods.items():
                said = method(known, evening, ahead).select(*SHOE, "expected", "low", "high")
                rows = about.join(said, on=SHOE, how="left", validate="1:1")
                if rows["expected"].null_count() or (rows["expected"] < 0).any():
                    raise ValueError(f"{name} left a shoe out, or expects less than nothing")
                out.append(
                    rows.with_columns(
                        pl.col("expected", "low", "high").cast(pl.Float64),
                        method=pl.lit(name),
                        ahead=pl.lit(ahead),
                        evening=pl.lit(number),
                        day=pl.lit(evening),
                        shop=pl.lit(job.shop),
                    )
                )
    return pl.concat(out) if out else pl.DataFrame()


def told_everything(shop: Tables, asked: pl.DataFrame) -> Tables:
    """A DIAGNOSIS, and never a method: the shop's tables with every wish in place of its sales."""
    noon = pl.col("day").cast(pl.Datetime("us", "UTC")) + pl.duration(hours=20)
    wishes = asked.select("variant_id", "day", units=pl.lit(1), available_at=noon)
    return {**shop, "sales": wishes}


def scored(job: Job) -> pl.DataFrame:
    """The forecasts of one shop, with what was really wanted. The answers come last."""
    said = forecasts(job)
    if said.is_empty():
        return said
    catalog = load(job.export, job.store, ("catalog",))["catalog"]
    asked = answers.wishes(job.run, job.store, catalog)
    if job.diagnose:
        shop = told_everything(load(job.export, job.store, TABLES), asked)
        rules = {f"(told every wish) {k}": RULES[k] for k in ("last quarter", "half and half")}
        said = pl.concat([said, _forecasts(replace(job, methods=rules), shop)])
    truth = [
        answers.wanted(asked, day, 0, ahead).with_columns(day=pl.lit(day), ahead=pl.lit(ahead))
        for day, ahead in said.select("day", "ahead").unique().iter_rows()
    ]
    rows = said.join(pl.concat(truth), on=["day", "ahead", *SHOE], how="left")
    return rows.with_columns(pl.col("wanted").fill_null(0).cast(pl.Int64)).drop("day")


def run_bench(
    runs: Sequence[Path], methods: Mapping[str, Method] = RULES, *, diagnose: bool = False
) -> pl.DataFrame:
    """One row for each method, shop, evening, days ahead and shoe."""
    spawn = get_context("spawn")
    with TemporaryDirectory() as place, ProcessPoolExecutor(4, mp_context=spawn) as pool:
        goals = [Path(place) / f"part-{i}" for i in range(len(runs))]
        exports = list(pool.map(export_run, runs, goals))
        if exports_that_share_a_seed(exports):
            raise ValueError("two of these runs were made from one seed")
        jobs = [
            (export, run, store)
            for export, run in zip(exports, runs, strict=True)
            for store in sorted(
                pl.read_parquet(export / "observed/synthetic_observed_stores.parquet")["store_id"]
            )
        ]
        jobs = [Job(n, *job, methods, diagnose) for n, job in enumerate(jobs)]
        parts = [p for p in pool.map(scored, jobs) if not p.is_empty()]
    return pl.concat(parts)


def miss(rows: pl.DataFrame) -> float:
    """Pairs off for each pair wanted. Guessing nothing misses by 1."""
    return (rows["expected"] - rows["wanted"]).abs().sum() / max(1, rows["wanted"].sum())


def chance(rows: pl.DataFrame) -> float:
    """What a method would still miss by, if it knew how much each shoe is liked to the last digit.

    Toss a coin for each wish and count heads and tails. Were the wishes of a shoe independent,
    the two would differ by about as much as the wishes differ from their true average. So this is
    chance alone. Real wishes come in bursts, so nobody can quite get down to it.
    """
    count = rows.filter(pl.col("wanted") > 0)["wanted"].value_counts()
    off = sum(n * w * comb(w - 1, (w - 1) // 2) / 2 ** (w - 1) for w, n in count.iter_rows())
    return off / max(1, rows["wanted"].sum())


def table(rows: pl.DataFrame) -> pl.DataFrame:
    out = []
    for (ahead, name), part in rows.group_by("ahead", "method", maintain_order=True):
        by_shop = [p for p in part.partition_by("shop") if p["wanted"].sum() >= 20]
        ranks = [agree(p, "expected", "wanted") for p in by_shop]
        inside = (part["wanted"] >= part["low"]) & (part["wanted"] <= part["high"])
        out.append(
            {
                "ahead": ahead,
                "method": name,
                "miss": miss(part),
                "middle_shop": median([miss(p) for p in by_shop] or [miss(part)]),
                "bias": part["expected"].sum() / part["wanted"].sum() - 1,
                "agreement": median([x for x in ranks if x is not None] or [0.0]),
                "in_range": inside.mean(),
                "in_range_wanted": inside.filter(part["wanted"] > 0).mean(),
            }
        )
    return pl.DataFrame(out).sort("ahead", "miss")


def against(
    rows: pl.DataFrame, method: str, rule: str, draws: int = 1000
) -> tuple[float, float, float, int, int]:
    """Of 100 pairs that the rule misses, how many fewer the method does, in the middle shop.

    With the range of that middle in 90 of 100 draws of shops, and how many shops it is better in
    and how many there are. Whole shops are drawn, because one shop's shoes are not independent.
    """
    keys = [k for k in rows.columns if k in (*ID, "ahead")]
    a, b = (
        rows.filter(pl.col("method") == m)
        .with_columns(off=(pl.col("expected") - pl.col("wanted")).abs())
        .sort(keys)
        for m in (method, rule)
    )
    if not a.select(keys).equals(b.select(keys)):
        raise ValueError("the two did not answer for the same shoes")
    both = a.select("shop", mine="off").with_columns(its=b["off"]).group_by("shop").sum()
    gain = both.filter(pl.col("its") > 0).select(100 * (1 - pl.col("mine") / pl.col("its")))
    gains = sorted(gain.to_series().to_list())
    dice = Random(1)
    middles = sorted(median(dice.choices(gains, k=len(gains))) for _ in range(draws))
    low, high = middles[int(0.05 * draws)], middles[int(0.95 * draws) - 1]
    return median(gains), low, high, sum(g > 0 for g in gains), len(gains)


def goes_on(
    rows: pl.DataFrame, method: str, rules: Sequence[str] = tuple(RULES), least: float = 10
) -> dict[int, bool]:
    """READINESS.md's test for experiment 1, by days ahead. It was written before any model.

    Against EVERY plain rule the method misses a tenth less in the middle shop, and in each year
    by itself it is better for sure (in 95 of 100 draws of shops). Better in one year only is the
    slide of this world and no skill.
    """
    out = {}
    for ahead in rows["ahead"].unique().sort():
        part = rows.filter(pl.col("ahead") == ahead)
        years = [part.filter(pl.col("evening") < 364), part.filter(pl.col("evening") >= 364)]
        out[ahead] = all(
            against(part, method, rule)[0] >= least
            and all(against(y, method, rule)[1] > 0 for y in years)
            for rule in rules
        )
    return out


def groups(rows: pl.DataFrame) -> Iterable[tuple[str, pl.DataFrame]]:
    """Where a method may win for the wrong reason."""
    yield "evenings of the first year", rows.filter(pl.col("evening") < 364)
    yield "evenings of the second year", rows.filter(pl.col("evening") >= 364)
    yield "shoes on sale under 13 weeks", rows.filter(pl.col("age") < 91)
    yield "shoes that are out of stock", rows.filter(pl.col("stock") == 0)


def show(title: str, frame: pl.DataFrame) -> None:
    print(f"\n**{title}**\n\n| {' | '.join(frame.columns)} |\n|{' --- |' * frame.width}")
    for row in frame.iter_rows():
        print("| " + " | ".join(f"{x:.2f}" if isinstance(x, float) else str(x) for x in row) + " |")


def main(names: list[str]) -> None:
    rows = run_bench([ROOT / n for n in names], diagnose=True)
    print(f"{rows['shop'].n_unique()} shops, {rows.select(ID).n_unique():,} times a shoe")
    show("All", table(rows))
    one = rows.filter(pl.col("method") == "nothing")
    for name, part in [("all", one), *groups(one)]:
        by = [f"{h} days {chance(part.filter(pl.col('ahead') == h)):.2f}" for h in HORIZONS]
        print(f"Chance alone misses by, {name}: {', '.join(by)}")
    for name, part in groups(rows):
        show(name, table(part).select("ahead", "method", "miss", "bias", "agreement"))
    for ahead in HORIZONS:
        part = rows.filter(pl.col("ahead") == ahead)
        for m in ("half and half", "while in stock"):
            x, low, high, better, shops = against(part, m, "last quarter")
            print(
                f"{ahead} days, {m} against the last quarter: {x:+.1f} of 100 fewer pairs off "
                f"({low:+.1f} to {high:+.1f}), better in {better} of {shops}"
            )


if __name__ == "__main__":
    main(sys.argv[1:])
