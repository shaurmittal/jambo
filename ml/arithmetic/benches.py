"""The bars for experiments 2, 4 and 5 of READINESS.md: wrong records, money and deliveries.

    PYTHONPATH=src python -m arithmetic.benches RUN [RUN ...]

As in bench.py no method in here is trained, each one gets an export's rows as they stood on the
evening, and the truth is read afterwards. A later method enters through the same door.
"""

import sys
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from functools import partial
from multiprocessing import get_context
from pathlib import Path
from random import Random
from statistics import median
from tempfile import TemporaryDirectory

import polars as pl

from arithmetic import answers, cash, suppliers
from arithmetic.check import ROOT, score
from arithmetic.shop import Tables, between, load, on_record, seen, sizes
from jambo_ml.simulate.export import export_run, exports_that_share_a_seed

TABLES = (
    "stores store_days catalog sales snapshots adjustments purchase_orders receipts postings cash"
).split()
Work = Callable[[Path, Path, str], pl.DataFrame]  # an export, its run for the answers, a store


def _one(work: Work, job: tuple[int, Path, Path, str]) -> pl.DataFrame:
    number, export, run, store = job
    rows = work(export, run, store)
    return rows if rows.is_empty() else rows.with_columns(shop=pl.lit(number))


def over_shops(runs: Sequence[Path], works: Sequence[Work]) -> list[pl.DataFrame]:
    """Each kind of work on every shop of these runs. The runs are exported once for all of them."""
    spawn = get_context("spawn")
    with TemporaryDirectory() as place, ProcessPoolExecutor(4, mp_context=spawn) as pool:
        goals = [Path(place) / f"part-{i}" for i in range(len(runs))]
        exports = list(pool.map(export_run, runs, goals))
        if exports_that_share_a_seed(exports):
            raise ValueError("two of these runs were made from one seed")
        jobs = []
        for export, run in zip(exports, runs, strict=True):
            ids = pl.read_parquet(export / "observed/synthetic_observed_stores.parquet")
            jobs += [(len(jobs) + i, export, run, s) for i, s in enumerate(ids["store_id"].sort())]
        done = [pool.map(partial(_one, work), jobs) for work in works]
        return [pl.concat([p for p in parts if not p.is_empty()]) for parts in done]


def shorts(export: Path, run: Path, store: str) -> pl.DataFrame:
    """Will a line be missing from this box? The truth is who really ended each line.

    Boxes of lines that nobody refused or called off. Chances by hand: the more lines, the more
    can be missing; and by the brand's own share of short lines, pulled to the shop's by 50 lines.
    """
    shop = load(export, store, TABLES)
    given = load(run, store, ("supplier_answers",))  # an answer key here, which exports leave out
    real = answers.why_missing(run, store, shop | given)
    real = shop["receipts"].select("delivery_id", "order_id").join(real, on="delivery_id")
    real = real.group_by("order_id").agg(pl.col("why").unique())
    lines = (
        shop["purchase_orders"]
        .join(real, on="order_id", how="left")
        .with_columns(
            out=pl.col("why").list.contains("short").not_() & pl.col("why").is_not_null(),
            short=pl.col("why").list.contains("short").fill_null(False),
        )
    )
    first, last = shop["store_days"]["day"].min(), shop["store_days"]["day"].max()
    ends = last - timedelta(14)
    lines = lines.filter(~pl.col("out").fill_null(False), pl.col("promised_day") <= ends)
    boxes = lines.group_by("supplier_id", "day", "promised_day").agg(
        pl.len().alias("lines"), short=pl.col("short").any()
    )
    boxes = boxes.filter(pl.col("day") >= first + timedelta(180)).sort("day", "supplier_id")
    out = []
    for (day,), tonight in boxes.group_by("day", maintain_order=True):
        known = seen(shop, day)
        why = suppliers.why_missing(known).filter(pl.col("why") == "short")
        came = known["receipts"].filter(pl.col("received_units") > 0).select("order_id").unique()
        past = known["purchase_orders"].select("order_id", "supplier_id").unique()
        past = past.with_columns(short=pl.col("order_id").is_in(why["order_id"].to_list()))
        past = past.filter(pl.col("short") | pl.col("order_id").is_in(came["order_id"].to_list()))
        usual = past["short"].mean() or 0.0
        mine = past.group_by("supplier_id").agg(k=pl.col("short").sum(), n=pl.len())
        both = tonight.join(mine, on="supplier_id", how="left", maintain_order="left")
        both = both.with_columns(pl.col("k", "n").fill_null(0))
        own = (pl.col("k") + 50 * usual) / (pl.col("n") + 50)
        rules = {
            "the shop's share": pl.lit(usual),
            "and the number of lines": 1 - (1 - pl.lit(usual)) ** pl.col("lines"),
            "and the brand's share": 1 - (1 - own) ** pl.col("lines"),
        }
        for name, chance in rules.items():
            out.append(both.select(pl.lit(name).alias("method"), "short", chance=chance))
    rows = pl.concat(out) if out else pl.DataFrame()
    return rows if rows.is_empty() else rows.rename({"short": "late"})


