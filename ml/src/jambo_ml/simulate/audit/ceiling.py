"""How good could a forecast be that knows how the shoppers were made?

It is told everything the simulator decided about a store before the forecast is made: how many
people come, its busy season, its sizes, how each style ages, and the trend and the taste for cheap
or dear goods of that day. What it is not told is every later throw of the dice: weather, shocks,
closed days, later trends and tastes, how busy each day turns out. For those it uses the average.

No forecast can be expected to do better than this on what shoppers wanted. So the distance from a
simple rule to this one is all that a trained model can win. THIS READS THE HIDDEN SETTINGS. It is
a yardstick and never a method.

Left out, so the real limit is a little lower: which offers will run. An offer moves shoppers
from one item to another, and in most stores a little.
"""

from dataclasses import fields, replace
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import polars as pl

from jambo_ml.simulate.assembly import WorldDemand, WorldOptions, world_store
from jambo_ml.simulate.storage.parquet import read_manifest
from jambo_ml.simulate.world.environment import Conditions
from jambo_ml.simulate.world.lifecycle import market, product_lifecycle, trend_factor
from jambo_ml.simulate.world.scenarios import conditions
from jambo_ml.simulate.world.traffic import traffic_day

# What the world draws from (world/lifecycle.py and world/scenarios.py), for taking averages.
TRENDS = (1.0, 1.0, 1.0, 0.2, 5.0, 5.0)
GROUPS = 8
PRICE_MOODS = (0.0, 0.0, -0.5, 0.6, 1.0)
OPEN = 1 - 0.008
SHOCKS = 1 + 0.025 * ((0.1 + 2.0 + 6.0) / 3 - 1)
TREND_DAYS, MOOD_DAYS = 14, 91


def store_settings(run_dir: Path) -> list[WorldDemand]:
    """The shoppers of every store of a run, made again from its manifest."""
    manifest = read_manifest(run_dir)
    known = {field.name for field in fields(WorldOptions)}
    stores = []
    for scenario in manifest["scenario"]["stores"]:
        source = scenario["source"]
        options = WorldOptions(**{k: v for k, v in source["options"].items() if k in known})
        first = date.fromisoformat(str(scenario["first_day"]))
        made = world_store(source["seed"], source["index"], first, scenario["days"], options)
        stores.append(made.demand)
    return stores


def expected_requests(shoppers: WorldDemand, first: date, days: int, cutoff: date) -> pl.DataFrame:
    """First choices expected per style and colour on each of these days, as of the cut-off."""
    if shoppers.rules is None or shoppers.products is None:
        raise ValueError("This needs a run with rules per store (the settings for training data)")
    seed, store, options = shoppers.seed, shoppers.store, shoppers.options
    if options.demand_habits or options.drawn_spells or options.store_calendar:
        # The averages above are those of stores without habits or a calendar of their own, and of
        # trends on the fixed grid.
        raise ValueError(
            "The yardstick does not know demand_habits, drawn_spells or store_calendar yet"
        )
    if options.core_styles:
        raise ValueError("The yardstick knows no seasons of styles, and this run has core_styles")
    if options.shopper_types:
        raise ValueError("The yardstick knows one kind of shopper, and this run has shopper_types")
    if options.baskets:
        raise ValueError("The yardstick takes a request for a person, and this run has baskets")
    if options.supplier_stock:
        raise ValueError("The yardstick does not know stopped shoes, and this run has some")
    if options.rescues:
        raise ValueError("The yardstick does not know owners who win people back (rescues)")
    items = sorted({(v.style_id, v.color) for v in shoppers.rows})
    of = {item: [v for v in shoppers.rows if (v.style_id, v.color) == item] for item in items}
    lead = [of[item][0] for item in items]
    sizes = np.array(store.size_weights) / sum(store.size_weights)
    carried = np.array(
        [[any(v.size_index == s for v in of[item]) for s in range(len(sizes))] for item in items]
    ).astype(float)
    price = np.array([v.price_cents / 10000 for v in lead])
    ageing = [
        product_lifecycle(seed, store.store_id, *item, shoppers.products.mix) for item in items
    ]
    trends = options.trends and shoppers.products.trends
    # A trend lifts one group of styles. Which group a style is in, seen by lifting each in turn.
    now = market(seed, store.timezone, cutoff, trends=trends)
    groups = [
        np.array(
            [trend_factor(seed, v, replace(now, trend_group=g, trend_factor=2.0)) for v in lead]
        )
        == 2.0
        for g in range(GROUPS)
    ]

    def shares(base: np.ndarray, group: int, factor: float, mood: float) -> np.ndarray:
        """Each item's part of the store's requests. Shoppers pick a size first, then a style."""
        weight = (base * np.where(groups[group], factor, 1.0) * price**-mood)[:, None] * carried
        total = weight.sum(axis=0)
        return (weight / np.where(total > 0, total, 1.0) * sizes).sum(axis=1)

    steady = replace(shoppers.rules, counts="poisson")
    rows = []
    for day in (first + timedelta(days=n) for n in range(days)):
        holiday = conditions(seed, store, day).holiday_factor if options.conditions else 1.0
        visits = sum(
            traffic_day(
                seed,
                store,
                day,
                steady,
                Conditions(holiday_factor=holiday),
                seasonal=options.seasonal,
                hourly=options.hourly,
            ).expected_visits
        )
        if options.conditions:
            visits *= OPEN * SHOCKS
        base = np.array([a.weight(v.launch, day) for a, v in zip(ageing, lead, strict=True)])
        same_trend = day.toordinal() // TREND_DAYS == cutoff.toordinal() // TREND_DAYS
        same_mood = day.toordinal() // MOOD_DAYS == cutoff.toordinal() // MOOD_DAYS
        if not trends:
            pushes = [(0, 1.0)]
        elif same_trend:
            pushes = [(now.trend_group, now.trend_factor)]
        else:
            pushes = [(g, f) for g in range(GROUPS) for f in TRENDS]
        moods = (now.price_pressure,) if same_mood else PRICE_MOODS
        share = np.mean([shares(base, g, f, m) for g, f in pushes for m in moods], axis=0)
        wanted = visits * shoppers.policy.conversion * share
        rows += [
            (f"{store.store_id}|{style}|{color}", day, float(units))
            for (style, color), units in zip(items, wanted, strict=True)
        ]
    kinds = {"series_id": pl.String, "date": pl.Date, "y_hat": pl.Float64}
    return pl.DataFrame(rows, schema=kinds, orient="row")


class KnowsTheShoppers:
    """The yardstick, in the shape of a forecasting method so that it is scored the same way."""

    def __init__(self, run_dir: Path) -> None:
        self.name = "knows all but later dice"
        self.settings: dict[str, object] = {"reads": "the hidden settings of the run"}
        self._stores = store_settings(run_dir)

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        first, last = future["date"].min(), future["date"].max()
        days = (last - first).days + 1
        known = pl.concat(expected_requests(store, first, days, first) for store in self._stores)
        return future.select("series_id", "date").join(known, on=["series_id", "date"], how="left")
