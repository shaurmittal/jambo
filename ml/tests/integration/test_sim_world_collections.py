"""New styles through the year, with collections.

Without it every style of a store is on sale by day 60 of a run and stays for good. With it each
store has a habit of its own: how often a year a collection comes in, and how much of the range it
renews (world/collections.py). A style is listed in the store's records from the day the store
hears of it. Until then nothing in the records and nothing the owner does may show that it is
coming.
"""

import json
from collections.abc import Mapping
from dataclasses import asdict, fields, replace
from datetime import date, datetime, timedelta
from functools import cache
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.backtest.run import run_backtest
from jambo_ml.experiments.synthetic_baselines import load_run
from jambo_ml.models.baselines import MovingAverage28
from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.clock import local_day
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED, export_fingerprint, export_run
from jambo_ml.simulate.generate import (
    Settings,
    default_run_id,
    main,
    make_dataset,
    parse,
)
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.observed import CatalogRow, ObservedLog
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_manifest, run_fingerprint, run_to_disk
from jambo_ml.simulate.truth import daily_true_demand
from jambo_ml.simulate.weekly import daily_sales_table
from jambo_ml.simulate.world.choice import prepare
from jambo_ml.simulate.world.collections import (
    CollectionRule,
    collection_rule,
    collections_in_run,
)

SEED = 42
MONDAY = date(2026, 1, 5)
A_DAY = timedelta(days=1)
A_MOMENT = timedelta(microseconds=1)
DAYS = 140  # to May 24

OFF = WorldOptions()
ON = WorldOptions(collections=True)
# The settings proposed for training data (docs/data-card-synthetic-v1.md).
PROPOSED = WorldOptions(
    price_replay=True,
    store_product_rules=True,
    store_operation_rules=True,
    store_traffic_rules=True,
    cartons=True,
    supplier_bills=True,
    store_range=True,
    low_traffic_floor=True,
    cash_for_range=True,
    flexible_launch=True,
    partial_refills=True,
    sold_is_established=True,
    flat_weekends_27=True,
)
ALL = replace(PROPOSED, collections=True)
SIMPLE_RULE = replace(ON, buying_rule="last_month")

# With seed 42: store 0 never renews its range. Store 3 has a collection on April 14 that it hears
# of on February 22, and store 22 one on April 2 (heard of on February 12) and one on July 2 (May
# 14). Store 4 has one on April 6 and knew of it before the run. Store 93 has one on April 24, and
# is closed on February 25, the day it would hear of it. It also hears of one of June 23.
NEVER, SMALL, BUSY, KNEW, SHUT = 0, 3, 22, 4, 93


@cache
def lived(index: int, options: WorldOptions = ON, days: int = DAYS) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def resolved(index: int, options: WorldOptions, days: int = DAYS) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, days, options).source["resolved"]


def added(result: RunResult) -> dict[str, CatalogRow]:
    """The rows of the styles that came after the opening range, by variant."""
    (store,) = result.manifest.scenario["stores"]
    opening = store["source"]["resolved"]["styles"]
    return {
        row.variant_id: row
        for row in result.observed.catalog
        if int(row.style_id.removeprefix("style-")) >= opening
    }


def about(result: RunResult) -> list[tuple[str, object]]:
    """Every observed row that names a variant, with its table."""
    return [
        (table.name, row)
        for table in fields(ObservedLog)
        for row in getattr(result.observed, table.name)
        if hasattr(row, "variant_id")
    ]


# --- Switched off, and for a store that never renews ---


def test_it_is_off_unless_asked_for_and_the_manifest_then_says_nothing_about_it() -> None:
    assert OFF.collections is False
    assert "collections" not in resolved(BUSY, OFF)
    assert all(v.announced_day is None for v in world_store(SEED, BUSY, MONDAY, 1).variants)


def test_a_store_that_never_renews_lives_the_same_year() -> None:
    assert resolved(NEVER, ON)["collections"]["rule"]["a_year"] == 0
    on, off = lived(NEVER, ON), lived(NEVER, OFF)
    assert (on.observed, on.hidden) == (off.observed, off.hidden)