def middle_of_shops(gains: Sequence[float], draws: int = 1000) -> str:
    """The middle shop, and where that middle lands in 90 of 100 draws of shops."""
    dice, gains = Random(1), sorted(gains)
    m = sorted(median(dice.choices(gains, k=len(gains))) for _ in range(draws))
    low, high = m[int(0.05 * draws)], m[int(0.95 * draws) - 1]
    return f"{median(gains):.2f} ({low:.2f} to {high:.2f})"


# ---- 2. wrong records: whom to count tonight, twenty at a time

Lister = Callable[[Tables, date], pl.DataFrame]  # variant_id and `first`, the highest first


def _counted(known: Tables, evening: date) -> pl.DataFrame:
    """Each size on record with its cost, its last count and what moved since."""
    counts = known["adjustments"].group_by("variant_id").agg(counted=pl.col("day").max())
    rows = on_record(known, evening).join(
        sizes(known).select("variant_id", "cost_cents", "launch_day"), on="variant_id"
    )
    rows = rows.join(counts, on="variant_id", how="left")
    came = known["receipts"].filter(pl.col("received_units") > 0)
    moves = pl.concat([x.select("variant_id", "day") for x in (known["sales"], came)])
    moves = moves.join(counts, on="variant_id", how="left")
    moves = moves.filter(pl.col("counted").is_null() | (pl.col("day") > pl.col("counted")))
    moved = moves.group_by("variant_id").agg(moves=pl.len())
    rows = rows.join(moved, on="variant_id", how="left")
    opened = known["store_days"]["day"].min()
    since = pl.coalesce("counted", pl.max_horizontal("launch_day", pl.lit(opened)))
    return rows.with_columns(
        pl.col("moves").fill_null(0).cast(pl.Int64),
        days=(pl.lit(evening) - since).dt.total_days().clip(lower_bound=0),
        units=pl.col("recorded_units").clip(lower_bound=0),
    )


def by(expression: pl.Expr) -> Lister:
    return partial(_by, expression)


def _by(expression: pl.Expr, known: Tables, evening: date) -> pl.DataFrame:
    return _counted(known, evening).select("variant_id", first=expression)


COST = pl.col("cost_cents")
LISTS: Mapping[str, Lister] = {
    "units times cost": by(pl.col("units") * COST),
    "movements times cost": by(pl.col("moves") * COST),
    "movements, units and cost": by((pl.col("moves") * (pl.col("units") + 1)).sqrt() * COST),
    "longest not counted": by(pl.col("days")),
    "chance": by(pl.col("variant_id").hash(7)),
}


def records(export: Path, run: Path, store: str, lists: Mapping[str, Lister]) -> pl.DataFrame:
    shop = load(export, store, TABLES)
    days = shop["store_days"]["day"]
    out = []
    for n in range(180, 720, 60):
        day = days.min() + timedelta(n)
        if day > days.max():
            break
        known = seen(shop, day)
        said = {name: f(known, day) for name, f in lists.items()}
        truth = answers.wrong_records(run, store, shop, day)
        off = pl.col("gap").abs() * pl.col("cost_cents")
        truth = truth.join(sizes(shop).select("variant_id", "cost_cents"), on="variant_id")
        truth = truth.with_columns(off=off)
        best = truth.sort("off", descending=True).head(20)["off"].sum()
        for name, first in said.items():
            top = first.sort(["first", "variant_id"], descending=[True, False]).head(20)
            hit = truth.join(top, on="variant_id", how="semi")
            row = {"evening": n, "method": name, "wrong": truth["off"].sum(), "best": best}
            found = (hit["gap"] != 0).sum()
            out.append(row | {"caught": hit["off"].sum(), "found": found})
    return pl.DataFrame(out)


