"""Generated stores run end to end: Ishnoor's world modules joined to the runtime.

Nothing here is written by hand. The stores, their stock, the calendar and the shoppers all
come from simulate/world/, through simulate/assembly.py.
"""

import math
from collections import Counter
from collections.abc import Callable
from dataclasses import asdict, fields, replace
from datetime import date, timedelta
from functools import cache

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.clock import business_days, local_day
from jambo_ml.simulate.core.interfaces import DayDemand, StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST, FeatureRow
from jambo_ml.simulate.observations.hidden import (
    PhysicalBalance,
    RequestOutcome,
    TrafficDay,
    demand_totals,
)
from jambo_ml.simulate.observations.observed import (
    ObservedAdjustment,
    ObservedSale,
    StockSnapshot,
)
from jambo_ml.simulate.world.business import Store, business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import prepare
from jambo_ml.simulate.world.environment import environment
from jambo_ml.simulate.world.product import ProductRules
from jambo_ml.simulate.world.scenarios import conditions
from jambo_ml.simulate.world.shopper import Intent, preferences
from jambo_ml.simulate.world.traffic import TrafficRules

SEED = 42
MONDAY = date(2026, 3, 2)
WEEK = 7
NORMAL = WorldOptions()
NEUTRAL = WorldOptions(conditions=False, seasonal=False, hourly=False)
NOTHING_WRONG = WorldOptions(
    returns=False, shrinkage=False, receipt_errors=False, late_entries=False
)


def run(*scenarios: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=SEED, scenarios=scenarios, code_revision="test")


@cache
def week_of(index: int, options: WorldOptions = NORMAL) -> RunResult:
    """One store's ordinary week. Kept, because many tests look at the same one."""
    return run(world_store(SEED, index, MONDAY, WEEK, options))


def everything_but_the_run_id(result: RunResult, store_id: str) -> dict[str, list[object]]:
    """Every row of one store, by table. New tables are picked up without a change here."""
    return {
        field.name: [replace(row, run_id="") for row in getattr(layer, field.name)]
        for layer in (result.observed.for_store(store_id), result.hidden.for_store(store_id))
        for field in fields(layer)
    }


def asked(result: RunResult) -> list[tuple[object, ...]]:
    """What every shopper wanted, and nothing about what they got."""
    return [
        (o.event_id, o.at, o.first_choice, o.alternatives, o.return_after_days)
        for o in result.hidden.outcomes
    ]


def demand_on(scenario: StoreScenario, day: date) -> DayDemand:
    """Ask a generated store for one day's shoppers directly, without a run."""
    assert scenario.demand is not None
    (business_day,) = business_days(scenario.store, day, 1)
    return scenario.demand.requests_for(business_day, {})


# --- The two sides agree on what a store is ---


def test_the_guides_example_store_is_the_one_we_get() -> None:
    store = world_store(SEED, 0, MONDAY, WEEK).store
    assert store == business(seed=42, index=0)
    assert isinstance(store, Store)
    assert (store.store_id, store.segment, store.currency) == ("store-0", "apparel", "CAD")
    assert store.timezone == "America/Toronto"
    assert (store.open_hour, store.close_hour) == (10, 18)
    assert store.weekly_visits == 267
    assert len(store.size_weights) == 5