# --- What the store got ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with the proposed settings"])
def test_the_manifest_says_what_the_store_drew_and_what_came(options: WorldOptions) -> None:
    came = 0
    for index in range(30):
        says = resolved(index, options, 365)
        without = resolved(index, replace(options, collections=False), 365)
        # The number of styles is still that of the opening range, which others read.
        assert says["styles"] == without["styles"]
        rule = collection_rule(SEED, f"store-{index}")
        made = collections_in_run(SEED, f"store-{index}", rule, says["styles"], MONDAY, 365)
        assert says["collections"] == {
            "rule": asdict(rule),
            "arrival_days": [c.day.isoformat() for c in made],
            "styles_added": sum(c.styles for c in made),
        }
        assert json.loads(json.dumps(says)) == says
        styles = {v.style_id for v in world_store(SEED, index, MONDAY, 365, options).variants}
        assert len(styles) == says["styles"] + says["collections"]["styles_added"]
        came += says["collections"]["styles_added"]
    assert came > 50


def test_the_money_and_the_packs_are_worked_out_from_the_opening_range_alone() -> None:
    names = ("opening_cash_cents", "opening_cash_floor_cents", "opening_pack_limit")
    added_styles = 0
    for index in range(24):
        for options in (PROPOSED, replace(PROPOSED, cash_for_range=False)):
            on = resolved(index, replace(options, collections=True), 365)
            off = resolved(index, options, 365)
            assert [on.get(name) for name in names] == [off.get(name) for name in names]
            added_styles += on["collections"]["styles_added"]
    assert added_styles > 0


def test_the_opening_range_is_the_one_the_store_has_without_it() -> None:
    for index in (SMALL, BUSY, KNEW):
        off, on = (world_store(SEED, index, MONDAY, DAYS, o) for o in (OFF, ON))
        assert on.variants[: len(off.variants)] == off.variants
        later = {v.variant_id for v in on.variants[len(off.variants) :]}
        assert later
        assert all(on.opening_units[variant_id] == 0 for variant_id in later)
        assert {v: n for v, n in on.opening_units.items() if v not in later} == off.opening_units


# --- When the records mention it ---


@pytest.mark.parametrize("index", [SMALL, BUSY, SHUT])
@pytest.mark.parametrize("options", [ON, ALL, SIMPLE_RULE], ids=["alone", "proposed", "simple"])
def test_no_record_mentions_an_item_before_the_store_has_heard_of_it(
    index: int, options: WorldOptions
) -> None:
    result = lived(index, options)
    new = added(result)
    heard = {v: row for v, row in new.items() if row.available_at > result.observed.stores[0].at}
    assert heard
    seen = set()
    for table, row in about(result):
        if row.variant_id in heard and table != "catalog":
            assert row.available_at >= heard[row.variant_id].available_at
            assert row.sequence > heard[row.variant_id].sequence
            seen.add(table)
    # Otherwise this could pass on a store that never bought anything new.
    assert {"purchase_orders", "receipts", "sales", "snapshots"} <= seen
    assert "opening_stock" not in seen


def test_an_item_is_listed_at_the_opening_of_the_day_the_store_hears_of_it() -> None:
    result = lived(SMALL)
    openings = {day.day: day.opens_at for day in result.observed.store_days}
    notice = collection_rule(SEED, f"store-{SMALL}").notice_days
    assert added(result)
    for row in added(result).values():
        assert row.launch_day == date(2026, 4, 14)
        assert row.at == row.available_at == openings[row.launch_day - notice * A_DAY]


def test_a_store_that_is_closed_that_day_lists_it_at_its_next_opening() -> None:
    result = lived(SHUT)
    calendar = {day.day: day for day in result.observed.store_days}
    closed, open_again = date(2026, 2, 25), date(2026, 2, 26)
    notice = collection_rule(SEED, f"store-{SHUT}").notice_days
    assert not calendar[closed].is_open and calendar[open_again].is_open
    first = [row for row in added(result).values() if row.launch_day == date(2026, 4, 24)]
    assert first
    for row in first:
        assert row.launch_day - notice * A_DAY == closed
        assert row.available_at == calendar[open_again].opens_at


def test_a_collection_the_store_knew_of_before_the_run_is_on_the_first_list() -> None:
    result = lived(KNEW)
    first = result.observed.stores[0].available_at
    new = added(result)
    assert new and all(row.available_at == first for row in new.values())
    assert set(new) <= {row.variant_id for row in result.observed.opening_stock}


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with the proposed settings"])
def test_until_the_store_hears_of_one_its_life_is_the_one_without_it(options: WorldOptions) -> None:
    on, off = lived(BUSY, options), lived(BUSY, replace(options, collections=False))
    first = min(row.available_at for row in added(on).values())
    assert first > datetime(2026, 2, 1, tzinfo=first.tzinfo)
    for layer in ("observed", "hidden"):
        for table in fields(getattr(on, layer)):
            with_it, without = (
                [row for row in getattr(getattr(run, layer), table.name) if row.at < first]
                for run in (on, off)
            )
            assert with_it == without, table.name