def say_records(rows: pl.DataFrame) -> None:
    print("| Twenty counts an evening, by | Wrong dollars caught, of 100 | Second year | Wrong ones of 20 | Middle shop |\n| --- | ---: | ---: | ---: | --- |")  # fmt: skip  # noqa: E501
    for (name,), part in rows.group_by("method", maintain_order=True):
        late = part.filter(pl.col("evening") >= 364)
        shops = part.group_by("shop").agg(pl.col("caught", "wrong").sum())
        shares = [100 * c / w for _, c, w in shops.iter_rows() if w]
        x, y = (100 * p["caught"].sum() / p["wrong"].sum() for p in (part, late))
        print(f"| {name} | {x:.1f} | {y:.1f} | {part['found'].mean():.1f} | {middle_of_shops(shares)} |")  # fmt: skip  # noqa: E501
    one = rows.filter(pl.col("method") == rows["method"][0])
    print(f"The best possible list: {100 * one['best'].sum() / one['wrong'].sum():.1f}")


# ---- 4. money: what comes in, and the bank

Teller = Callable[[Tables, date, int], float]  # cents that come in over the next days


def takings(known: Tables, evening: date, first: int, last: int) -> float:
    rows = between(known["postings"], evening, first, last)
    return float(rows.filter(pl.col("kind") == "sale")["cents"].sum())


def as_before(known: Tables, evening: date, days: int) -> float:
    return takings(known, evening, -days, 0)


def as_last_year(known: Tables, evening: date, days: int) -> float:
    return takings(known, evening, -364, -364 + days) or as_before(known, evening, days)


def last_year_and_the_trend(known: Tables, evening: date, days: int) -> float:
    """Last year's same days, times what the last 13 weeks are of the same weeks a year ago."""
    then = takings(known, evening, -455, -364)
    old = known["store_days"]["day"].min() <= evening - timedelta(455)
    if not old or not then:
        return as_before(known, evening, days)
    return as_last_year(known, evening, days) * takings(known, evening, -91, 0) / then


def half_of_each(known: Tables, evening: date, days: int) -> float:
    return (as_before(known, evening, days) + last_year_and_the_trend(known, evening, days)) / 2


TELLERS: Mapping[str, Teller] = {
    "as the same days before": as_before,
    "as last year": as_last_year,
    "last year and the trend": last_year_and_the_trend,
    "half before, half last year and trend": half_of_each,
}


def money(export: Path, run: Path, store: str, tellers: Mapping[str, Teller]) -> pl.DataFrame:
    shop = load(export, store, TABLES)
    days = shop["store_days"]["day"]
    out = []
    for n in range(180, 720, 30):
        day = days.min() + timedelta(n)
        for ahead in (30, 60):
            if day + timedelta(ahead) > days.max():
                continue
            known = seen(shop, day)
            real = takings(shop, day, 0, ahead)
            if real <= 0:
                continue
            row = {"evening": n, "ahead": ahead}
            for name, f in tellers.items():
                miss = abs(f(known, day, ahead) - real) / real
                out.append(row | {"what": "takings", "method": name, "miss": miss})
            end = cash.bank(shop, day + timedelta(ahead))
            free = cash.free_for_stock(known, day, 0, ahead)
            spent = free.refunds + free.bills + free.other + free.owner + free.on_the_way
            now = {"as today": float(free.bank), "added up": free.bank + free.takings - spent}
            for name, x in now.items():
                out.append(row | {"what": "bank", "method": name, "miss": abs(x - end) / real})
    return pl.DataFrame(out)


def say_money(rows: pl.DataFrame) -> None:
    print("| | Days | Rule | Middle miss, all | With 15 months behind it | Middle shop |\n| --- | ---: | --- | ---: | ---: | --- |")  # fmt: skip  # noqa: E501
    for (what, ahead, name), part in rows.group_by("what", "ahead", "method", maintain_order=True):
        late = part.filter(pl.col("evening") >= 455)["miss"].median()
        shops = part.group_by("shop").agg(pl.col("miss").median())["miss"].to_list()
        print(f"| {what} | {ahead} | {name} | {part['miss'].median():.2f} | {late:.2f} | {middle_of_shops(shops)} |")  # fmt: skip  # noqa: E501


