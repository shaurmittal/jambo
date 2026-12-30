"""How much of a four-week miss is luck, on runs with every setting on?

    uv run python -m jambo_ml.simulate.audit.luck --run <a run's name or folder>

ceiling.py works out by itself what shoppers will want, so it has to be taught every new habit, and
refuses the ones it was not taught. This asks the simulator's own demand instead, so it knows
every habit that the demand has. Two forecasts come out of it, for the units shoppers ask for first:

- knows every day: told all that shaped each day, also weather, shocks and how busy it was. Only
  the last throw is left out: who walks in and what each one picks. What it misses is pure luck,
  and no method can be expected to do better.
- knows the morning: told how the shoppers were made, the trend and the mood that hold today, the
  discounts of today, how many people the store has lost for good or for now, and its own good and
  bad stretches. Later weather, shocks, closed
  days, trends, moods and discounts are averages. Nothing trained can be expected to do better.

BOTH READ THE HIDDEN SETTINGS. They are yardsticks and never methods.
"""

import argparse
import sys
from bisect import bisect_right
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import date, timedelta
from math import exp, log
from multiprocessing import get_context
from pathlib import Path
from tempfile import TemporaryDirectory

import polars as pl

from jambo_ml.experiments.synthetic_baselines import find_run, load_run, morning_of
from jambo_ml.simulate.assembly import WorldDemand, WorldFits, _calendar, _conditions
from jambo_ml.simulate.audit.ceiling import store_settings
from jambo_ml.simulate.audit.habits import size_forecasts
from jambo_ml.simulate.audit.tables import Export, Truth, first_wishes
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.truth import daily_true_demand
from jambo_ml.simulate.world.choice import prepare_kinds
from jambo_ml.simulate.world.environment import Conditions
from jambo_ml.simulate.world.lasting_loss import share_that_comes
from jambo_ml.simulate.world.lifecycle import Market, market
from jambo_ml.simulate.world.lost_shoppers import after_a_day, first_memory, lost_shoppers
from jambo_ml.simulate.world.shopper_types import KINDS, USUAL
from jambo_ml.simulate.world.traffic import traffic_day

FUTURES = 12  # how many other futures the later trends and moods are averaged over
METHODS = ("own", "curve", "morning", "day")
Discounts = Callable[[date], Mapping[str, int]]
Chance = Callable[[date], float]  # that a visitor stays at home on a day


def _visits(shoppers: WorldDemand, day: date, conditions: Conditions, *, steady: bool) -> float:
    rules = replace(shoppers.rules, counts="poisson") if steady else shoppers.rules
    effects = {"seasonal": shoppers.options.seasonal, "hourly": shoppers.options.hourly}
    return sum(
        traffic_day(
            shoppers.seed, shoppers.store, day, rules, conditions, **effects
        ).expected_visits
    )


def _state(shoppers: WorldDemand, day: date, *, seed: object = None) -> Market:
    return market(
        shoppers.seed if seed is None else seed,
        shoppers.store.timezone,
        day,
        trends=shoppers.options.trends and shoppers.products.trends,
        drawn_spells=shoppers.options.drawn_spells,
    )


def _chances(
    shoppers: WorldDemand, day: date, state: Market, discounts: Mapping[str, int]
) -> dict[str, float]:
    """The chance that one visitor asks for each variant first."""
    types = shoppers.types
    kinds = {USUAL: 1.0} if types is None else dict(zip(KINDS, types.shares, strict=True))
    offers = prepare_kinds(
        shoppers.seed,
        shoppers.store,
        day,
        shoppers.rows,
        {USUAL: shoppers.policy} if types is None else types.policies(shoppers.policy),
        discounts=discounts or None,
        state=state,
        price_replay=shoppers.options.price_replay,
        products=shoppers.products,
        habits=shoppers.habits,
        opening=shoppers.opening,
        # The calendar says when a season is, so a forecast made on a morning knows it as well.
        wishes=None if shoppers.seasons is None else shoppers.seasons.wishes(day),
    )
    chances: dict[str, float] = {}
    for kind, offer in offers.items():
        share = kinds[kind] / sum(offer.sizes) / sum(kinds.values())
        for size, menu in zip(offer.sizes, offer.menus, strict=True):
            before = 0.0
            for variant, upto in zip(menu.ids, menu.cumulative, strict=True):
                part = share * size * menu.conversion * (upto - before) / menu.cumulative[-1]
                chances[variant] = chances.get(variant, 0.0) + part
                before = upto
    return chances if shoppers.fits is None else _in_the_size_asked_for(shoppers.fits, chances)