# --- A run is the beginning of any longer one ---

# All of them hear before July 23, the last day of the short run, of a collection that launches
# after it. Store 17 is closed on the day it would hear of its own.
ACROSS = (16, 17, 23, 28)
SHORT, LONG = 200, 330


def of_a_run(result: RunResult, end: datetime) -> dict[str, list]:
    """Every row of both layers up to this moment, by table."""
    return {
        f"{layer}/{table.name}": [
            row for row in getattr(getattr(result, layer), table.name) if row.at <= end
        ]
        for layer in ("observed", "hidden")
        for table in fields(getattr(result, layer))
    }


@pytest.mark.parametrize("options", [PROPOSED, ALL], ids=["without it", "with it"])
@pytest.mark.parametrize("index", ACROSS)
def test_a_run_is_the_beginning_of_a_longer_one(index: int, options: WorldOptions) -> None:
    short, long = (lived(index, options, days) for days in (SHORT, LONG))
    end = short.observed.store_days[-1].closes_at
    expected = of_a_run(long, end)
    for table, found in of_a_run(short, datetime.max.replace(tzinfo=end.tzinfo)).items():
        assert found == expected[table], table
    assert len(long.observed.sales) > len(short.observed.sales) > 0


@pytest.mark.parametrize("index", ACROSS)
def test_a_style_that_launches_after_the_run_is_listed_and_not_sold(index: int) -> None:
    result = lived(index, ALL, SHORT)
    last = result.observed.store_days[-1].day
    openings = {day.day: day.opens_at for day in result.observed.store_days}
    coming = {v: row for v, row in added(result).items() if row.launch_day > last}
    assert coming
    says = resolved(index, ALL, SHORT)["collections"]
    assert {row.launch_day.isoformat() for row in coming.values()} == {
        day for day in says["arrival_days"] if day > last.isoformat()
    }
    for row in coming.values():
        assert row.at == row.available_at in openings.values()
    for table, row in about(result):
        if row.variant_id in coming:
            assert table in ("catalog", "purchase_orders", "receipts", "adjustments"), table
    assert not any(outcome.first_choice in coming for outcome in result.hidden.outcomes)
    assert reconcile(result.observed, result.hidden) == ()


def test_the_first_buy_of_one_that_launches_after_the_run_is_an_ordinary_order() -> None:
    short, long = (lived(23, ALL, days) for days in (SHORT, LONG))
    last = short.observed.store_days[-1].day
    coming = {v: row for v, row in added(short).items() if row.launch_day > last}
    orders = [order for order in short.observed.purchase_orders if order.variant_id in coming]
    assert orders
    assert set(orders) <= set(long.observed.purchase_orders)
    for order in orders:
        assert coming[order.variant_id].available_at < order.at
        assert order.units > 0 and order.promised_day > order.day


def test_one_that_would_be_heard_of_on_a_closed_last_day_stays_out() -> None:
    # Store 17 is closed on May 7 and hears of it on May 8.
    closed = date(2026, 5, 7)
    for days, styles in ((0, 0), (1, 0), (2, 1)):
        run = (closed - MONDAY).days + days
        scenario = world_store(SEED, 17, MONDAY, run, ALL)
        says = scenario.source["resolved"]
        assert len(says["collections"]["arrival_days"]) == styles
        listed = {variant.style_id for variant in scenario.variants}
        assert len(listed) == says["styles"] + says["collections"]["styles_added"]
    assert scenario.listed_later and set(scenario.listed_later.values()) == {date(2026, 5, 8)}


# --- What the owner does ---