def test_the_manifest_says_how_the_store_was_generated() -> None:
    options = replace(NOTHING_WRONG, styles=5, stock_multiplier=2.0, buying=False)
    result = run(world_store(SEED, 1, MONDAY, 1, options))
    (settings,) = result.manifest.scenario["stores"]
    assert settings["source"] == {
        "generator": "world",
        "seed": 42,
        "index": 1,
        "options": {
            "styles": 5,
            "informed_opening": True,
            "store_range": False,
            "conditions": True,
            "seasonal": True,
            "hourly": True,
            "trends": True,
            "price_replay": False,
            "store_product_rules": False,
            "markdown_response_share": None,
            "traffic_floor": True,
            "low_traffic_floor": False,
            "store_traffic_rules": False,
            "traffic_yearly": True,
            "traffic_weekends": True,
            "traffic_hours": True,
            "traffic_counts": True,
            "flat_weekends_27": False,
            "collections": False,
            "steady_start": False,
            "demand_habits": False,
            "drawn_spells": False,
            "store_calendar": False,
            "season_view": False,
            "catalog_habits": False,
            "owner_habits": False,
            "supplier_habits": False,
            "first_buys_by_sales": False,
            "shop_sizes": False,
            "many_suppliers": False,
            "range_drops": False,
            "style_markdowns": False,
            "markdown_steps": False,
            "fixed_costs": False,
            "careful_refills": False,
            "core_styles": False,
            "baskets": False,
            "level_shelves": False,
            "late_patience": False,
            "one_back": False,
            "owner_types": False,
            "shopper_types": False,
            "lost_shoppers": False,
            "patient_shoppers": False,
            "comes_again": False,
            "next_size": False,
            "on_the_wall": False,
            "supplier_stock": False,
            "exchanges": False,
            "runs_small": False,
            "record_habits": False,
            "supplier_credit": False,
            "lasting_loss": False,
            "other_costs": False,
            "cuts_hours": False,
            "fair_beliefs": False,
            "rescues": False,
            "nearest_box": False,
            "order_days": False,
            "smallest_order": False,
            "price_rises": False,
            "season_orders": False,
            "hits_again": False,
            "staff_roster": False,
            "busy_floor": False,
            "able_staff": False,
            "thin_floor": False,
            "paid_cover": False,
            "stretched_mistakes": False,
            "boxes_wait": False,
            "owner_evenings": False,
            "seasonal_sells_out": False,
            "credit_line": False,
            "one_shipment": False,
            "supplier_kinds": False,
            "brand_turns": False,
            "brand_taste": False,
            "broken_runs": False,
            "line_sheets": False,
            "stock_counts": False,
            "wrong_rings": False,
            "wrong_boxes": False,
            "costs_of_sales": False,
            "new_openings": False,
            "smallest_shop": False,
            "largest_shop": False,
            "owner_pay": False,
            "stock_multiplier": 2.0,
            "stock_is_bought": False,
            "owner_hears": False,
            "adviser": None,
            "always_follows": False,
            "settled_stock": False,
            "sound_shops": False,
            "sound_returns": False,
            "reasoned_sales": False,
            "stock_costs": False,
            "goods": False,
            "tag_price": False,
            "price_level": 1.0,
            "local_trade": False,
            "economy": False,
            "neighbours": False,
            "mishaps": False,
            "closeouts": False,
            "booking_discount": False,
            "brand_swaps": False,
            "overheads": False,
            "price_elsewhere": False,
            "worn_range": False,
            "writes_off": False,
            "bad_spells": False,
            "two_sellers": False,
            "keeps_up": False,
            "sale_draws": False,
            "fits_its_sales": False,
            "sale_ladder": False,
            "steady_hours": False,
            "tired_owner": False,
            "quiet_hours": False,
            "wall_room": False,
            "pays_first": False,
            "supplier_ends_it": False,
            "owner_leaves": False,
            "plans_by_sales": False,
            "hopes_in_sales": False,
            "stocks_as_meant": False,
            "settled_mix": False,
            "pay_by_books": False,
            "slow_shoes": False,
            "year_memory": False,
            "place_year": False,
            "winters": False,
            "price_levels": False,
            "moves_on": False,
            "old_street": False,
            "fills_gaps": False,
            "older_range": False,
            "season_ends": False,
            "counts_are_work": False,
            "shared_shoppers": False,
            "markdown_coin": False,
            "opening_hours": False,
            "known_dates": False,
            "trades_calendar": False,
            "departments": False,
            "size_runs": False,
            "carry_over": False,
            "next_versions": False,
            "buying": False,
            "buying_rule": "owner",
            "markdowns": True,
            "campaigns": True,
            "stock_aware_buying": True,
            "adaptive_buying": True,
            "seen_wait_buying": True,
            "wait_floor": True,
            "flexible_launch": False,
            "partial_refills": False,
            "sold_is_established": False,
            "split_packs": True,
            "cash_for_range": False,
            "cartons": False,
            "supplier_bills": False,
            "pays_by_record": False,
            "returns": False,
            "shrinkage": False,
            "receipt_errors": False,
            "late_entries": False,
            "store_operation_rules": False,
        },
        # An explicit number of styles goes with an opening stock that is not informed.
        "resolved": {
            "styles": 5,
            "informed_opening": False,
            "trends": True,
            "price_replay": False,
        },
    }
    assert WorldOptions(**settings["source"]["options"]) == options
    assert settings["variants"] == len(catalog(SEED, business(SEED, 1), MONDAY, 5))


