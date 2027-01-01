"""How wanted each shoe really was, day by day, as the simulator had it. Only for scoring.

    PYTHONPATH=src python -m arithmetic.rate RUN [RUN ...]     # does it fit what people asked for?

Counted wishes are few for a slow shoe and jump about by luck. The rate behind them does not. It
hangs on the seed, the shop and the date alone, so it is worked out again here from the manifest,
with the code of the run's own commit. Nothing is switched on or changed for it.

It is the rate at the shop's own tags with nothing off. What a markdown adds to a shoe or takes from
the others is not in it, nor who comes again. Who stays at home after bad visits is taken off, by
the day, from the hidden rows.
"""

import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from multiprocessing import get_context
from pathlib import Path

import polars as pl

from arithmetic import answers
from arithmetic.shop import SHOE, load
from jambo_ml.simulate.assembly import WorldDemand, world_store
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.world.shopper_types import KINDS

EVERY = 5  # days between two looks, so that every weekday has its turn
ROOT = Path("data/synthetic_v1")


def scenarios(run: Path, **changes: object) -> dict[str, tuple]:
    """What world_store needs to make each shop of a run again. changes: as the run was made."""
    # Here, because only the joined code has the first of the two.
    from jambo_ml.simulate.audit.dice import REBUILT
    from jambo_ml.simulate.audit.paired import options_with

    told = json.loads((run / "manifest.json").read_text())
    options = options_with([f"{k}={json.dumps(v)}" for k, v in changes.items()], REBUILT)
    found = {}
    for shop in told["scenario"]["stores"]:
        first = date.fromisoformat(shop["first_day"])
        place = shop["source"].get("shop_limits", {}).get("place", shop["source"]["index"])
        found[shop["store_id"]] = (told["seed"], place, first, shop["days"], options)
    return found


def rates(scenario: StoreScenario, every: int = EVERY) -> pl.DataFrame:
    """For every shoe and every few days: how many a day want it, and what that is made of.

    rate = people * crowd * own, up to what the chance to buy is capped at. people: who come in.
    crowd: how much room the other shoes leave it. own: how wanted it is itself.
    """
    demand = scenario.demand
    if not isinstance(demand, WorldDemand):
        raise TypeError("only for shops that the world made")
    shoe = {row.variant_id: (row.style_id, row.color) for row in demand.rows}
    rows = []
    for day in business_days(scenario.store, scenario.first_day, scenario.days)[::every]:
        shut = day.day in scenario.closed_days
        people = 0.0 if shut else sum(demand._traffic(day))
        offers = demand._offers(day.day, {})
        kinds = [(1.0, offers)]
        if demand.types is not None:
            whole = sum(demand.types.shares)
            kinds = [
                (share / whole, offers.offers[kind])
                for share, kind in zip(demand.types.shares, KINDS, strict=True)
                if share
            ]
        wanted, own = defaultdict(float), defaultdict(float)
        for share, one in kinds:
            sizes = sum(one.sizes)
            for size, menu in zip(one.sizes, one.menus, strict=True):
                if not menu.ids:
                    continue
                part = share * size / sizes
                for variant, score in menu.wanted():
                    wanted[shoe[variant]] += part * menu.conversion * score / menu.cumulative[-1]
                    own[shoe[variant]] += part * score
        rows += [
            (day.day, *item, people * chance, people, own[item]) for item, chance in wanted.items()
        ]
    return pl.DataFrame(rows, schema=["day", *SHOE, "rate", "people", "own"], orient="row")


def shop_rates(job: tuple[str, str]) -> pl.DataFrame:
    """The rates of one shop of a run, kept beside the run's own files once worked out."""
    name, store = job
    kept = Path("data/rates") / name / f"{store}.parquet"
    if not kept.exists():
        scenario = world_store(*scenarios(ROOT / name)[store])
        if scenario.store.store_id != store:
            raise ValueError(f"made {scenario.store.store_id} and not {store}")
        kept.parent.mkdir(parents=True, exist_ok=True)
        rates(scenario).write_parquet(kept)
    came = pl.col("came").fill_null(1.0)
    rows = pl.read_parquet(kept).join(who_came(ROOT / name, store), on="day", how="left")
    return rows.with_columns(pl.col("rate") * came, pl.col("people") * came)


def who_came(run: Path, store: str) -> pl.DataFrame:
    """Of those who would have come each day, the share that did not stay at home."""
    hidden = load(run, store, ("traffic", "stayed_home"), "hidden")
    days = hidden["traffic"].group_by("day").agg(pl.col("visits").sum())
    if "stayed_home" not in hidden:
        return days.select("day", came=pl.lit(1.0))
    home = hidden["stayed_home"].group_by("day").agg(home=pl.col("visits").sum())
    days = days.join(home, on="day", how="left").with_columns(pl.col("home").fill_null(0))
    return days.select(
        "day", came=(pl.col("visits") / (pl.col("visits") + pl.col("home"))).fill_nan(1.0)
    )