def _in_the_size_asked_for(how: WorldFits, chances: Mapping[str, float]) -> dict[str, float]:
    """Some styles run small or large, and part of their shoppers ask for the size beside."""
    asked = dict(chances)
    for variant, chance in chances.items():
        fit, sizes = how.fits[variant], how.beside[variant]
        other = sizes.above if fit.larger else sizes.below
        if other is not None:
            moves = chance * fit.needs * how.rule.find_out
            asked[variant] -= moves
            asked[other] = asked.get(other, 0.0) + moves
    return asked


def _check(shoppers: WorldDemand, at_home: Chance | None) -> None:
    if shoppers.rules is None or shoppers.products is None:
        raise ValueError("This needs a run with rules per store (the settings for training data)")
    if shoppers.options.lost_shoppers and at_home is None:
        # Who stays at home goes by who was let down before, and that is not in the demand.
        raise ValueError("With lost_shoppers this has to be told how many stay at home")
    if shoppers.options.patient_shoppers:
        # Who goes home to wait, and who is back, goes by the prices so far. This knows neither.
        raise ValueError("The yardstick does not know who waits for a markdown (patient_shoppers)")
    if shoppers.options.baskets:
        # Whether a second wish is asked goes by the shelf, and two wishes come and go together.
        raise ValueError("This takes a request for a person, and this run has baskets")
    if shoppers.options.exchanges:
        # Who brings a pair back and asks for another size goes by what was sold to them.
        raise ValueError("The yardstick does not know who asks for another size (exchanges)")
    if shoppers.options.supplier_stock:
        raise ValueError("The yardstick does not know that a stopped shoe fades (supplier_stock)")
    if shoppers.options.rescues:
        # Who comes goes by what the owner did to win people back, and that is not in the demand.
        raise ValueError("The yardstick does not know what an owner in trouble tries (rescues)")


def _day(shoppers: WorldDemand, day: date, *, loss_as_of: date) -> Conditions:
    """What is special about a day, with a lasting loss as far as it had got on loss_as_of."""
    comes = share_that_comes(shoppers.loss, loss_as_of)
    now = _conditions(shoppers.seed, shoppers.store, day, shoppers.options)
    return replace(now, calendar_factor=now.calendar_factor * comes)


def knows_every_day(
    shoppers: WorldDemand,
    days: Sequence[date],
    discounts: Discounts,
    at_home: Chance | None = None,
) -> dict[str, float]:
    """First choices expected over these days, given everything that shaped each of them."""
    _check(shoppers, at_home)
    wanted: dict[str, float] = {}
    for day in days:
        now = _day(shoppers, day, loss_as_of=day)
        visits = _visits(shoppers, day, now, steady=False)
        visits *= 1 - at_home(day) if at_home else 1
        if visits:
            chances = _chances(shoppers, day, _state(shoppers, day), discounts(day))
            for variant, chance in chances.items():
                wanted[variant] = wanted.get(variant, 0.0) + visits * chance
    return wanted


def _usual_luck(shoppers: WorldDemand) -> float:
    """What closed days and shocks do to the visits of an average day."""
    if not shoppers.options.conditions:
        return 1.0
    habits = shoppers.habits
    least, most = habits.shock_least, habits.shock_most
    if least is None or most is None:
        shock = (0.1 + 2.0 + 6.0) / 3
    else:
        shock = least if least == most else (most - least) / log(most / least)
    return (1 - habits.closed_chance) * (1 + habits.shock_chance * (shock - 1))