# --- One ordinary week ---


@pytest.mark.parametrize("index", [0, 1])
def test_every_request_in_a_week_has_exactly_one_outcome(index: int) -> None:
    result = week_of(index)
    outcomes, traffic = result.hidden.outcomes, result.hidden.traffic

    assert [row.day for row in traffic] == [MONDAY + timedelta(days=n) for n in range(WEEK)]
    assert all(row.visits >= row.requests for row in traffic)
    assert outcomes
    assert len({o.event_id for o in outcomes}) == len(outcomes)
    assert len(outcomes) == sum(row.requests for row in traffic)
    for outcome in outcomes:
        got_first_choice = outcome.fulfilled_variant == outcome.first_choice
        assert [got_first_choice, outcome.substituted, outcome.walked_away].count(True) == 1
        assert outcome.fulfilled_variant in (None, outcome.first_choice, *outcome.alternatives)


@pytest.mark.parametrize("index", [0, 1])
def test_every_sale_is_one_fulfilled_request_at_the_catalog_price(index: int) -> None:
    # An owner would put things on offer. Prices with one are tested over a whole quarter.
    result = week_of(index, WorldOptions(buying=False))
    store = business(SEED, index)
    price = {v.variant_id: v.price_cents for v in catalog(SEED, store, MONDAY, None)}
    fulfilled = {
        o.sale_event_id: o.fulfilled_variant
        for o in result.hidden.outcomes
        if o.fulfilled_variant is not None
    }
    sales = result.observed.sales
    assert sales
    assert {s.event_id: s.variant_id for s in sales} == fulfilled
    assert len(sales) == len(fulfilled)
    assert all(s.paid_cents == price[s.variant_id] for s in sales)
    assert {s.currency for s in sales} == {store.currency}


def test_the_requests_are_exactly_what_the_worlds_shoppers_say() -> None:
    store, day = business(SEED, 0), MONDAY + timedelta(days=5)
    offers = prepare(
        SEED, store, day, catalog(SEED, store, MONDAY, None), preferences(SEED, store), trends=True
    )
    demand = demand_on(world_store(SEED, 0, MONDAY, WEEK), day)

    # Visits are numbered in the order they come in, and the ones who only look keep theirs.
    intents = {
        visit_id: intent
        for visit_id in (f"{day}/visit-{n:05d}" for n in range(1, demand.visits + 1))
        if (intent := offers.choose(visit_id)) is not None
    }
    assert 0 < len(intents) < demand.visits
    assert {
        r.request_id: Intent(r.first_choice, r.alternatives, r.return_after_days)
        for r in demand.requests
    } == intents
    assert [r.at for r in demand.requests] == sorted(r.at for r in demand.requests)
    assert any(intent.return_after_days for intent in intents.values())


def test_the_week_has_every_kind_of_outcome() -> None:
    # Without this, the tests above could pass on a week in which nothing interesting happens.
    totals = demand_totals(week_of(0).hidden.outcomes)
    assert totals.substitutions > 0
    assert totals.walk_aways > 0
    assert len(week_of(0).observed.sales) > totals.substitutions


@pytest.mark.parametrize("index", [0, 1])
def test_the_stock_adds_up_for_every_variant(index: int) -> None:
    # Only sales move stock here. A quarter with deliveries, returns and losses is checked by
    # reconcile, in test_sim_world_quarter.py.
    result = week_of(index, NOTHING_WRONG)
    opening = {
        v.variant_id: v.opening_units for v in catalog(SEED, business(SEED, index), MONDAY, None)
    }
    sold = Counter(sale.variant_id for sale in result.observed.sales)
    last_day = MONDAY + timedelta(days=WEEK - 1)
    closing = {b.variant_id: b.physical_units for b in result.hidden.balances if b.day == last_day}
    assert closing == {variant: opening[variant] - sold[variant] for variant in closing}
    assert set(sold) <= set(closing)
    assert all(b.physical_units >= 0 for b in result.hidden.balances)
    # Nothing goes missing and nobody miscounts, so the record is always right.
    recorded = {(s.day, s.variant_id): s.recorded_units for s in result.observed.snapshots}
    shelf = {(b.day, b.variant_id): b.physical_units for b in result.hidden.balances}
    assert recorded == shelf