@pytest.mark.parametrize("options", [ALL, SIMPLE_RULE], ids=["proposed", "simple"])
def test_the_owner_is_asked_about_an_item_from_the_day_it_is_listed(
    options: WorldOptions, monkeypatch: pytest.MonkeyPatch
) -> None:
    asked: dict[date, set[str]] = {}
    real_plan = assembly_back_office.plan

    def watched(seed: int, store_id: str, day: date, lines: list, *rest: object, **more: object):  # noqa: ANN202
        asked.setdefault(day, set()).update(line.visible.variant_id for line in lines)
        return real_plan(seed, store_id, day, lines, *rest, **more)

    monkeypatch.setattr(assembly_back_office, "plan", watched)
    scenario = world_store(SEED, SHUT, MONDAY, DAYS, options)
    result = run_batch(run_id="r", seed=SEED, scenarios=[scenario], code_revision="test")
    zone = scenario.store.timezone
    listed = {row.variant_id: local_day(row.at, zone) for row in result.observed.catalog}
    assert len(asked) == DAYS
    for day, variants in asked.items():
        assert variants == {variant for variant, since in listed.items() if since <= day}


@pytest.mark.parametrize("index", [SMALL, BUSY])
def test_the_owner_buys_a_new_style_and_it_sells_from_its_launch_day(index: int) -> None:
    result = lived(index)
    new = added(result)
    first_buys, first_sales = {}, {}
    for order in result.observed.purchase_orders:
        first_buys.setdefault(order.variant_id, order.day)
    for sale in result.observed.sales:
        first_sales.setdefault(sale.variant_id, sale.day)
    bought = {v for v, row in new.items() if first_buys.get(v, date.max) < row.launch_day}
    sold = {v for v in new if v in first_sales}
    assert len(bought) > len(new) / 2
    assert len(sold) > len(new) / 4
    assert all(first_sales[v] >= new[v].launch_day for v in sold)


@pytest.mark.parametrize("index", [SMALL, BUSY, KNEW, SHUT])
def test_nobody_asks_for_a_new_style_before_its_launch_day(index: int) -> None:
    result = lived(index)
    zone = result.observed.stores[0].timezone
    new = added(result)
    wanted = 0
    for outcome in result.hidden.outcomes:
        for variant in (outcome.first_choice, *outcome.alternatives):
            if variant in new:
                assert local_day(outcome.at, zone) >= new[variant].launch_day
                wanted += 1
    assert wanted
    for row in (*result.observed.snapshots, *result.hidden.balances, *result.observed.sales):
        assert row.variant_id not in new or row.day >= new[row.variant_id].launch_day


def test_the_opening_styles_are_wanted_as_much_as_without_it() -> None:
    on, off = (world_store(SEED, BUSY, MONDAY, DAYS, o).demand for o in (ALL, PROPOSED))
    launch = date(2026, 4, 2)
    for day in (MONDAY, launch - A_DAY, launch, launch + 40 * A_DAY):
        weights = []
        for demand in (on, off):
            offers = prepare(
                SEED,
                demand.store,
                day,
                demand.rows,
                demand.policy,
                price_replay=True,
                products=demand.products,
            )
            weights.append(
                {
                    variant: weight
                    for menu in offers.menus
                    for variant, weight in zip(menu.ids, menu.replay_weights, strict=True)
                }
            )
        with_it, without = weights
        assert {variant: with_it[variant] for variant in without} == without
        assert (len(with_it) > len(without)) == (day >= launch)


# --- What reads a run ---


@pytest.mark.parametrize("index", [SMALL, BUSY, KNEW, SHUT])
@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with the proposed settings"])
def test_the_stock_adds_up(index: int, options: WorldOptions) -> None:
    result = lived(index, options)
    assert added(result)
    assert reconcile(result.observed, result.hidden) == ()


def saved(root: Path, index: int, days: int, options: WorldOptions = ON) -> Path:
    return run_to_disk(
        run_id=f"{days}-days",
        seed=SEED,
        scenarios=[world_store(SEED, index, MONDAY, days, options)],
        root=root,
        code_revision="test",
    )


def rows(folder: Path, table: str) -> pl.DataFrame:
    return pl.read_parquet(folder / "observed" / f"synthetic_observed_{table}.parquet")


def test_an_export_of_a_moment_before_it_was_announced_does_not_have_it(tmp_path: Path) -> None:
    run_dir = saved(tmp_path, SMALL, DAYS)
    new = set(added(lived(SMALL)))
    heard = next(iter(added(lived(SMALL)).values())).available_at
    # A row that becomes available exactly at the moment is not known yet.
    before = export_run(run_dir, tmp_path / "before", as_of=heard)
    after = export_run(run_dir, tmp_path / "after", as_of=heard + A_MOMENT)
    named = [table for table, columns in EXPORTED.items() if "variant_id" in columns]
    for table in named:
        assert not new & set(rows(before, table)["variant_id"]), table
    assert new <= set(rows(after, "catalog")["variant_id"])
    assert "announced_day" not in rows(after, "catalog").columns