def knows_the_morning(
    shoppers: WorldDemand,
    days: Sequence[date],
    discounts: Mapping[str, int],
    at_home: Chance | None = None,
) -> dict[str, float]:
    """First choices expected over these days, as of the morning of the first one.

    A lasting loss is taken as it is this morning, and so is the part that stays at home.
    """
    _check(shoppers, at_home)
    stay = at_home(days[0]) if at_home else 0.0
    today, luck = _state(shoppers, days[0]), _usual_luck(shoppers)
    calendar = _calendar(shoppers.seed, shoppers.store, shoppers.options)
    same = True  # until the trend or the mood of today is over
    wanted: dict[str, float] = {}
    for day in days:
        now = _day(shoppers, day, loss_as_of=days[0])
        # A store may also be shut by chance that day, and nobody knows that yet.
        shut = calendar.closes(shoppers.store.currency, day)
        usual = replace(now, closed=shut, weather_factor=1.0, shock_factor=1.0)
        visits = _visits(shoppers, day, usual, steady=True) * luck * (1 - stay)
        same = same and _state(shoppers, day) == today
        if not visits:
            continue
        states = (
            [today] if same else [_state(shoppers, day, seed=f"other-{n}") for n in range(FUTURES)]
        )
        for state in states:
            for variant, chance in _chances(shoppers, day, state, discounts).items():
                wanted[variant] = wanted.get(variant, 0.0) + visits * chance / len(states)
    return wanted


# --- Against what shoppers asked for ---


def _posted(export: Export, store_id: str) -> Discounts:
    """The discount of every variant on a day, by the prices that the store has posted."""
    posted: dict[str, tuple[list[date], list[int]]] = {}
    changes = export.table("price_changes").filter(pl.col("store_id") == store_id).sort("at")
    for variant, day, bps in changes.select("variant_id", "day", "discount_bps").iter_rows():
        days, sizes = posted.setdefault(variant, ([], []))
        days.append(day)
        sizes.append(bps)

    def on(day: date) -> dict[str, int]:
        found = {}
        for variant, (days, sizes) in posted.items():
            place = bisect_right(days, day)
            if place and sizes[place - 1]:
                found[variant] = sizes[place - 1]
        return found

    return on


def who_stays_at_home(shoppers: WorldDemand, truth: Truth) -> Chance | None:
    """The chance on each day, worked out again from who had left with nothing until then.

    The store's shoppers remember each person once, also one who comes again for what was gone or
    who wanted two things.
    """
    if not shoppers.options.lost_shoppers:
        return None
    here = pl.col("store_id") == shoppers.store.store_id
    zone = shoppers.store.timezone
    came = (
        first_wishes(truth.table("outcomes").filter(here))
        .group_by(day=pl.col("at").dt.convert_time_zone(zone).dt.date())
        .agg(
            asked=pl.len().cast(pl.Int64),
            let_down=pl.col("nothing").sum().cast(pl.Int64),
        )
    )
    days = (
        truth.table("traffic")
        .filter(here)
        .select("day")
        .join(
            truth.table("stayed_home").filter(here).select("day", stayed="requests"),
            on="day",
            how="left",
        )
        .join(came, on="day", how="left")
        .fill_null(0)
        .select("day", "asked", "stayed", "let_down")
        .sort("day")
    )
    rule = lost_shoppers(shoppers.seed, shoppers.store.store_id)
    memory = first_memory(rule, shoppers.store.weekly_visits * shoppers.policy.conversion)
    chances = {}
    for day, asked, stayed, disappointed in days.rows():
        chances[day] = rule.strength * memory.share
        memory = after_a_day(
            rule, memory, asked=asked, disappointed=disappointed, stayed_away=stayed
        )
    last = rule.strength * memory.share
    return lambda day: chances.get(day, last)


def _one_store(
    work: tuple[WorldDemand, Path, Path, list[tuple[date, int]]],
) -> list[tuple[date, str, float, float]]:
    shoppers, run_dir, folder, folds = work
    on = _posted(Export(folder), shoppers.store.store_id)
    at_home = who_stays_at_home(shoppers, Truth(run_dir))
    rows = []
    for cutoff, horizon in folds:
        days = [cutoff + timedelta(days=n) for n in range(horizon)]
        every = knows_every_day(shoppers, days, on, at_home)
        morning = knows_the_morning(shoppers, days, on(cutoff), at_home)
        rows += [(cutoff, v, morning.get(v, 0.0), every.get(v, 0.0)) for v in every | morning]
    return rows