# --- Replay: the same shoppers against another opening stock ---


@pytest.mark.parametrize("multiplier", [0.0, 50.0])
def test_the_same_shoppers_come_whatever_is_on_the_shelf(multiplier: float) -> None:
    replayed = week_of(0, WorldOptions(stock_multiplier=multiplier))
    assert asked(replayed) == asked(week_of(0))
    assert [(t.visits, t.requests) for t in replayed.hidden.traffic] == [
        (t.visits, t.requests) for t in week_of(0).hidden.traffic
    ]
    assert replayed.observed != week_of(0).observed


def test_an_empty_store_sells_nothing_and_everyone_who_asks_walks_away() -> None:
    empty = week_of(0, WorldOptions(stock_multiplier=0))
    assert empty.observed.sales == ()
    assert empty.hidden.outcomes
    assert all(o.walked_away for o in empty.hidden.outcomes)


def test_the_stock_multiplier_changes_nothing_but_the_opening_units() -> None:
    plain = world_store(SEED, 0, MONDAY, WEEK)
    tripled = world_store(SEED, 0, MONDAY, WEEK, WorldOptions(stock_multiplier=3))
    assert tripled.opening_units == {v: 3 * units for v, units in plain.opening_units.items()}
    assert tripled.price_cents == plain.price_cents
    assert tripled.launch_day == plain.launch_day


@pytest.mark.parametrize("multiplier", [-1.0, math.nan, math.inf])
def test_an_impossible_stock_multiplier_is_refused(multiplier: float) -> None:
    with pytest.raises(ValueError, match="stock multiplier"):
        WorldOptions(stock_multiplier=multiplier)


# --- Nothing else in the batch, and nothing later, changes a store's rows ---


def test_the_order_of_the_batch_and_the_other_stores_in_it_change_nothing() -> None:
    zero, one = (world_store(SEED, index, MONDAY, WEEK) for index in (0, 1))
    forwards, backwards = run(zero, one), run(one, zero)
    assert forwards == backwards
    for index in (0, 1):
        store_id = f"store-{index}"
        assert everything_but_the_run_id(forwards, store_id) == everything_but_the_run_id(
            week_of(index), store_id
        )


def test_the_first_week_of_a_two_week_run_is_the_one_week_run() -> None:
    fortnight = run(world_store(SEED, 0, MONDAY, 2 * WEEK))
    last_close = week_of(0).hidden.balances[-1].at
    first_week = {
        table: [row for row in rows if row.at <= last_close]
        for table, rows in everything_but_the_run_id(fortnight, "store-0").items()
    }
    assert first_week == everything_but_the_run_id(week_of(0), "store-0")
    assert len(fortnight.hidden.traffic) == 2 * WEEK


def test_a_days_shoppers_do_not_depend_on_the_days_asked_for_before_it() -> None:
    thursday = MONDAY + timedelta(days=3)
    asked_first = demand_on(world_store(SEED, 0, MONDAY, WEEK), thursday)
    busy = world_store(SEED, 0, MONDAY, WEEK)
    for offset in range(3):
        demand_on(busy, MONDAY + timedelta(days=offset))
    assert demand_on(busy, thursday) == asked_first
    assert asked_first.visits > 0


def test_a_days_number_of_visits_does_not_depend_on_when_the_run_started() -> None:
    # The assortment is made for the first day, so what people ask for differs. Footfall does not.
    later = run(world_store(SEED, 0, MONDAY + timedelta(days=3), 4))
    assert [t.visits for t in later.hidden.traffic] == [
        t.visits for t in week_of(0).hidden.traffic[3:]
    ]