# ---- 5. deliveries: will this box be late, on the evening of its order

Judge = Callable[[Tables, date, pl.DataFrame], pl.Series]  # a chance for each box of tonight


def brand_share(pull: float, known: Tables, evening: date, tonight: pl.DataFrame) -> pl.Series:
    """The brand's own share of late boxes, pulled to the shop's as if by so many more boxes."""
    done = suppliers.boxes(known).filter(pl.col("day") < evening)
    done = done.with_columns(
        days=(pl.col("came").fill_null(evening) - pl.col("promised_day")).dt.total_days()
    ).filter(pl.col("came").is_not_null() | (pl.col("days") > suppliers.GRACE))
    late = pl.col("days") > suppliers.GRACE
    usual = done.select(late.mean()).item()
    usual = 0.15 if usual is None else usual
    mine = done.group_by("supplier_id").agg(late=late.sum(), n=pl.len())
    both = tonight.join(mine, on="supplier_id", how="left", maintain_order="left")
    both = both.with_columns(pl.col("late", "n").fill_null(0))
    return both.select(x=(pl.col("late") + pull * usual) / (pl.col("n") + pull))["x"]


def the_shops_own(known: Tables, evening: date, tonight: pl.DataFrame) -> pl.Series:
    """One chance for every brand: what was late in this shop up to now."""
    return brand_share(1e9, known, evening, tonight)


JUDGES: Mapping[str, Judge] = {
    "the shop's share": the_shops_own,
    "the brand's share, pulled by 10": partial(brand_share, 10),
    "the brand's share, pulled by 3": partial(brand_share, 3),
}


def deliveries(export: Path, run: Path, store: str, judges: Mapping[str, Judge]) -> pl.DataFrame:
    shop = load(export, store, TABLES)
    plans = load(run, store, ("delivery_plans",), "hidden")["delivery_plans"]
    came = plans.filter(pl.col("units_to_receive") > 0).group_by("order_id")
    came = came.agg(arrives=pl.col("arrives_day").min())
    lines = shop["purchase_orders"].join(came, on="order_id")
    real = lines.group_by("supplier_id", "day", "promised_day").agg(
        days=(pl.col("arrives") - pl.col("promised_day")).dt.total_days().median()
    )
    start = shop["store_days"]["day"].min() + timedelta(180)
    real = real.filter(pl.col("day") >= start).sort("day", "supplier_id", "promised_day")
    out = []
    for (day,), tonight in real.group_by("day", maintain_order=True):
        known = seen(shop, day)
        tonight = tonight.with_columns(late=pl.col("days") > suppliers.GRACE)
        asked = tonight.select("supplier_id", "day", "promised_day")
        for name, judge in judges.items():
            said = judge(known, day, asked).alias("chance")
            out.append(tonight.select("late").with_columns(said, method=pl.lit(name)))
    return pl.concat(out) if out else pl.DataFrame()


def say_boxes(rows: pl.DataFrame) -> None:
    print(f"It happens to {100 * rows['late'].mean():.0f} of 100 boxes.\n")
    print("| Rule | Score, all | Score inside the middle shop | Squared miss, of 100 |\n| --- | ---: | --- | ---: |")  # fmt: skip  # noqa: E501
    for (name,), part in rows.group_by("method", maintain_order=True):
        inside = [score(p, "chance", "late") for p in part.partition_by("shop")]
        inside = [x for x in inside if x is not None]
        off = ((part["chance"] - part["late"].cast(pl.Float64)) ** 2).mean()
        print(f"| {name} | {score(part, 'chance', 'late'):.2f} | {middle_of_shops(inside)} | {100 * off:.2f} |")  # fmt: skip  # noqa: E501


KINDS = {
    "records": (partial(records, lists=LISTS), say_records),
    "money": (partial(money, tellers=TELLERS), say_money),
    "late boxes": (partial(deliveries, judges=JUDGES), say_boxes),
    "boxes with a line missing": (shorts, say_boxes),
}


def main(names: list[str]) -> None:
    done = over_shops([ROOT / n for n in names], [work for work, _ in KINDS.values()])
    for (kind, (_, say)), rows in zip(KINDS.items(), done, strict=True):
        print(f"\n**{kind}**, {rows['shop'].n_unique()} shops\n")
        say(rows)


if __name__ == "__main__":
    main(sys.argv[1:])
