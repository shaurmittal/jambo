"""Why a shoe is dead and why a bill went late (3.5 and 5.5): how often, and can a shop tell?

    PYTHONPATH=src python -m arithmetic.reasons RUN [RUN ...]

Rules by hand only. Nothing is fitted.
"""

import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import timedelta
from multiprocessing import get_context
from statistics import median

import polars as pl
from jambo_ml.simulate.world.pays_first import pays_first

from arithmetic import answers, cash, rate
from arithmetic.check import ROOT, TABLES, score
from arithmetic.shop import SHOE, load, seen, shoes

EVENINGS = (365, 450, 540)


def guess(ahead: str) -> pl.Expr:
    """What a shop would say from its own sales. It has to say something, so it has no doubt."""
    x = pl.col(ahead)
    return (
        pl.when(pl.max_horizontal("before", "then") < 2)
        .then(pl.lit("never wanted"))
        .when(x < pl.col("then") / 2)
        .then(pl.lit("faded"))
        .when(x < pl.col("before") / 2)
        .then(pl.lit("season over"))
        .otherwise(pl.lit("too many"))
    )


def one_shop(job: tuple[str, str]) -> tuple[pl.DataFrame, pl.DataFrame, pl.DataFrame]:
    name, store = job
    run = ROOT / name
    shop = load(run, store, TABLES)
    first, last = shop["store_days"]["day"].min(), shop["store_days"]["day"].max()
    pays = pays_first(rate.scenarios(run)[store][0], store)
    late = answers.why_late(run, store, shop, pays.looks_ahead_days if pays else None)
    asked = answers.wishes(run, store, shop["catalog"])
    rates = rate.shop_rates(job)
    dead, money = [], []
    for n in EVENINGS:
        day = first + timedelta(n)
        if day + timedelta(182) > last:
            break
        known = seen(shop, day)
        # What the shop sees: its sales. It knows nothing of the next 26 weeks, so it takes last
        # year's for them, and half of that once a shoe sells under half of a year ago.
        sold = {"before": (-182, 0), "then": (-364, -182), "older": (-364, 0), "now": (-91, 0)}
        rows = shoes(known, day, sold | {"now_then": (-364, -273), "was": (-455, -364)})
        rows = rows.filter(pl.col("stock") > 0, pl.col("launch_day") <= day - timedelta(364))
        real = answers.why_left(rows, asked, day).rename({"why": "counted"})
        real = rate.why_dead(real, rates, day)
        real = real.select(*SHOE, "why", "by", "counted", "left")
        fading = pl.col("now") < pl.col("was") / 2
        rows = rows.with_columns(
            ahead=pl.when(fading).then(pl.col("then") / 2 - 0.1).otherwise(pl.col("then"))
        )
        rows = rows.with_columns(said=guess("ahead")).join(real, on=SHOE)
        dead.append(
            rows.select(
                *SHOE, "cost_cents", "why", "by", "counted", "said", "left", evening=pl.lit(n)
            )
        )
    for n in range(182, 700, 60):
        day = first + timedelta(n)
        if day + timedelta(74) > last:
            break
        known = seen(shop, day)
        weeks = cash.weeks_in_the_bank(known, day)
        if weeks is None:
            continue
        soon = late.filter(
            pl.col("due_day") > day,
            pl.col("due_day") <= day + timedelta(60),
            pl.col("days_late") > 7,
        )
        now = cash.overdue(known, day)
        money.append(
            {
                "few": -weeks,
                "any": soon.height > 0,
                "short": soon["why"].is_in(["no money", "kept back"]).any(),
                "no_money": (soon["why"] == "no money").any(),
                "kept_back": (soon["why"] == "kept back").any(),
                "no_time": (soon["why"] == "no time").any(),
                "overdue": now.height,
                "could_pay": now["can_pay_now"].sum(),
            }
        )
    who = pl.lit(f"{name}/{store}").alias("shop")
    return (
        late.select("why", "days_late", "cents", who),
        pl.concat(dead).with_columns(who) if dead else pl.DataFrame(),
        pl.DataFrame(money).with_columns(who) if money else pl.DataFrame(),
    )


def main(names: list[str]) -> None:
    jobs = []
    for name in names:
        ids = pl.read_parquet(ROOT / name / "observed/synthetic_observed_stores.parquet")
        jobs += [(name, s) for s in ids["store_id"].unique().sort()]
    with ProcessPoolExecutor(4, mp_context=get_context("spawn")) as pool:
        done = list(pool.map(one_shop, jobs))
    late, dead, money = (pl.concat([d[i] for d in done if d[i].height]) for i in range(3))
    print("Goods bills that went late, by why")
    days = pl.col("days_late")
    by = late.group_by("why").agg(
        bills=pl.len(),
        shops=pl.col("shop").n_unique(),
        middle_days=days.median(),
        over_a_week=(days > 7).sum(),
        over_a_month=(days > 30).sum(),
    )
    print(by.sort("bills", descending=True).rows(named=True))
    print(f"\n{money.height} evenings. A bill goes over a week late in the next 60 days:")
    for truth in ("any", "short", "no_money", "kept_back", "no_time"):
        parts = [score(p, "few", truth) for p in money.partition_by("shop")]
        inside = [x for x in parts if x is not None]
        whole = money.with_columns(pl.col(truth).cast(pl.Int64))
        print(
            f"{truth}: {100 * whole[truth].mean():.0f} of 100, by weeks in the bank "
            f"{score(money, 'few', truth):.2f}, inside {len(inside)} shops "
            f"{median(inside) if inside else None}"
        )
    print(f"Overdue bills {money['overdue'].sum()}, could be paid {money['could_pay'].sum()}")
    print(f"\n{dead.height} dead shoes of {dead['shop'].n_unique()} shops, by why")
    by = dead.group_by("why").agg(
        shoes=pl.len(),
        dollars=(pl.col("left") * pl.col("cost_cents")).sum() / 100,
        right=(pl.col("said") == pl.col("why")).mean(),
    )
    print(by.sort("shoes", descending=True).rows(named=True))
    print("the shop's own guess right:", round((dead["said"] == dead["why"]).mean(), 2))
    most = dead["why"].value_counts()["count"].max()
    print("always the commonest reason:", round(most / dead.height, 2))
    clear = dead.filter(pl.col("counted") != "too few to say")
    print("the key from counted wishes, where it says something, agrees:", end=" ")
    print(round((clear["counted"] == clear["why"]).mean(), 2), "of", clear.height)
    faded = dead.filter(pl.col("why") == "faded")
    print("faded by:", faded.group_by("by").len().sort("len", descending=True).rows())
    print(dead.group_by("why", "said").len().sort("why", "len").rows())


if __name__ == "__main__":
    main(sys.argv[1:])