def guesses(run_dir: Path, *, jobs: int = 4) -> pl.DataFrame:
    """Per cut-off and size: both simple rules, both yardsticks, and what was asked for."""
    stores = store_settings(run_dir)
    with TemporaryDirectory(prefix="luck-") as folder:
        place = export_run(run_dir, Path(folder) / "whole")
        run = load_run(place, "style_color")
        folds = [(fold.cutoff, fold.horizon) for fold in run.folds]
        work = [(shoppers, run_dir, place, folds) for shoppers in stores]
        # Fresh processes: a copy of one that has used Polars can wait for itself for ever.
        with ProcessPoolExecutor(jobs, mp_context=get_context("spawn")) as pool:
            told = [row for rows in pool.map(_one_store, work) for row in rows]
        yardsticks = pl.DataFrame(
            told,
            schema={
                "cutoff": pl.Date,
                "variant_id": pl.String,
                "morning": pl.Float64,
                "day": pl.Float64,
            },
            orient="row",
        )
        export = Export(place)
        items = export.table("catalog").select("store_id", "variant_id", "size", "launch_day")
        wanted = daily_true_demand(run_dir, level="variant").select(
            "date",
            variant_id=pl.col("series_id").str.split("|").list.last(),
            wanted="first_choice_requests",
        )
        parts = []
        for cutoff, horizon in folds:
            window = pl.col("date").is_between(cutoff, cutoff + timedelta(days=horizon - 1))
            here = run.data.filter(window).select("store_id").unique()
            known = export.table("sales").filter(pl.col("available_at") < morning_of(place, cutoff))
            parts.append(
                size_forecasts(known, items, cutoff)
                .join(items.select("store_id", "variant_id"), on="variant_id")
                .join(here, on="store_id", how="semi")
                .join(
                    wanted.filter(window).group_by("variant_id").agg(pl.col("wanted").sum()),
                    on="variant_id",
                )
                .with_columns(cutoff=pl.lit(cutoff))
            )
    return pl.concat(parts).join(yardsticks, on=["cutoff", "variant_id"], how="left").fill_null(0)


def middle_counts(expected: Sequence[float]) -> list[int]:
    """The middle count of a Poisson draw with each of these averages.

    A miss is smallest in total when every guess is the middle outcome, and not the average one. A
    size that sells once in five months is best guessed at 0.
    """
    middles = []
    for average in expected:
        if average > 500:  # the middle is then a third of a unit below the average
            middles.append(round(average - 1 / 3))
            continue
        count, chance = 0, exp(-average)
        below = chance
        while below < 0.5:
            count += 1
            chance *= average / count
            below += chance
        middles.append(count)
    return middles


def miss(made: pl.DataFrame, keys: Sequence[str]) -> dict[str, float]:
    """All the misses of four-week totals, as a share of all the units, for every method."""
    totals = made.group_by(keys).agg(pl.col("wanted", *METHODS).sum())
    totals = totals.with_columns(
        pl.Series(name, middle_counts(totals[name].to_list())) for name in ("morning", "day")
    )
    units = totals["wanted"].sum()
    return {m: (totals[m] - totals["wanted"]).abs().sum() / units for m in METHODS}


def levels(made: pl.DataFrame) -> dict[str, dict[str, float]]:
    made = made.with_columns(colour=pl.col("variant_id").str.replace(r"/[^/]*$", ""))
    return {
        "a size": miss(made, ["cutoff", "variant_id"]),
        "a style in a colour": miss(made, ["cutoff", "colour"]),
        "a whole store": miss(made, ["cutoff", "store_id"]),
    }


def as_table(made: pl.DataFrame) -> str:
    lines = [
        "| Four-week miss of | Its own last 28 days | One size curve | Knows the morning "
        "| Knows every day: pure luck |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, found in levels(made).items():
        lines.append(f"| {name} | " + " | ".join(f"{found[m]:.1%}" for m in METHODS) + " |")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="How much of a four-week miss is luck.")
    parser.add_argument("--run", required=True, help="the run, with its hidden folder")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--out", type=Path, help="keep the numbers of every size here")
    given = parser.parse_args(argv)
    try:
        made = guesses(find_run(given.run), jobs=given.jobs)
        if given.out:
            made.write_parquet(given.out)
        print(as_table(made))
    except ValueError as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