def expected(known: pl.DataFrame, evening: date, first: int, last: int) -> pl.DataFrame:
    """How many would ask for each shoe from first to last days after the evening, by the rate."""
    start, end = evening + timedelta(first), evening + timedelta(last)
    part = known.filter(pl.col("day") > start, pl.col("day") <= end)
    days = max(part["day"].n_unique(), 1)
    return part.group_by(SHOE).agg(
        expected=pl.col("rate").sum() * (last - first) / days,
        people=pl.col("people").sum() / days,
        own=pl.col("own").sum() / days,
    )


def why_dead(dead: pl.DataFrame, known: pl.DataFrame, evening: date) -> pl.DataFrame:
    """3.5: for shoes of which over half was left after 26 weeks (`stock`), why, by the rate.

    `never wanted`: under two wishes to be expected in the best of the two half-years before.
    `bad luck`: half the stock was to be expected, and fewer came.
    `faded`: under half of the same 26 weeks of last year. `by` says what fell most: how wanted the
    shoe is itself (age, a newer one), the room that the others leave it, or the people who come.
    `season over`: as last year, and under half of the 26 weeks before. It comes back.
    `too many`: wanted as before, and there are more pairs than that.

    Only for shoes that were on sale a year ago: half a last year makes a fade look like a season.
    """
    rows = dead
    for name, first, last in (("then", -364, -182), ("before", -182, 0), ("ahead", 0, 182)):
        got = expected(known, evening, first, last)
        got = got.rename({c: f"{name}_{c}" for c in ("expected", "people", "own")})
        rows = rows.join(got, on=SHOE, how="left", maintain_order="left")
    rows = rows.with_columns(pl.col("^(then|before|ahead)_.*$").fill_null(0.0))
    then, before, ahead = (pl.col(f"{n}_expected") for n in ("then", "before", "ahead"))
    why = (
        pl.when(pl.max_horizontal(then, before) < 2)
        .then(pl.lit("never wanted"))
        .when(ahead >= pl.col("stock") / 2)
        .then(pl.lit("bad luck"))
        .when(ahead < then / 2)
        .then(pl.lit("faded"))
        .when(ahead < before / 2)
        .then(pl.lit("season over"))
        .otherwise(pl.lit("too many"))
    )
    fell = {c: pl.col(f"ahead_{c}") / pl.col(f"then_{c}") for c in ("expected", "people", "own")}
    parts = {
        "itself": fell["own"],
        "crowded": fell["expected"] / fell["people"] / fell["own"],
        "people": fell["people"],
    }
    least = pl.min_horizontal(*parts.values())
    by = pl.coalesce(pl.when(part == least).then(pl.lit(name)) for name, part in parts.items())
    rows = rows.with_columns(why=why)
    return rows.with_columns(by=pl.when(pl.col("why") == "faded").then(by))


def compare(job: tuple[str, str]) -> pl.DataFrame:
    """Wishes counted in 26 weeks beside those the rate expects."""
    name, store = job
    shop = load(ROOT / name, store, ("catalog", "store_days"))
    asked = answers.wishes(ROOT / name, store, shop["catalog"])
    first, last = shop["store_days"]["day"].min(), shop["store_days"]["day"].max()
    known, out = shop_rates(job), []
    for n in (181, 363, 545):
        day = first + timedelta(n)
        if day + timedelta(182) <= last:
            got = expected(known, day, 0, 182).join(
                answers.wanted(asked, day, 0, 182), on=SHOE, how="left"
            )
            out.append(
                got.with_columns(pl.col("wanted").fill_null(0), shop=pl.lit(f"{name}/{store}"))
            )
    return pl.concat(out) if out else pl.DataFrame()


def jobs_of(names: list[str]) -> list[tuple[str, str]]:
    return [(name, store) for name in names for store in scenarios(ROOT / name)]


def main(names: list[str]) -> None:
    with ProcessPoolExecutor(2, mp_context=get_context("spawn")) as pool:
        rows = pl.concat([r for r in pool.map(compare, jobs_of(names)) if r.height])
    print(rows["shop"].n_unique(), "shops,", rows.height, "shoes and half-years")
    groups = pl.col("expected").log(3).floor().clip(0, 4)
    print(
        rows.group_by(group=groups)
        .agg(pl.len(), pl.col("expected").sum(), pl.col("wanted").sum())
        .with_columns(ratio=pl.col("wanted") / pl.col("expected"))
        .sort("expected")
    )
    shops = rows.group_by("shop").agg(pl.col("wanted").sum() / pl.col("expected").sum())
    print(shops["wanted"].describe())


if __name__ == "__main__":
    main(sys.argv[1:])