def test_two_days_with_the_same_expected_traffic_still_differ() -> None:
    # With every effect off, any two weekdays expect the same. Chance must still tell them apart.
    scenario = world_store(SEED, 0, MONDAY, WEEK, NEUTRAL)
    hours_in = [
        [request.at.time() for request in demand_on(scenario, MONDAY + timedelta(days=n)).requests]
        for n in range(3)
    ]
    assert not set(hours_in[0]) & set(hours_in[1])
    assert not set(hours_in[1]) & set(hours_in[2])


# --- Closed days ---


def test_a_closed_day_has_no_visits_but_still_has_closing_stock() -> None:
    store = business(SEED, 0)
    closed_day = next(
        day
        for day in (MONDAY + timedelta(days=n) for n in range(1, 730))
        if conditions(SEED, store, day).closed
    )
    first_day = closed_day - timedelta(days=1)
    result = run(world_store(SEED, 0, first_day, 3))

    traffic = {row.day: row for row in result.hidden.traffic}
    assert (traffic[closed_day].visits, traffic[closed_day].requests) == (0, 0)
    assert traffic[first_day].visits > 0
    assert closed_day not in {sale.day for sale in result.observed.sales}
    snapshots = [s for s in result.observed.snapshots if s.day == closed_day]
    launched = [v for v in catalog(SEED, store, first_day, None) if v.launch <= closed_day]
    assert len(snapshots) == len(launched) > 0


# --- Turning effects off ---


def test_with_every_effect_off_visits_match_the_stores_plain_expectation() -> None:
    # Store 4 is busy and its weekends are much busier than its weekdays, so counting the
    # weekend effect twice, or not at all, would show clearly.
    weeks = 4
    store = business(SEED, 4)
    assert store.weekend_weight > 2
    result = run(world_store(SEED, 4, MONDAY, weeks * WEEK, replace(NEUTRAL, styles=1)))

    weekday_rate = store.weekly_visits / (5 + 2 * store.weekend_weight)
    for is_weekend, days, rate in (
        (False, 5 * weeks, weekday_rate),
        (True, 2 * weeks, weekday_rate * store.weekend_weight),
    ):
        visits = sum(
            row.visits for row in result.hidden.traffic if (row.day.weekday() >= 5) == is_weekend
        )
        # Chance moves a count by about its square root. Five times that is a wide margin.
        assert abs(visits - days * rate) < 5 * math.sqrt(days * rate)


def _uses_conditions(store: Store) -> bool:
    return conditions(SEED, store, MONDAY).weather_factor != 1


def _uses_seasons(store: Store) -> bool:
    plain = environment(SEED, store, MONDAY, seasonal=False)
    return environment(SEED, store, MONDAY) != plain


def _uses_hours(store: Store) -> bool:
    plain = environment(SEED, store, MONDAY, hourly=False)
    return environment(SEED, store, MONDAY) != plain


@pytest.mark.parametrize(
    ("effect", "has_it"),
    [
        ("conditions", _uses_conditions),
        ("seasonal", _uses_seasons),
        ("hourly", _uses_hours),
    ],
)
def test_each_effect_can_be_turned_off_by_itself(
    effect: str, has_it: Callable[[Store], bool]
) -> None:
    def arrivals(index: int, options: WorldOptions) -> DayDemand:
        return demand_on(world_store(SEED, index, MONDAY, 1, options), MONDAY)

    off = replace(WorldOptions(), **{effect: False})
    # Not every store has every effect. A store without one must not notice it being off.
    having = [index for index in range(12) if has_it(business(SEED, index))]
    lacking = [index for index in range(12) if index not in having]
    assert having
    assert lacking
    assert arrivals(having[0], off) != arrivals(having[0], WorldOptions())
    assert arrivals(lacking[0], off) == arrivals(lacking[0], WorldOptions())


# --- Launches ---


SPARSE = 14  # with seed 42 the world first draws this store 59 visits a week, under its floor


def test_without_the_traffic_floor_a_sparse_store_keeps_its_first_draw() -> None:
    lifted = world_store(SEED, SPARSE, MONDAY, 7)
    sparse = world_store(SEED, SPARSE, MONDAY, 7, WorldOptions(traffic_floor=False))
    assert lifted.store == business(SEED, SPARSE)
    assert sparse.store == business(SEED, SPARSE, traffic_floor=False)
    assert sparse.store.weekly_visits < lifted.store.weekly_visits
    # The floor changes how many shoppers come. What the store has on offer stays the same.
    assert [v.variant_id for v in sparse.variants] == [v.variant_id for v in lifted.variants]
    assert len(asked(run(sparse))) < len(asked(run(lifted)))