def test_an_export_does_not_depend_on_how_long_the_run_went_on(tmp_path: Path) -> None:
    # The short run ends on June 3 and the long one on July 23. The store hears on May 14 of the
    # collection of July 2, so both runs have it.
    short, long = (saved(tmp_path, BUSY, days) for days in (150, 200))
    heard = rows(short, "catalog")["available_at"].max()
    assert heard.date() == date(2026, 5, 14)
    end = rows(short, "store_days")["closes_at"].max()
    for name, moment in (("before", heard), ("after", heard + A_MOMENT), ("end", end + A_MOMENT)):
        one, other = (
            export_fingerprint(export_run(run, tmp_path / f"{name}-{n}", as_of=moment))
            for n, run in enumerate((short, long))
        )
        assert one == other, name


def test_the_tables_and_the_measures_of_a_run_take_in_the_new_styles(tmp_path: Path) -> None:
    run_dir = saved(tmp_path, SMALL, DAYS, ALL)
    new = added(lived(SMALL, ALL))
    series = {f"store-{SMALL}|{row.style_id}|{row.color}": row.launch_day for row in new.values()}
    sales = daily_sales_table(run_dir, level="style_color")
    starts = dict(sales.group_by("series_id").agg(pl.col("date").min()).iter_rows())
    assert {name: starts[name] for name in series} == series
    wanted = daily_true_demand(run_dir, level="style_color")
    assert wanted.select("series_id", "date").equals(sales.select("series_id", "date"))
    seen = measure_run(run_dir).observed
    assert seen.variants_listed == seen.variants_on_offer == len(lived(SMALL, ALL).observed.catalog)
    # Before the launch the table does not have it, whether or not the store has heard of it.
    launch = datetime(2026, 4, 14, tzinfo=next(iter(new.values())).at.tzinfo)
    early = daily_sales_table(run_dir, level="style_color", cutoff=launch)
    assert not set(series) & set(early["series_id"])


def test_a_backtest_leaves_a_style_out_until_it_is_on_sale(tmp_path: Path) -> None:
    # The five test dates of this run go from March 23 to July 13, with a launch on July 2.
    run = load_run(saved(tmp_path, BUSY, 330), "style_color")
    launches = dict(run.data.group_by("series_id").agg(pl.col("date").min()).iter_rows())
    during = [d for d in launches.values() if run.folds[0].cutoff <= d <= run.folds[-1].test_end]
    assert during
    forecasts = run_backtest(MovingAverage28(), run.data, run.folds, histories=run.histories)
    for fold in run.folds:
        there = set(forecasts.filter(pl.col("fold") == fold.index)["series_id"])
        assert there == {name for name, launch in launches.items() if launch < fold.cutoff}


# --- Nothing hidden gets out ---


def test_the_stores_habit_is_in_the_manifest_and_nowhere_in_the_records() -> None:
    columns = {
        column.name
        for table in fields(ObservedLog)
        for rows_of_it in [getattr(lived(BUSY).observed, table.name)]
        for column in fields(rows_of_it[0])
    }
    hidden = {column.name for column in fields(CollectionRule)}
    assert not columns & (hidden | {"announced", "announced_day", "collection"})
    assert not {"announced", "announced_day"} & set(EXPORTED["catalog"])


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "4", "--days", "110", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run() -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--collections"])
    assert (usual.settings.options, on.settings.options) == (OFF, ON)
    assert on.run_id == f"{default_run_id(usual.settings)}-with-collections"


def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path) -> None:
    assert main([*SMALL_RUN, "--collections", "--check-repeat", "--out", str(tmp_path)]) == 0
    (run_dir,) = tmp_path.iterdir()
    stores = read_manifest(run_dir)["scenario"]["stores"]
    assert sum(s["source"]["resolved"]["collections"]["styles_added"] for s in stores) > 0
    report = (run_dir / "run_report.md").read_text(encoding="utf-8")
    assert "made twice, with the same fingerprint both times" in report


def test_the_files_do_not_depend_on_how_many_stores_are_made_at_once(tmp_path: Path) -> None:
    settings = Settings(SEED, 5, 110, MONDAY, ALL)
    one, four = (make_dataset(settings, "run", tmp_path / f"{n}", jobs=n) for n in (1, 4))
    assert run_fingerprint(one) == run_fingerprint(four)