def test_the_traffic_floor_changes_nothing_for_a_store_above_it() -> None:
    usual = world_store(SEED, 0, MONDAY, 7)
    without = world_store(SEED, 0, MONDAY, 7, WorldOptions(traffic_floor=False))
    assert without.store == usual.store
    assert without.opening_units == usual.opening_units
    assert asked(run(without)) == asked(run(usual))


def test_nothing_is_asked_for_or_counted_before_its_launch_day() -> None:
    launch = {v.variant_id: v.launch for v in catalog(SEED, business(SEED, 0), MONDAY, None)}
    days = [MONDAY + timedelta(days=n) for n in range(2 * WEEK)]
    launching = {variant for variant, day in launch.items() if days[0] < day <= days[-1]}
    assert launching, "this store needs a launch inside the run for the test to mean anything"

    result = run(world_store(SEED, 0, MONDAY, 2 * WEEK))
    for outcome in result.hidden.outcomes:
        day = local_day(outcome.at, "America/Toronto")
        assert all(launch[v] <= day for v in (outcome.first_choice, *outcome.alternatives))
    assert launching & {o.first_choice for o in result.hidden.outcomes}

    expected = {(day, variant) for day in days for variant in launch if launch[variant] <= day}
    assert {(s.day, s.variant_id) for s in result.observed.snapshots} == expected
    assert {(b.day, b.variant_id) for b in result.hidden.balances} == expected


# --- The information boundary ---


def test_nothing_hidden_has_a_name_in_the_observed_layer_or_the_features() -> None:
    def names(*kinds: type) -> set[str]:
        return {field.name for kind in kinds for field in fields(kind)}

    observed = names(ObservedSale, StockSnapshot, ObservedAdjustment)
    # What every row has, whichever layer it is in: which row it is and when it happened.
    shared = {"run_id", "store_id", "event_id", "sequence", "at", "day", "variant_id"}
    settings = (Store, WorldOptions, TrafficRules, ProductRules)
    kinds = (RequestOutcome, PhysicalBalance, TrafficDay, *settings)
    hidden = names(*kinds) - shared
    # The currency is on the store's profile and on every receipt. It is no secret.
    hidden -= {"currency"}

    assert {"visits", "requests", "return_after_days", "first_choice"} <= hidden
    assert not hidden & observed
    assert not hidden & (set(FEATURE_ALLOWLIST) | names(FeatureRow))


def test_the_options_say_what_the_world_leaves_on_by_default() -> None:
    assert asdict(WorldOptions()) == {
        "styles": None,
        "informed_opening": True,
        "store_range": False,
        "conditions": True,
        "seasonal": True,
        "hourly": True,
        "trends": True,
        "price_replay": False,
        "store_product_rules": False,
        "markdown_response_share": None,
        "traffic_floor": True,
        "low_traffic_floor": False,
        "store_traffic_rules": False,
        "traffic_yearly": True,
        "traffic_weekends": True,
        "traffic_hours": True,
        "traffic_counts": True,
        "flat_weekends_27": False,
        "collections": False,
        "steady_start": False,
        "demand_habits": False,
        "drawn_spells": False,
        "store_calendar": False,
        "season_view": False,
        "catalog_habits": False,
        "owner_habits": False,
        "supplier_habits": False,
        "first_buys_by_sales": False,
        "shop_sizes": False,
        "many_suppliers": False,
        "range_drops": False,
        "style_markdowns": False,
        "markdown_steps": False,
        "fixed_costs": False,
        "careful_refills": False,
        "core_styles": False,
        "baskets": False,
        "level_shelves": False,
        "late_patience": False,
        "one_back": False,
        "owner_types": False,
        "shopper_types": False,
        "lost_shoppers": False,
        "patient_shoppers": False,
        "comes_again": False,
        "next_size": False,
        "on_the_wall": False,
        "supplier_stock": False,
        "exchanges": False,
        "runs_small": False,
        "record_habits": False,
        "supplier_credit": False,
        "lasting_loss": False,
        "other_costs": False,
        "cuts_hours": False,
        "fair_beliefs": False,
        "rescues": False,
        "nearest_box": False,
        "order_days": False,
        "smallest_order": False,
        "price_rises": False,
        "season_orders": False,
        "hits_again": False,
        "staff_roster": False,
        "busy_floor": False,
        "able_staff": False,
        "thin_floor": False,
        "paid_cover": False,
        "stretched_mistakes": False,
        "boxes_wait": False,
        "owner_evenings": False,
        "seasonal_sells_out": False,
        "credit_line": False,
        "one_shipment": False,
        "supplier_kinds": False,
        "brand_turns": False,
        "brand_taste": False,
        "broken_runs": False,
        "line_sheets": False,
        "stock_counts": False,
        "wrong_rings": False,
        "wrong_boxes": False,
        "costs_of_sales": False,
        "new_openings": False,
        "smallest_shop": False,
        "largest_shop": False,
        "owner_pay": False,
        "stock_multiplier": 1.0,
        "stock_is_bought": False,
        "owner_hears": False,
        "adviser": None,
        "always_follows": False,
        "settled_stock": False,
        "sound_shops": False,
        "sound_returns": False,
        "reasoned_sales": False,
        "stock_costs": False,
        "goods": False,
        "tag_price": False,
        "price_level": 1.0,
        "local_trade": False,
        "economy": False,
        "neighbours": False,
        "mishaps": False,
        "closeouts": False,
        "booking_discount": False,
        "brand_swaps": False,
        "overheads": False,
        "price_elsewhere": False,
        "worn_range": False,
        "writes_off": False,
        "bad_spells": False,
        "two_sellers": False,
        "keeps_up": False,
        "sale_draws": False,
        "fits_its_sales": False,
        "sale_ladder": False,
        "steady_hours": False,
        "tired_owner": False,
        "quiet_hours": False,
        "wall_room": False,
        "pays_first": False,
        "supplier_ends_it": False,
        "owner_leaves": False,
        "plans_by_sales": False,
        "hopes_in_sales": False,
        "stocks_as_meant": False,
        "settled_mix": False,
        "pay_by_books": False,
        "slow_shoes": False,
        "year_memory": False,
        "place_year": False,
        "winters": False,
        "price_levels": False,
        "moves_on": False,
        "old_street": False,
        "fills_gaps": False,
        "older_range": False,
        "season_ends": False,
        "counts_are_work": False,
        "shared_shoppers": False,
        "markdown_coin": False,
        "opening_hours": False,
        "known_dates": False,
        "trades_calendar": False,
        "departments": False,
        "size_runs": False,
        "carry_over": False,
        "next_versions": False,
        "buying": True,
        "buying_rule": "owner",
        "markdowns": True,
        "campaigns": True,
        "stock_aware_buying": True,
        "adaptive_buying": True,
        "seen_wait_buying": True,
        "wait_floor": True,
        "flexible_launch": False,
        "partial_refills": False,
        "sold_is_established": False,
        "split_packs": True,
        "cash_for_range": False,
        "cartons": False,
        "supplier_bills": False,
        "pays_by_record": False,
        "returns": True,
        "shrinkage": True,
        "receipt_errors": True,
        "late_entries": True,
        "store_operation_rules": False,
    }


def test_a_generated_store_carries_the_worlds_catalog_in_its_observed_layer() -> None:
    first_day = date(2026, 3, 2)
    scenario = world_store(42, 0, first_day, 1)
    rows = catalog(42, business(42, 0), first_day, None)
    result = run_batch(run_id="run-1", seed=42, scenarios=[scenario], code_revision="test")

    seen = {row.variant_id: row for row in result.observed.catalog}
    assert set(seen) == {row.variant_id for row in rows}
    for row in rows:
        mine = seen[row.variant_id]
        assert (mine.style_id, mine.color, mine.size, mine.size_index) == (
            row.style_id,
            row.color,
            row.size,
            row.size_index,
        )
        assert (mine.supplier_id, mine.launch_day, mine.cost_cents, mine.list_price_cents) == (
            row.supplier_id,
            row.launch,
            row.cost_cents,
            row.price_cents,
        )
