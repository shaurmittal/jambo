"""Generated stores for 90 days with an owner who buys, prices and pays.

This is the S3 exit condition of the build guide: two stores run for 90 days, and the stock
adds up for every variant on every day. The owner's rules come from simulate/world/, through
simulate/assembly_back_office.py.
"""

import math
from collections import Counter, defaultdict
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, fields, replace
from datetime import date, datetime, timedelta
from fractions import Fraction
from functools import cache
from pathlib import Path

import pytest

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, closed_days, world_store
from jambo_ml.simulate.assembly_back_office import (
    CAMPAIGN_REVIEW_DAYS,
    NET_DAYS,
    WorldBackOffice,
    first_campaign_day,
)
from jambo_ml.simulate.core.clock import BusinessDay, business_days, local_day
from jambo_ml.simulate.core.interfaces import (
    Adjustment,
    BackOffice,
    DayDemand,
    Evening,
    LateEntry,
    Morning,
    Request,
    StoreScenario,
    Visible,
)
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.observations.hidden import demand_totals
from jambo_ml.simulate.observations.observed import ObservedLog, ObservedReturn, ObservedSale
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import (
    read_hidden,
    read_observed,
    run_fingerprint,
    run_to_disk,
    write_run,
)
from jambo_ml.simulate.troubles import (
    LOSS_CHANCES,
    RECEIPT_ERROR_CHANCE,
    SELLABLE_SHARE,
    daily_loss_chance,
    late_day_chance,
)
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.buying import Buyer, Line, Plan, buyer, plan
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.network import Disruption, deliveries
from jambo_ml.simulate.world.promotions import Campaign
from jambo_ml.simulate.world.scenarios import conditions
from jambo_ml.simulate.world.shopper import preferences
from jambo_ml.simulate.world.suppliers import SupplierTerms, opening_cash_cents, supplier_terms
from jambo_ml.simulate.world.supply import Fulfillment, Order

SEED = 42
MONDAY = date(2026, 1, 5)
QUARTER = 90
MONTH = 30
DAY = timedelta(days=1)
STORES = ("store-0", "store-1")

NORMAL = WorldOptions()
NO_BUYING = WorldOptions(buying=False)
NO_OFFERS = WorldOptions(markdowns=False, campaigns=False)
TROUBLES = ("returns", "shrinkage", "receipt_errors", "late_entries")
NOTHING_WRONG = WorldOptions(**dict.fromkeys(TROUBLES, False))


def run(*scenarios: StoreScenario, run_id: str = "run-1") -> RunResult:
    return run_batch(run_id=run_id, seed=SEED, scenarios=scenarios, code_revision="test")


@cache
def one_store(index: int, options: WorldOptions, days: int = QUARTER) -> RunResult:
    return run(world_store(SEED, index, MONDAY, days, options))


@dataclass
class WatchedOffice:
    """A generated store's back office, with someone noting its open orders every evening."""

    inner: WorldBackOffice
    # What was on order at each close, by day and variant.
    on_order: dict[tuple[date, str], int] = field(default_factory=dict)

    def fresh(self) -> "WatchedOffice":
        self.on_order.clear()
        return WatchedOffice(self.inner.fresh(), self.on_order)

    def morning(self, day: BusinessDay, visible: Visible) -> Morning:
        return self.inner.morning(day, visible)

    def evening(self, day: BusinessDay, visible: Visible) -> Evening:
        evening = self.inner.evening(day, visible)
        for row in self.inner.rows:
            self.on_order[day.day, row.variant_id] = self.inner.book.on_order(row.variant_id)
        return evening


@cache
def quarter() -> tuple[RunResult, Mapping[str, WatchedOffice]]:
    """Stores 0 and 1 for 90 days. Kept, because most tests look at this run."""
    scenarios, offices = [], {}
    for index in (0, 1):
        scenario = world_store(SEED, index, MONDAY, QUARTER)
        offices[scenario.store.store_id] = WatchedOffice(scenario.back_office)
        scenarios.append(replace(scenario, back_office=offices[scenario.store.store_id]))
    return run(*scenarios), offices


def rows_of(result: RunResult, store_id: str, last_day: date | None = None) -> dict[str, list]:
    """Every row of one store in both layers, by table, up to the close of last_day."""
    observed, hidden = result.observed.for_store(store_id), result.hidden.for_store(store_id)
    end = None
    if last_day is not None:
        end = next(row.at for row in observed.cash if row.day == last_day)
    return {
        table.name: [
            replace(row, run_id="")
            for row in getattr(log, table.name)
            if end is None or row.at <= end
        ]
        for log in (observed, hidden)
        for table in fields(log)
    }


def units_that_came(result: RunResult, store_id: str) -> dict[str, int]:
    """What each delivery really brought, by delivery id. A receipt can be typed in wrong."""
    observed, hidden = result.observed.for_store(store_id), result.hidden.for_store(store_id)
    came = {row.delivery_id: row.received_units for row in observed.receipts}
    return came | {row.event_id: row.true_units for row in hidden.receipt_errors}


def asked(result: RunResult, before: date = date.max) -> list[tuple[object, ...]]:
    """What every shopper wanted before this day, and nothing about what they got."""
    return [
        (o.event_id, o.at, o.first_choice, o.alternatives, o.return_after_days)
        for o in result.hidden.outcomes
        if o.event_id < before.isoformat()  # a request's id starts with its local day
    ]


# --- The exit condition ---


@pytest.mark.parametrize("store_id", STORES)
def test_two_stores_run_for_90_days_and_the_stock_adds_up_by_variant_and_day(store_id: str) -> None:
    result, _ = quarter()
    observed, hidden = result.observed.for_store(store_id), result.hidden.for_store(store_id)
    assert len({row.day for row in hidden.balances}) == QUARTER
    assert reconcile(observed, hidden) == ()


# --- Something actually happens ---


@pytest.mark.parametrize("store_id", STORES)
def test_the_quarter_has_orders_deliveries_offers_and_counts(store_id: str) -> None:
    observed = quarter()[0].observed.for_store(store_id)
    assert len(observed.purchase_orders) > 20
    assert sum(row.received_units for row in observed.receipts) > 100
    assert any(row.discount_bps for row in observed.price_changes)
    assert any(row.discount_bps for row in observed.sales)
    assert observed.adjustments
    assert {row.kind for row in observed.postings} == {"sale", "invoice", "payment", "refund"}


def test_suppliers_are_late_split_boxes_and_cancel() -> None:
    result, _ = quarter()
    promised = {row.order_id: row.promised_day for row in result.observed.purchase_orders}
    assert any(row.day > promised[row.order_id] for row in result.observed.receipts)
    assert any(row.delivery_id.endswith("/partial") for row in result.observed.receipts)
    assert any(row.cancelled_units for row in result.observed.receipts)


def test_stock_comes_back_after_a_stockout() -> None:
    result, _ = quarter()
    empty_since: dict[str, date] = {}
    back = set()
    for row in result.hidden.balances:
        if row.physical_units == 0:
            empty_since.setdefault(row.variant_id, row.day)
        elif row.variant_id in empty_since:
            back.add(row.variant_id)
    assert len(back) > 20


@pytest.mark.parametrize("index", [0, 1])
def test_buying_leaves_far_fewer_shoppers_without_their_first_choice(index: int) -> None:
    def unmet_share(result: RunResult) -> float:
        outcomes = result.hidden.for_store(f"store-{index}").outcomes
        return demand_totals(outcomes).unmet_first_choices / len(outcomes)

    without = one_store(index, NO_BUYING)
    assert without.observed.receipts == without.observed.purchase_orders == ()
    assert unmet_share(quarter()[0]) < 0.75 * unmet_share(without)


# Store 1 carries too few styles to launch any during the quarter. Store 2 launches many.
@pytest.mark.parametrize("index", [0, 2])
def test_a_launch_gets_one_first_buy_unless_all_of_it_was_cancelled(index: int) -> None:
    observed = one_store(index, NORMAL).observed
    launching = {r.variant_id: r.launch_day for r in observed.catalog if r.launch_day > MONDAY}
    came = Counter()
    for row in observed.receipts:
        came[row.order_id] += row.received_units
    first_buys = defaultdict(list)
    sold = {row.variant_id for row in observed.sales}
    for order in observed.purchase_orders:
        # Before anything of it has sold, a variant can only be on its first buy.
        if order.variant_id in launching and (
            order.variant_id not in sold or order.day < launching[order.variant_id]
        ):
            first_buys[order.variant_id].append(order)
    assert sum(len(orders) == 1 for orders in first_buys.values()) > 10
    for orders in first_buys.values():
        assert all(came[order.order_id] == 0 for order in orders[:-1])


def test_a_launch_that_is_bought_in_time_opens_with_stock_on_the_shelf() -> None:
    # Store 3 has many launches. Stores 0 and 1 have few, and refills of what sells out go
    # first, so a launch there can wait for money until its day has passed.
    observed = one_store(3, NORMAL).observed
    launching = {r.variant_id: r.launch_day for r in observed.catalog if r.launch_day > MONDAY}
    opened_with = {
        s.variant_id: s.recorded_units
        for s in observed.snapshots
        if s.day == launching.get(s.variant_id)
    }
    assert sum(units > 0 for units in opened_with.values()) > 10


# --- The money ---


def the_money_adds_up(result: RunResult, store_id: str) -> None:
    observed = result.observed.for_store(store_id)
    (settings,) = [s for s in result.manifest.scenario["stores"] if s["store_id"] == store_id]
    cash = settings["source"]["resolved"]["opening_cash_cents"]
    assert cash > 0

    # The money of a sale counts from the day the sale is in the records.
    sales, refunds, posted = Counter(), Counter(), defaultdict(Counter)
    for sale in observed.sales:
        sales[local_day(sale.available_at, settings["timezone"])] += sale.paid_cents
    for back in observed.returns:
        refunds[back.day] += back.refund_cents
    assert sum(refunds.values()) > 0
    for row in observed.postings:
        posted[row.kind][row.day] += row.cents
    received = Counter()
    unit_cost = {row.order_id: row.unit_cost_cents for row in observed.purchase_orders}
    came = units_that_came(result, store_id)
    # The bill is for what came, whatever was typed into the stock system.
    assert any(came[row.delivery_id] != row.received_units for row in observed.receipts)
    for row in observed.receipts:
        received[row.day] += came[row.delivery_id] * unit_cost[row.order_id]

    owed = 0
    assert len(observed.cash) == QUARTER
    for row in observed.cash:
        assert posted["sale"][row.day] == sales[row.day]
        assert posted["refund"][row.day] == refunds[row.day]
        # Only units that came are billed, never the cancelled ones.
        assert posted["invoice"][row.day] == received[row.day]
        cash += sales[row.day] - refunds[row.day] - posted["payment"][row.day]
        owed += received[row.day] - posted["payment"][row.day]
        assert (row.cash_cents, row.payable_cents) == (cash, owed)
        assert row.cash_cents >= 0


@pytest.mark.parametrize("store_id", STORES)
def test_the_money_adds_up_at_every_close(store_id: str) -> None:
    the_money_adds_up(quarter()[0], store_id)


def test_every_invoice_is_paid_at_most_once_in_full_and_not_before_it_is_due() -> None:
    result, _ = quarter()
    paid = 0
    for store_id in STORES:
        postings = result.observed.for_store(store_id).postings
        invoices = {row.reference: row for row in postings if row.kind == "invoice"}
        payments = [row for row in postings if row.kind == "payment"]
        assert len({row.reference for row in payments}) == len(payments)
        for payment in payments:
            invoice = invoices[payment.reference]
            assert payment.cents == invoice.cents
            assert payment.day >= invoice.due_day == invoice.day + timedelta(days=NET_DAYS)
        paid += len(payments)
        assert len({row.reference for row in postings if row.kind == "sale"}) == len(
            result.observed.for_store(store_id).sales
        )
    assert paid > 20


@pytest.mark.parametrize("store_id", STORES)
def test_what_is_on_order_is_what_was_ordered_and_has_not_come_or_been_cancelled(
    store_id: str,
) -> None:
    result, offices = quarter()
    observed = result.observed.for_store(store_id)
    open_units = Counter()
    ordered, settled = defaultdict(list), defaultdict(list)
    for order in observed.purchase_orders:
        ordered[order.day].append(order)
    for row in observed.receipts:
        settled[row.day].append(row)

    came = units_that_came(result, store_id)
    variants = [row.variant_id for row in observed.catalog]
    for offset in range(QUARTER):
        day = MONDAY + offset * DAY
        for order in ordered[day]:
            open_units[order.variant_id] += order.units
        for row in settled[day]:
            open_units[row.variant_id] -= came[row.delivery_id] + row.cancelled_units
        noted = {v: offices[store_id].on_order[day, v] for v in variants}
        assert noted == {v: open_units[v] for v in variants}
    assert any(units > 0 for units in open_units.values())


# --- Prices ---


@pytest.mark.parametrize("store_id", STORES)
def test_every_sale_is_at_the_last_published_price(store_id: str) -> None:
    observed = quarter()[0].observed.for_store(store_id)
    list_price = {row.variant_id: row.list_price_cents for row in observed.catalog}
    price = {variant: (cents, 0) for variant, cents in list_price.items()}
    changes = defaultdict(list)
    for change in observed.price_changes:
        changes[change.day].append(change)
    sales = defaultdict(list)
    for sale in observed.sales:
        sales[sale.day].append(sale)
    for offset in range(QUARTER):
        day = MONDAY + offset * DAY
        for change in changes[day]:
            assert (change.price_cents, change.discount_bps) != price[change.variant_id]
            price[change.variant_id] = (change.price_cents, change.discount_bps)
        for sale in sales[day]:
            assert (sale.paid_cents, sale.discount_bps) == price[sale.variant_id]
    for change in observed.price_changes:
        full = list_price[change.variant_id]
        assert abs(change.price_cents - full * (1 - change.discount_bps / 10_000)) <= 0.5


def test_offers_can_be_turned_off_one_by_one() -> None:
    def discounts(options: WorldOptions) -> set[int]:
        # Store 3 has stale stock on day one, and it first thinks about an offer on day 13.
        changes = one_store(3, options, 5).observed.price_changes
        return {row.discount_bps for row in changes}

    assert discounts(NO_OFFERS) == set()
    assert discounts(NO_BUYING) == set()
    only_markdowns = discounts(WorldOptions(campaigns=False))
    assert only_markdowns
    assert discounts(NORMAL) == only_markdowns
    first = first_campaign_day(SEED, "store-3")
    only_campaigns = one_store(3, WorldOptions(markdowns=False), first + 1).observed.price_changes
    assert only_campaigns
    assert {row.day for row in only_campaigns} == {MONDAY + first * DAY}


# --- Nothing in the past depends on the future, or on another store ---


@pytest.mark.parametrize("index", [0, 1])
def test_the_first_month_of_the_quarter_is_the_one_month_run(index: int) -> None:
    month = one_store(index, NORMAL, MONTH)
    last_day = MONDAY + (MONTH - 1) * DAY
    first_month = rows_of(quarter()[0], f"store-{index}", last_day)
    assert first_month == rows_of(month, f"store-{index}")
    # This holds for the suppliers' plans too, and some of those reach past the month.
    assert any(plan.arrives_day > last_day for plan in first_month["delivery_plans"])


def test_the_same_seed_gives_the_same_rows_whatever_the_order_of_the_batch() -> None:
    again = run(*(world_store(SEED, index, MONDAY, QUARTER) for index in (1, 0)))
    assert again.observed == quarter()[0].observed
    assert again.hidden == quarter()[0].hidden


def test_a_scenario_can_be_run_twice() -> None:
    # The back office keeps books. They have to be empty again at the start of every run.
    scenario = world_store(SEED, 1, MONDAY, 10)
    assert run(scenario) == run(scenario)


# --- Shoppers do not know what is on the shelf ---


def test_with_no_offers_the_same_shoppers_come_to_a_full_store_and_an_empty_one() -> None:
    buying = one_store(0, NO_OFFERS)
    empty = one_store(0, WorldOptions(stock_multiplier=0, buying=False))
    assert empty.observed.sales == ()
    assert buying.observed.receipts
    assert asked(buying) == asked(empty)


def test_requests_only_change_once_a_discount_is_published() -> None:
    # Store 2's shoppers react to a discount. Those of stores 0 and 1 do not, so they would
    # pass this test without it meaning anything.
    assert preferences(SEED, business(SEED, 2)).markdown_response > 0
    options = WorldOptions(markdowns=False)
    days = first_campaign_day(SEED, "store-2") + 5
    offers = one_store(2, options, days)
    plain = one_store(2, replace(options, campaigns=False), days)
    first_discount = min(row.day for row in offers.observed.price_changes)
    assert first_discount > MONDAY
    assert asked(offers, before=first_discount) == asked(plain, before=first_discount)
    assert asked(offers) != asked(plain)


# --- The owner cannot see the shelf ---


def test_orders_follow_the_record_and_not_the_shelf() -> None:
    # Three versions of one store. In the second, the shelf holds 40 more of one variant than
    # the stock system says. In the third the shelf is as it was and the system says 40 more.
    plain = replace(world_store(SEED, 0, MONDAY, MONTH, NO_OFFERS))
    normal = run(plain)
    ordered = Counter(order.variant_id for order in normal.observed.purchase_orders)
    counted = {row.variant_id for row in normal.observed.adjustments}
    ran_out = {row.variant_id for row in normal.hidden.balances if row.physical_units == 0}
    variant = next(v for v, _ in ordered.most_common() if v not in counted | ran_out)
    (opening,) = business_days(plain.store, MONDAY, 1)

    def miscounted(units: int) -> Adjustment:
        return Adjustment("miscount", opening.opens_at, variant, units, "a box in the back")

    more = {**plain.opening_units, variant: plain.opening_units[variant] + 40}
    hidden_box = run(replace(plain, opening_units=more, adjustments=(miscounted(-40),)))
    ghost_box = run(replace(plain, adjustments=(miscounted(40),)))

    def shelf(result: RunResult) -> list[int]:
        return [b.physical_units for b in result.hidden.balances if b.variant_id == variant]

    def orders(result: RunResult) -> list[tuple[str, int]]:
        return [(order.order_id, order.units) for order in result.observed.purchase_orders]

    assert shelf(hidden_box) == [units + 40 for units in shelf(normal)]
    assert orders(hidden_box) == orders(normal)
    assert [row.cash_cents for row in hidden_box.observed.cash] == [
        row.cash_cents for row in normal.observed.cash
    ]
    assert orders(ghost_box) != orders(normal)


# --- What goes wrong ---


@pytest.mark.parametrize("store_id", STORES)
def test_every_return_follows_a_sale_to_a_shopper_who_planned_it(store_id: str) -> None:
    result, _ = quarter()
    observed, hidden = result.observed.for_store(store_id), result.hidden.for_store(store_id)
    sales = {sale.event_id: sale for sale in observed.sales}
    last_day = MONDAY + (QUARTER - 1) * DAY
    planned = {}
    for outcome in hidden.outcomes:
        if outcome.sale_event_id is not None and outcome.return_after_days is not None:
            comes_back = sales[outcome.sale_event_id].day + outcome.return_after_days * DAY
            if comes_back <= last_day:
                planned[outcome.sale_event_id] = (outcome.event_id, comes_back)
    reasons = {row.observed_event_id: row for row in hidden.return_reasons}
    assert len(observed.returns) == len(reasons) == len(planned) > 20
    for back in observed.returns:
        sale, reason = sales[back.sale_id], reasons[back.event_id]
        assert (reason.request_id, back.day) == planned[back.sale_id]
        assert (back.variant_id, back.refund_cents) == (sale.variant_id, sale.paid_cents)
        assert back.restocked == (reason.reason == "unworn")
    assert {back.restocked for back in observed.returns} == {True, False}
    refunded = [(row.day, row.reference) for row in observed.postings if row.kind == "refund"]
    assert sorted(refunded) == sorted((back.day, back.sale_id) for back in observed.returns)


@pytest.mark.parametrize("index", [0, 1])
def test_with_everything_switched_off_the_rows_are_those_of_a_store_without_troubles(
    index: int,
) -> None:
    switched_off = one_store(index, NOTHING_WRONG)
    without = run(replace(world_store(SEED, index, MONDAY, QUARTER), troubles=None))
    assert switched_off.observed == without.observed
    assert switched_off.hidden == without.hidden
    observed, hidden = switched_off.observed, switched_off.hidden
    assert observed.returns == hidden.return_reasons == hidden.losses == hidden.receipt_errors == ()
    # The record is then always right, as it was before anything could go wrong.
    assert {row.delta_units for row in observed.adjustments} == {0}
    assert len(quarter()[0].observed.for_store(f"store-{index}").returns) > 0


@pytest.mark.parametrize(
    ("switch", "tables"),
    [
        ("returns", {"returns", "return_reasons"}),
        ("shrinkage", {"losses"}),
        ("receipt_errors", {"receipt_errors"}),
        ("late_entries", {"late_entries"}),
    ],
)
def test_each_trouble_can_be_switched_off_by_itself(switch: str, tables: set[str]) -> None:
    def filled(result: RunResult) -> set[str]:
        names = {"returns", "return_reasons", "losses", "receipt_errors", "late_entries"}
        logs = (result.observed, result.hidden)
        return {name for name in names for log in logs if getattr(log, name, ())}

    on = one_store(13, NORMAL)
    assert filled(on) == {"returns", "return_reasons", "losses", "receipt_errors", "late_entries"}
    off = one_store(13, replace(NORMAL, **{switch: False}))
    assert filled(on) - filled(off) == tables
    assert reconcile(off.observed, off.hidden) == ()


# Store 2's shoppers react to a discount, those of stores 0 and 1 do not. A markdown follows
# the stock record, so it is off here: with it on, a wrong record can change a price, and the
# price can change what shoppers ask for.
@pytest.mark.parametrize(
    ("index", "options"),
    [(0, NORMAL), (1, NORMAL), (2, WorldOptions(markdowns=False)), (13, NO_OFFERS)],
)
def test_the_same_shoppers_come_whatever_goes_wrong(index: int, options: WorldOptions) -> None:
    off = replace(options, **dict.fromkeys(TROUBLES, False))
    with_troubles, without = one_store(index, options), one_store(index, off)
    assert with_troubles.observed != without.observed
    assert asked(with_troubles) == asked(without)
    assert with_troubles.hidden.traffic != ()
    assert [(t.day, t.visits, t.requests) for t in with_troubles.hidden.traffic] == [
        (t.day, t.visits, t.requests) for t in without.hidden.traffic
    ]


@pytest.mark.parametrize("index", [2, 7, 10, 13, 30])
def test_the_stock_adds_up_in_stores_where_much_goes_wrong(index: int) -> None:
    result = one_store(index, NORMAL)
    observed, hidden = result.observed, result.hidden
    assert hidden.losses and hidden.receipt_errors
    assert reconcile(observed, hidden) == ()
    assert min(row.physical_units for row in hidden.balances) == 0
    # Counting finds real differences now, and still finds nothing most of the time.
    found = [row.delta_units for row in observed.adjustments]
    assert any(units < 0 for units in found)
    assert found.count(0) > len(found) / 2
    assert {row.cause for row in hidden.adjustment_causes} == {"recount"}


def test_a_shopper_can_find_an_empty_shelf_that_the_record_says_is_not_empty() -> None:
    result = one_store(2, NORMAL)
    empty = {(b.day, b.variant_id) for b in result.hidden.balances if b.physical_units == 0}
    ghosts = {
        (s.day, s.variant_id)
        for s in result.observed.snapshots
        if s.recorded_units > 0 and (s.day, s.variant_id) in empty
    }
    assert ghosts
    # Empty at yesterday's close with something on the record, and nothing came in since.
    came = {(row.day, row.variant_id) for row in result.observed.receipts}
    came |= {(row.day, row.variant_id) for row in result.observed.returns}
    disappointed = [
        o
        for o in result.hidden.outcomes
        for day in [date.fromisoformat(o.event_id[:10])]
        if (day - DAY, o.first_choice) in ghosts and (day, o.first_choice) not in came
    ]
    assert disappointed
    assert all(o.fulfilled_variant != o.first_choice for o in disappointed)


def test_a_record_below_zero_is_counted_the_next_morning() -> None:
    observed = one_store(7, NORMAL).observed
    below = [row for row in observed.snapshots if row.recorded_units < 0]
    counts = {(row.day, row.variant_id): row.delta_units for row in observed.adjustments}
    assert below
    for row in below:
        if row.day < MONDAY + (QUARTER - 1) * DAY:
            # The shelf was empty or fuller than that, so the count can only raise the record.
            assert counts[row.day + DAY, row.variant_id] >= -row.recorded_units > 0


def test_what_goes_wrong_in_the_first_month_does_not_depend_on_the_length_of_the_run() -> None:
    month, whole = one_store(13, NORMAL, MONTH), one_store(13, NORMAL)
    assert month.hidden.losses and month.hidden.receipt_errors and month.observed.returns
    last_day = MONDAY + (MONTH - 1) * DAY
    assert rows_of(whole, "store-13", last_day) == rows_of(month, "store-13")


# --- Sales that are keyed in late ---

# Stores with several late days. Store 12 is shut on the day after one of them.
LATE_STORES = (2, 12)


@pytest.mark.parametrize("index", LATE_STORES)
def test_exactly_the_sales_of_a_late_spell_are_late_and_get_in_at_the_next_opening(
    index: int,
) -> None:
    result, scenario = one_store(index, NORMAL), world_store(SEED, index, MONDAY, QUARTER)
    observed = result.observed
    calendar = {row.day: row for row in observed.store_days}
    back_at = {row.sale_id: row.at for row in observed.returns}
    due: dict[str, object] = {}
    spells = 0
    for day in business_days(scenario.store, MONDAY, QUARTER):
        spell = scenario.troubles.late_spell(day)
        if spell is None or not calendar[day.day].is_open:
            continue
        spells += 1
        opening = next(row for d, row in calendar.items() if d > day.day and row.is_open)
        entry = opening.opens_at + spell.entry.after_opening
        for sale in observed.sales:
            if sale.day == day.day and sale.at >= spell.begins_at:
                # Someone who brings the pair back earlier has it keyed in then.
                due[sale.event_id] = min(entry, back_at.get(sale.event_id, entry))
    assert spells >= 3 and len(due) > 10
    late = {
        sale.event_id: sale.available_at for sale in observed.sales if sale.available_at != sale.at
    }
    assert late == due
    made = {sale.event_id: sale.at for sale in observed.sales}
    hidden = result.hidden.late_entries
    assert {row.observed_event_id: (row.at, row.entered_at) for row in hidden} == {
        name: (made[name], entered) for name, entered in late.items()
    }
    assert len(hidden) == len(late)


@pytest.mark.parametrize("index", LATE_STORES)
def test_with_late_sales_the_stock_and_the_money_add_up_and_each_is_posted_once(
    index: int,
) -> None:
    result = one_store(index, NORMAL)
    observed = result.observed
    assert result.hidden.late_entries
    assert reconcile(observed, result.hidden) == ()
    the_money_adds_up(result, f"store-{index}")

    zone = observed.stores[0].timezone
    booked = {row.reference: row.day for row in observed.postings if row.kind == "sale"}
    assert len(booked) == sum(row.kind == "sale" for row in observed.postings)
    last_day = MONDAY + (QUARTER - 1) * DAY
    entered = {sale.event_id: local_day(sale.available_at, zone) for sale in observed.sales}
    assert booked == {name: day for name, day in entered.items() if day <= last_day}
    late = [sale for sale in observed.sales if booked.get(sale.event_id, sale.day) != sale.day]
    assert len(late) == len(result.hidden.late_entries)


@pytest.mark.parametrize("index", LATE_STORES)
def test_no_moment_shows_a_row_about_another_one_that_is_not_there_yet(index: int) -> None:
    observed = one_store(index, NORMAL).observed
    entered = {sale.event_id: sale.available_at for sale in observed.sales}
    ordered = {order.order_id: order.available_at for order in observed.purchase_orders}
    booked = [row for row in observed.postings if row.kind in ("sale", "refund")]
    assert observed.returns and booked and observed.receipts
    assert all(entered[back.sale_id] <= back.available_at for back in observed.returns)
    assert all(entered[row.reference] <= row.available_at for row in booked)
    assert all(ordered[box.order_id] <= box.available_at for box in observed.receipts)
    # An invoice names the delivery it is for, and a payment the invoice.
    came = {f"receipt/{box.delivery_id}": box.available_at for box in observed.receipts}
    bills = [row for row in observed.postings if row.kind in ("invoice", "payment")]
    assert bills
    assert all(came[b.reference.split("/", 1)[1]] <= b.available_at for b in bills)
    billed = {row.reference: row.available_at for row in bills if row.kind == "invoice"}
    assert all(billed[b.reference] <= b.available_at for b in bills)


def one_second_after_each_opening(observed: ObservedLog) -> list[datetime]:
    return [row.opens_at + timedelta(seconds=1) for row in observed.store_days]


@pytest.mark.parametrize("index", LATE_STORES)
def test_just_after_an_opening_the_numbers_of_the_records_have_no_gap(index: int) -> None:
    observed = one_store(index, NORMAL).observed
    numbered = [
        (row.sequence, row.available_at)
        for table in fields(observed)
        if table.name not in ("stores", "store_days")  # these have numbers of their own
        for row in getattr(observed, table.name)
    ]
    waiting = 0
    for cutoff in one_second_after_each_opening(observed):
        seen = {number for number, available_at in numbered if available_at < cutoff}
        assert max(seen) == len(seen), cutoff
        waiting += any(sale.at < cutoff <= sale.available_at for sale in observed.sales)
    # On some of those mornings there were sales to give away.
    assert waiting >= 3


@pytest.mark.parametrize("index", [2, 6, 13, 26])
def test_a_count_follows_from_the_shelf_and_the_rows_of_that_moment(index: int) -> None:
    """The owner counts at the opening: the shelf of the night before and this morning's boxes,
    against the closing record of the night before and what was typed in for the boxes."""
    result = one_store(index, NORMAL)
    observed, hidden = result.observed, result.hidden
    record = {(s.day, s.variant_id): s.recorded_units for s in observed.snapshots}
    shelf = {(b.day, b.variant_id): b.physical_units for b in hidden.balances}
    came = units_that_came(result, f"store-{index}")
    for box in observed.receipts:
        # A box is there before anyone counts. Put it with the night before.
        night = (box.day - DAY, box.variant_id)
        if night in record:
            record[night] += box.received_units
            shelf[night] += came[box.delivery_id]
    at_the_opening = Counter(
        (local_day(sale.available_at, observed.stores[0].timezone) - DAY, sale.variant_id)
        for sale in observed.sales
        if sale.available_at in {day.opens_at for day in observed.store_days}
    )
    checked = 0
    for count in observed.adjustments:
        night = (count.day - DAY, count.variant_id)
        if night in record:
            known = record[night] - at_the_opening[night]
            assert count.delta_units == shelf[night] - known, count
            checked += 1
    assert checked > 10
    # Store 6 counts something on a morning on which a sale of it is not keyed in yet.
    before_an_entry = [
        count
        for count in observed.adjustments
        for sale in observed.sales
        if sale.variant_id == count.variant_id and sale.at < count.at < sale.available_at
    ]
    assert before_an_entry or index != 6


def test_a_late_sale_waits_while_the_store_is_shut() -> None:
    observed = one_store(12, NORMAL).observed
    shut = {row.day for row in observed.store_days if not row.is_open}
    waited = {
        (sale.day, local_day(sale.available_at, observed.stores[0].timezone))
        for sale in observed.sales
        if sale.day + DAY in shut and sale.available_at != sale.at
    }
    assert waited == {(date(2026, 2, 4), date(2026, 2, 6))}


def test_only_late_sales_and_counts_move_the_record_away_from_the_shelf() -> None:
    """With nothing lost and no delivery typed wrong, the record and the shelf part in two ways.

    A sale that still has to be keyed in leaves the record one too high. A count writes the
    difference it finds into the record. Counting while a sale waits takes that unit off, the
    entry takes it off again, and the record stays too low until the next count.
    """
    options = replace(NORMAL, shrinkage=False, receipt_errors=False)
    result = one_store(2, options)
    entries = result.hidden.late_entries
    counts = result.observed.adjustments
    shelf = {(b.day, b.variant_id): b.physical_units for b in result.hidden.balances}
    too_high = 0
    for evening in result.observed.snapshots:
        item = evening.variant_id
        waiting = sum(e.variant_id == item and e.at <= evening.at < e.entered_at for e in entries)
        counted = sum(c.delta_units for c in counts if c.variant_id == item and c.at <= evening.at)
        assert evening.recorded_units - shelf[evening.day, item] == waiting + counted, evening
        too_high += waiting
    assert len(entries) > 10
    assert too_high >= len(entries)


# The day after the first of these the store is open, and after the second it is shut.
@pytest.mark.parametrize(("index", "last_day"), [(2, date(2026, 2, 7)), (12, date(2026, 2, 4))])
def test_a_run_that_ends_on_a_late_day_is_the_first_part_of_a_longer_one(
    index: int, last_day: date
) -> None:
    whole = one_store(index, NORMAL).observed
    short = one_store(index, NORMAL, (last_day - MONDAY).days + 1).observed
    over = short.store_days[-1].closes_at + timedelta(seconds=1)
    for cutoff in (*one_second_after_each_opening(short), over):
        seen, expected = short.visible_before(cutoff), whole.visible_before(cutoff)
        for table in fields(seen):
            assert getattr(seen, table.name) == getattr(expected, table.name), (table.name, cutoff)
    # The sales that wait at the end are keyed in when they are in the longer run.
    entered = {sale.at: sale.available_at for sale in whole.sales}
    waiting = [sale for sale in short.sales if sale.available_at > over]
    assert waiting
    assert all(entered[sale.at] == sale.available_at for sale in waiting)


def test_without_late_entries_every_row_is_there_the_moment_it_happens() -> None:
    result = one_store(2, replace(NORMAL, late_entries=False))
    for table in fields(result.observed):
        assert all(row.available_at == row.at for row in getattr(result.observed, table.name))
    assert result.hidden.late_entries == ()
    assert late_day_chance(SEED, "store-2") > 0


@pytest.mark.parametrize("index", LATE_STORES)
def test_late_entries_alone_never_change_what_shoppers_ask_for(index: int) -> None:
    # Without markdowns. With them, a record that is a day behind can move a price.
    options = WorldOptions(markdowns=False)
    late, on_time = (
        one_store(index, options),
        one_store(index, replace(options, late_entries=False)),
    )
    assert late.observed.cash != on_time.observed.cash
    assert asked(late) == asked(on_time)


# --- Closed days ---

# Stores that are shut on at least one day of the quarter.
SHUT_STORES = (2, 6, 13)


@pytest.mark.parametrize("index", SHUT_STORES)
def test_nobody_buys_returns_or_steals_on_a_closed_day(index: int) -> None:
    result = one_store(index, NORMAL)
    observed, hidden = result.observed, result.hidden
    shut = {row.day for row in observed.store_days if not row.is_open}
    assert shut
    assert shut == {
        day
        for day in world_store(SEED, index, MONDAY, QUARTER).closed_days
        if day in calendar_days()
    }
    for rows in (observed.sales, observed.returns, hidden.losses):
        assert rows and not shut & {row.day for row in rows}
    assert {row.visits for row in hidden.traffic if row.day in shut} == {0}


def calendar_days() -> set[date]:
    return {MONDAY + n * DAY for n in range(QUARTER)}


def test_a_return_planned_for_a_closed_day_is_made_on_the_next_open_one() -> None:
    moved = 0
    for index in SHUT_STORES:
        result = one_store(index, NORMAL)
        open_days = [row.day for row in result.observed.store_days if row.is_open]
        sold_on = {sale.event_id: sale.day for sale in result.observed.sales}
        came_back = {back.sale_id: back.day for back in result.observed.returns}
        expected = {}
        for o in result.hidden.outcomes:
            if o.sale_event_id is not None and o.return_after_days is not None:
                planned = sold_on[o.sale_event_id] + o.return_after_days * DAY
                day = next((day for day in open_days if day >= planned), None)
                if day is not None:
                    expected[o.sale_event_id] = day
                    moved += day != planned
        assert came_back == expected
    assert moved > 0


def test_the_runtime_and_the_shoppers_know_the_same_closed_days_for_a_year() -> None:
    found = 0
    for index in (0, 1, 2, 3, 7, 13):
        scenario, store = world_store(SEED, index, MONDAY, 365), business(SEED, index)
        for day in business_days(store, MONDAY, 365):
            closed = day.day in scenario.closed_days
            assert closed == conditions(SEED, store, day.day).closed
            if closed:
                assert scenario.demand.requests_for(day, {}) == DayDemand(visits=0)
                found += 1
    assert found > 5


def test_a_busy_store_has_a_day_without_visitors_only_when_it_is_shut() -> None:
    # The other way round: what the demand source shows, against what the runtime was told.
    scenario = world_store(SEED, 2, MONDAY, 365)
    assert scenario.store.weekly_visits > 1000
    days = business_days(scenario.store, MONDAY, 365)
    empty = {day.day for day in days if scenario.demand.requests_for(day, {}).visits == 0}
    assert empty == scenario.closed_days & {day.day for day in days} != set()


def test_a_store_never_closes_when_the_conditions_of_the_world_are_off() -> None:
    options = WorldOptions(conditions=False)
    for index in SHUT_STORES:
        assert world_store(SEED, index, MONDAY, 365, options).closed_days == frozenset()


def test_the_closed_days_reach_to_the_first_opening_after_the_run() -> None:
    store = business(SEED, 30)  # shut twice in the quarter, with one day in between
    whole = closed_days(SEED, store, MONDAY, 365, NORMAL)
    # Run lengths that end just before a closed day, on it, and just after.
    for last in sorted(whole)[:3]:
        for shift in (-1, 0, 1):
            days = (last - MONDAY).days + 1 + shift
            end = MONDAY + days * DAY
            while end in whole:
                end += DAY
            known = closed_days(SEED, store, MONDAY, days, NORMAL)
            assert known == {day for day in whole if day < end}
    # So a late sale on the last day of a short run gets the time it has in a longer one.
    assert world_store(SEED, 30, MONDAY, 52).closed_days == {date(2026, 2, 26)}


# --- Saved and read back ---


def test_a_quarter_survives_the_disk(tmp_path: Path) -> None:
    # Between them these two have a row for every table: store 3 puts orders off, 2 has the rest.
    scenarios = [world_store(SEED, index, MONDAY, QUARTER) for index in (2, 3)]
    result = run(*scenarios)
    streamed = run_to_disk(
        run_id="run-1", seed=SEED, scenarios=scenarios, root=tmp_path / "a", code_revision="test"
    )
    for log, read in ((result.observed, read_observed), (result.hidden, read_hidden)):
        # These tables come with a setting. The tests of range_drops, level_shelves, fixed_costs,
        # lost_shoppers, patient_shoppers and lasting_loss each save and read their own.
        with_a_setting = {
            "range_drops",
            "clearances",
            "owner_cancellations",
            "closings",
            "stayed_home",
            "won_back",
        }
        with_a_setting |= {
            "lasting_losses",
            "shopper_kinds",
            "tried_on",
            "unspoken_wishes",
            "not_on_the_wall",
            "waiting_shoppers",
            "supplier_answers",
            "supplier_endings",  # test_sim_world_ends_it.py has a run with these
            "rescue_steps",  # test_sim_world_rescues.py saves and reads a run with these
            "wrong_rings",  # and test_sim_world_wrong_rings.py one with these
            "wrong_boxes",  # and test_sim_world_wrong_boxes.py one with these
            "orders_too_small",  # and test_sim_world_smallest_order.py one with these
            "hits_again",  # and test_sim_world_hits_again.py one with these
            "price_list_changes",  # and test_sim_world_price_rises.py one with these
            # With stock_costs, with owner_hears, and with an adviser.
            "walked_out",
            "write_offs",  # and test_sim_world_writes_off.py one with these
            "request_notes",
            "advice_given",
            "supplier_offers",  # and test_sim_world_closeouts.py one with these
            "brand_deals",  # and test_sim_world_brand_deals.py one with these
            "passed_over",  # and test_sim_world_small_rules.py one with these
            # and test_sim_world_staff.py one with these six
            "shifts",
            "not_served",
            "helped",
            "employees",
            "waiting_boxes",
            "markdown_coins",
            "owner_evenings",
        }
        names = {table.name for table in fields(log)} - with_a_setting
        assert all(getattr(log, name) for name in names), "every table has rows"
        assert read(streamed) == log
    saved_whole = write_run(result, tmp_path / "b")
    assert run_fingerprint(streamed) == run_fingerprint(saved_whole)


# --- The interim values ---


def test_supplier_terms_belong_to_the_supplier_and_the_seed() -> None:
    names = [f"supplier-{n}" for n in range(200)]
    drawn = [supplier_terms(SEED, name) for name in names]
    assert drawn == [supplier_terms(SEED, name) for name in names]
    assert drawn != [supplier_terms(SEED + 1, name) for name in names]
    assert {terms.lead_days for terms in drawn} == {7, 14, 28}
    assert {terms.pack for terms in drawn} == {1, 6, 12}


def test_opening_cash_is_worked_out_from_the_catalogs_opening_stock() -> None:
    rows = catalog(SEED, business(SEED, 0), MONDAY)[:2]
    two = tuple(
        replace(row, opening_units=units, cost_cents=1000, price_cents=2600)
        for row, units in zip(rows, (3, 2), strict=True)
    )
    # Half of 5 units at a cost of 1000, and 4 of 13 weeks' worth of 5 units at 2600.
    assert opening_cash_cents(two) == 2500 + 4000
    # Asking "what if the shelves had been empty?" changes the shelves and not the bank.
    empty = world_store(SEED, 0, MONDAY, 1, WorldOptions(stock_multiplier=0))
    normal = world_store(SEED, 0, MONDAY, 1)
    assert empty.source["resolved"] == normal.source["resolved"]
    cash = normal.source["resolved"]["opening_cash_cents"]
    assert empty.back_office.book.cash_cents == normal.back_office.book.cash_cents == cash


def test_the_source_records_every_interim_setting_and_only_of_what_is_on() -> None:
    def interim_of(options: WorldOptions) -> dict[str, object]:
        return world_store(SEED, 0, MONDAY, 1, options).source["interim"]

    interim = interim_of(NORMAL)
    assert interim["net_days"] == 30
    assert interim["campaign_review_days"] == 28
    assert interim["first_campaign_day"] == first_campaign_day(SEED, "store-0")
    assert interim["recount_rest_days"] == 28
    # The world draws these two now, so they are not the runtime's stand-ins any more.
    assert not {"opening_cash_cents", "supplier_terms"} & set(interim)
    assert interim["returns"]["sellable_share"] == SELLABLE_SHARE
    chance = daily_loss_chance(SEED, "store-0")
    assert interim["shrinkage"]["daily_loss_chance_per_unit"] == chance in LOSS_CHANCES
    assert interim["receipt_errors"]["chance_per_delivery"] == RECEIPT_ERROR_CHANCE
    assert interim["late_entries"]["late_day_chance"] == late_day_chance(SEED, "store-0")

    # What goes wrong does not depend on the owner, and the owner's settings not on that.
    owner = {name: value for name, value in interim.items() if name not in TROUBLES}
    assert interim_of(NOTHING_WRONG) == owner
    assert set(interim_of(NO_BUYING)) == {"note", *TROUBLES}
    for name in TROUBLES:
        assert set(interim) - set(interim_of(replace(NORMAL, **{name: False}))) == {name}
    nothing = world_store(SEED, 0, MONDAY, 1, replace(NOTHING_WRONG, buying=False))
    assert "interim" not in nothing.source
    assert nothing.back_office is None


# --- The owner's rules, one evening at a time ---


@dataclass
class WrittenView:
    """What the owner sees, written by hand."""

    recorded: Mapping[str, int] = field(default_factory=dict)
    sold: Mapping[tuple[str, date], int] = field(default_factory=dict)

    def recorded_units(self, variant_id: str) -> int:
        return self.recorded.get(variant_id, 0)

    def units_sold(self, variant_id: str, first_day: date, last_day: date) -> int:
        return sum(
            units
            for (variant, day), units in self.sold.items()
            if variant == variant_id and first_day <= day <= last_day
        )

    def last_sale_day(self, variant_id: str) -> date | None:
        return max((day for variant, day in self.sold if variant == variant_id), default=None)

    def sales_on(self, day: date) -> tuple[ObservedSale, ...]:
        return ()

    def sales_entered_since(self, moment: datetime) -> tuple[ObservedSale, ...]:
        return ()

    def returns_on(self, day: date) -> tuple[ObservedReturn, ...]:
        return ()

    def heard_on(self, day: date) -> tuple[str, ...]:
        return ()


def small_office(launch: date, **changes: object) -> tuple[WorldBackOffice, Variant]:
    """Store 1's back office with one variant to look after, and plenty of cash."""
    store = business(SEED, 1)
    row = replace(catalog(SEED, store, MONDAY)[0], launch=launch, cost_cents=1000, price_cents=2600)
    settings = {"markdowns": True, "campaigns": False, "opening_cash": 1_000_000, **changes}
    office = WorldBackOffice(
        seed=SEED,
        store_id=store.store_id,
        currency=store.currency,
        first_day=MONDAY,
        rows=(row,),
        **settings,
    )
    return office, row


def days_from(first: date, count: int) -> tuple[BusinessDay, ...]:
    return business_days(business(SEED, 1), first, count)


def test_the_review_is_given_the_record_the_last_28_days_and_the_open_orders(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    lines: list[Line] = []
    money: list[dict[str, int]] = []

    def watched(
        seed: int, store_id: str, day: date, given: list[Line], policy: Buyer, **cents: int
    ) -> Plan:
        lines.extend(given)
        money.append(cents)
        return plan(seed, store_id, day, given, Buyer(1, 0, 1, 0), **cents)

    monkeypatch.setattr(assembly_back_office, "plan", watched)
    office, row = small_office(launch=MONDAY - 10 * DAY)
    today, tomorrow = days_from(MONDAY + 40 * DAY, 2)
    sold = {(row.variant_id, today.day - n * DAY): units for n, units in ((1, 9), (27, 5), (28, 7))}
    view = WrittenView({row.variant_id: 3}, sold)

    evening = office.evening(today, view)
    office.evening(tomorrow, view)
    first, second = lines
    seen = first.visible
    assert (seen.recorded, seen.on_order, seen.sold_28d, seen.days_since_sale) == (3, 0, 14, 1)
    assert (seen.as_of, seen.budget_cents) == (today.day, 1_000_000)
    assert first.announced_launch is None
    assert first.terms.unit_cents == 1000

    (order,) = evening.orders
    assert second.visible.on_order == order.units > 0
    assert (second.visible.sold_28d, second.visible.days_since_sale) == (9, 2)
    assert money == [
        {"cash_cents": 1_000_000, "due_cents": 0, "reserved_cents": 0},
        {
            "cash_cents": 1_000_000,
            "due_cents": 0,
            "reserved_cents": order.units * 1000,
        },
    ]


def test_a_variant_that_never_sold_has_waited_since_its_launch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    lines: list[Line] = []

    def watched(
        seed: int, store_id: str, day: date, given: list[Line], *_: object, **__: int
    ) -> Plan:
        lines.extend(given)
        return Plan(0, 0, (), (), (), ())

    monkeypatch.setattr(assembly_back_office, "plan", watched)
    old, _ = small_office(launch=MONDAY - 50 * DAY)
    new, _ = small_office(launch=MONDAY + 3 * DAY)
    today, *_, later = days_from(MONDAY, 6)
    for office, day in ((old, today), (new, today), (new, later)):
        office.evening(day, WrittenView())
    assert [line.visible.days_since_sale for line in lines] == [50, 0, 2]
    assert [line.announced_launch for line in lines] == [None, MONDAY + 3 * DAY, MONDAY + 3 * DAY]


def cancels_everything(
    seed: int, supplier_id: str, order: Order, **_: object
) -> tuple[Fulfillment, ...]:
    return deliveries(seed, supplier_id, order, override=Disruption(0, shutdown=True))


def sends_everything(
    seed: int, supplier_id: str, order: Order, **_: object
) -> tuple[Fulfillment, ...]:
    return (Fulfillment(f"{order.order_id}/final", order.promised, order.units, 0),)


@pytest.mark.parametrize(
    ("supplier", "first_buys"), [(cancels_everything, 4), (sends_everything, 1)]
)
def test_a_first_buy_is_made_again_only_after_all_of_it_was_cancelled(
    monkeypatch: pytest.MonkeyPatch,
    supplier: Callable[..., tuple[Fulfillment, ...]],
    first_buys: int,
) -> None:
    monkeypatch.setattr(assembly_back_office, "deliveries", supplier)
    office, row = small_office(launch=MONDAY + 5 * DAY)
    lead = timedelta(days=supplier_terms(SEED, row.supplier_id).lead_days)
    orders, received = [], 0
    for day in days_from(MONDAY, 3 * lead.days + 1):
        morning = office.morning(day, WrittenView())
        received += sum(delivery.received for delivery in morning.deliveries)
        # Whatever came is gone again by the evening, without a sale: the shelf looks as empty
        # as before the first buy. That must not start another one.
        orders += office.evening(day, WrittenView()).orders
    # Each try waits for the supplier's answer to the one before. That is after the launch by
    # then, so the owner has to be able to buy a launch in late.
    assert [order.placed_day for order in orders] == [MONDAY + n * lead for n in range(first_buys)]
    assert (received > 0) == (supplier is sends_everything)


def test_a_bill_waits_until_the_cash_covers_it_and_is_then_paid_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(assembly_back_office, "deliveries", sends_everything)
    monkeypatch.setattr(assembly_back_office, "buyer", lambda *_, **__: Buyer(1, 0, 1, 0))
    office, row = small_office(launch=MONDAY + 5 * DAY)
    terms = supplier_terms(SEED, row.supplier_id)
    bill = terms.pack * 1000
    due = MONDAY + timedelta(days=terms.lead_days + NET_DAYS)
    rich_again = due + 3 * DAY
    paid = []
    for day in days_from(MONDAY, terms.lead_days + NET_DAYS + 6):
        office.morning(day, WrittenView())
        if day.day == due - DAY:
            office.book.cash_cents = bill - 1  # one cent short
        if day.day == rich_again:
            office.book.cash_cents = bill
        evening = office.evening(day, WrittenView())
        paid += [(day.day, p.cents) for p in evening.postings if p.kind == "payment"]
        if due <= day.day < rich_again:
            assert (evening.cash_cents, evening.payable_cents) == (bill - 1, bill)
    assert paid == [(rich_again, bill)]
    assert (evening.cash_cents, evening.payable_cents) == (0, 0)


def test_a_markdown_starts_the_next_morning_and_ends_when_the_record_reaches_zero(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    office, row = small_office(launch=MONDAY - 100 * DAY)

    def proposes_once(seed: int, store_id: str, day: date, *_: object, **__: int) -> Plan:
        cuts = ((row.variant_id, 2500),) if day == MONDAY else ()
        return Plan(0, 0, (), (), (row.variant_id,) if day == MONDAY else (), cuts)

    monkeypatch.setattr(assembly_back_office, "plan", proposes_once)
    prices, counts = [], []
    for day, left in zip(days_from(MONDAY, 5), (4, 4, 1, 0, 6), strict=True):
        view = WrittenView({row.variant_id: left})
        morning = office.morning(day, view)
        prices.append((morning.price_cents[row.variant_id], dict(morning.discount_bps)))
        counts.append(morning.recounts)
        office.evening(day, view)
    cheap = (1950, {row.variant_id: 2500})
    assert prices == [(2600, {}), cheap, cheap, cheap, (2600, {})]
    # What the review wants counted is counted the next morning, once.
    assert counts == [(), (row.variant_id,), (), (), ()]


def test_an_offer_is_considered_every_28_days_whatever_the_buying_review(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    drawn = []

    def one_day_offer(
        seed: int, store_id: str, start: date, rows: tuple[Variant, ...], **_: object
    ) -> Campaign:
        drawn.append(start)
        return Campaign(store_id, start, start, start + DAY, 1500)

    monkeypatch.setattr(assembly_back_office, "campaign", one_day_offer)
    # This owner reviews the buying every day. Offers must not follow that.
    monkeypatch.setattr(assembly_back_office, "buyer", lambda *_, **__: Buyer(1, 0, 1, 0))
    office, row = small_office(launch=MONDAY - 10 * DAY, campaigns=True)
    on_offer = []
    for day in days_from(MONDAY, 70):
        if office.morning(day, WrittenView()).discount_bps == {row.variant_id: 1500}:
            on_offer.append(day.day)
        office.evening(day, WrittenView())
    first = MONDAY + first_campaign_day(SEED, "store-1") * DAY
    # It starts on the morning it is drawn, so a one-day offer is seen.
    assert drawn == on_offer == [first + 28 * n * DAY for n in range(len(drawn))]
    assert len(drawn) in (2, 3)


def test_stores_do_not_all_consider_their_offers_on_the_same_day() -> None:
    first_days = {first_campaign_day(SEED, f"store-{index}") for index in range(40)}
    assert first_days <= set(range(1, CAMPAIGN_REVIEW_DAYS + 1))
    assert len(first_days) > 10
    assert first_campaign_day(SEED, "store-0") == first_campaign_day(SEED, "store-0")


def test_a_variant_that_was_counted_rests_for_28_days_unless_its_record_is_below_zero(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    office, row = small_office(launch=MONDAY - 100 * DAY)

    def always_asks(seed: int, store_id: str, day: date, *_: object, **__: int) -> Plan:
        return Plan(0, 0, (), (), (row.variant_id,), ())

    monkeypatch.setattr(assembly_back_office, "plan", always_asks)
    counted = []
    for number, day in enumerate(days_from(MONDAY, 70)):
        # On the 40th evening the record is below zero, which cannot wait.
        view = WrittenView({row.variant_id: -1 if number == 39 else 4})
        if office.morning(day, view).recounts:
            counted.append(number)
        office.evening(day, view)
    # A count is a count: the forced one starts the rest again.
    assert counted == [1, 29, 40, 68]


def test_the_back_office_fits_the_interface_the_runtime_asks_for() -> None:
    office: BackOffice | None = world_store(SEED, 0, MONDAY, 1).back_office
    assert isinstance(office, WorldBackOffice)
    assert office.policy == buyer(SEED, "store-0", allowance_floor=True)
    assert office.fresh() is not office


# --- How many of the last 28 days a variant was in stock ---


def note_in_stock_days(
    monkeypatch: pytest.MonkeyPatch, *, orders: bool = False
) -> dict[tuple[date, str], int | None]:
    """The in-stock days the buying policy is told, by evening and variant.

    It fills up while a store runs. Without orders the owner never does anything, so that a
    test can write the whole stock record by hand.
    """
    told: dict[tuple[date, str], int | None] = {}

    def watched(
        seed: int, store_id: str, day: date, given: list[Line], policy: Buyer, **cents: int
    ) -> Plan:
        told.update(
            {(day, line.visible.variant_id): line.visible.in_stock_days_28d for line in given}
        )
        if not orders:
            return Plan(0, 0, (), (), (), ())
        return plan(seed, store_id, day, given, policy, **cents)

    monkeypatch.setattr(assembly_back_office, "plan", watched)
    return told


# The 40th evening of a run looks back on the evenings with the numbers 12 to 39.
@pytest.mark.parametrize(
    ("in_stock", "expected"),
    [
        (range(12, 20), 8),
        (range(32, 40), 8),
        (range(0, 40), 28),
        (range(0, 0), 0),
        (range(0, 12), 0),
        ((12, 20, 39), 3),
    ],
    ids=["the first 8", "the last 8", "always", "never", "only before the 28 days", "now and then"],
)
def test_the_policy_is_told_on_how_many_of_the_last_28_evenings_there_was_stock(
    monkeypatch: pytest.MonkeyPatch, in_stock: Sequence[int], expected: int
) -> None:
    told = note_in_stock_days(monkeypatch)
    office, row = small_office(launch=MONDAY - 10 * DAY)
    # A sale every day, also on days that end empty. Days with sales are not what is counted.
    sold = {(row.variant_id, MONDAY + n * DAY): 1 for n in range(40)}
    for number, day in enumerate(days_from(MONDAY, 40)):
        # A record below zero is not stock either.
        units = 1 + number if number in in_stock else -(number % 2)
        office.evening(day, WrittenView({row.variant_id: units}, sold))
    assert told[MONDAY + 39 * DAY, row.variant_id] == expected


def test_in_the_first_27_evenings_of_a_run_the_evenings_so_far_are_counted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A run has no sales before its first day, so the sales the owner sees are those of the
    # evenings it has seen. Dividing them by 28 would make every item look slow for a month.
    told = note_in_stock_days(monkeypatch)
    office, row = small_office(launch=MONDAY - 10 * DAY)
    for day in days_from(MONDAY, 30):
        office.evening(day, WrittenView({row.variant_id: 2}))
    assert list(told.values()) == [*range(1, 28), 28, 28, 28]


def test_an_empty_evening_in_the_first_weeks_of_a_run_is_not_counted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    told = note_in_stock_days(monkeypatch)
    office, row = small_office(launch=MONDAY - 10 * DAY)
    for number, day in enumerate(days_from(MONDAY, 10)):
        office.evening(day, WrittenView({row.variant_id: 2 if number < 5 else 0}))
    assert list(told.values()) == [1, 2, 3, 4, 5, 5, 5, 5, 5, 5]


def test_an_owner_who_starts_in_the_middle_of_the_sales_does_not_guess(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The records hold a sale from the day before this owner's first evening. Whether there
    # was stock on the evenings before its first, it cannot know.
    told = note_in_stock_days(monkeypatch)
    office, row = small_office(launch=MONDAY - 10 * DAY)
    sold = {(row.variant_id, MONDAY + 9 * DAY): 1}
    for day in days_from(MONDAY + 10 * DAY, 30):
        office.evening(day, WrittenView({row.variant_id: 2}, sold))
    # The number comes once the owner has seen all 28 evenings itself.
    assert list(told.values()) == [None] * 27 + [28, 28, 28]


def test_an_owner_who_missed_an_evening_does_not_guess(monkeypatch: pytest.MonkeyPatch) -> None:
    told = note_in_stock_days(monkeypatch)
    office, row = small_office(launch=MONDAY - 10 * DAY)
    for number, day in enumerate(days_from(MONDAY, 60)):
        if number != 30:
            office.evening(day, WrittenView({row.variant_id: 2}))
    without = {(day - MONDAY).days for (day, _), days in told.items() if days is None}
    # The number is back once the missing evening is more than 28 days ago.
    assert without == set(range(31, 58))


def test_stock_that_waits_for_its_launch_is_not_stock_on_offer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The first buy is in the store five days before the launch. Nobody could buy it yet.
    told = note_in_stock_days(monkeypatch)
    office, row = small_office(launch=MONDAY + 20 * DAY)
    for number, day in enumerate(days_from(MONDAY, 48)):
        office.evening(day, WrittenView({row.variant_id: 6 if number >= 15 else 0}))
    seen = [told[MONDAY + n * DAY, row.variant_id] for n in (27, 28, 46, 47)]
    assert seen == [8, 9, 27, 28]


def test_a_new_run_starts_with_no_memory_of_the_shelves(monkeypatch: pytest.MonkeyPatch) -> None:
    told = note_in_stock_days(monkeypatch)
    office, row = small_office(launch=MONDAY - 10 * DAY)
    *evenings, next_evening = days_from(MONDAY, 41)
    for day in evenings:
        office.evening(day, WrittenView({row.variant_id: 2}))
    # Asked about the very next evening, the old owner knows 28 days and the new one knows one.
    view = WrittenView({row.variant_id: 2})
    for owner, expected in ((office.fresh(), 1), (office, 28)):
        owner.evening(next_evening, view)
        assert told[next_evening.day, row.variant_id] == expected


def store_with_one_variant(
    units: int, days: int, sold_on: Sequence[int] = (), **changes: object
) -> tuple[StoreScenario, str]:
    """Store 1 with one variant, a shopper at noon on some days, and an owner who watches."""
    office, row = small_office(launch=MONDAY - 10 * DAY)
    noon = {number: day.opens_at for number, day in enumerate(days_from(MONDAY, days))}
    scenario = StoreScenario(
        store=business(SEED, 1),
        first_day=MONDAY,
        days=days,
        opening_units={row.variant_id: units},
        price_cents={row.variant_id: row.price_cents},
        requests=tuple(
            Request(f"r{number}", noon[number] + timedelta(hours=2), row.variant_id)
            for number in sold_on
        ),
        back_office=office,
        **changes,
    )
    return scenario, row.variant_id


def test_a_closed_day_counts_with_what_the_record_says_that_evening(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    told = note_in_stock_days(monkeypatch)
    # In stock on days 0 to 9, day 5 being a closed one. Day 15 is closed too, and on that day
    # someone puts a unit on the record. It is sold on day 17.
    shut = frozenset(MONDAY + n * DAY for n in (5, 15))
    opens = days_from(MONDAY, 28)[15].opens_at
    scenario, variant = store_with_one_variant(
        1,
        28,
        sold_on=(10, 17),
        closed_days=shut,
        adjustments=(Adjustment("found", opens + timedelta(hours=1), "", 1, "a box in the back"),),
    )
    found = tuple(replace(change, variant_id=variant) for change in scenario.adjustments)
    result = run(replace(scenario, adjustments=found))
    closing = [row.recorded_units for row in result.observed.snapshots]
    assert closing == [1] * 10 + [0] * 5 + [1, 1] + [1] * 11
    assert told[MONDAY + 27 * DAY, variant] == 23


def test_a_late_sale_leaves_its_day_in_stock_as_the_record_showed_that_evening(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    told = note_in_stock_days(monkeypatch)
    # The last unit goes on day 3 and is keyed in on day 4. On the evening of day 3 the record
    # still said 1, and nobody changes that afterwards.
    late = {"r3": LateEntry(timedelta(minutes=30), "written on paper")}
    for entries, in_stock in ((late, 4), ({}, 3)):
        scenario, variant = store_with_one_variant(1, 28, sold_on=(3,), late_entries=entries)
        result = run(scenario)
        assert [row.physical_units for row in result.hidden.balances] == [1] * 3 + [0] * 25
        assert told[MONDAY + 27 * DAY, variant] == in_stock


@pytest.mark.parametrize(
    ("shelf", "record", "expected"), [(0, 5, 28), (5, 0, 0)], ids=["ghost stock", "a hidden box"]
)
def test_the_in_stock_days_follow_the_record_and_never_the_shelf(
    monkeypatch: pytest.MonkeyPatch, shelf: int, record: int, expected: int
) -> None:
    told = note_in_stock_days(monkeypatch)
    scenario, variant = store_with_one_variant(shelf, 28)
    (opening,) = days_from(MONDAY, 1)
    wrong = Adjustment("typo", opening.opens_at, variant, record - shelf, "typed in wrong")
    result = run(replace(scenario, adjustments=(wrong,)))
    assert {row.physical_units for row in result.hidden.balances} == {shelf}
    assert {row.recorded_units for row in result.observed.snapshots} == {record}
    assert told[MONDAY + 27 * DAY, variant] == expected


def test_over_a_quarter_the_policy_is_told_what_the_closing_records_say(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Store 2 has closed days, late sales, launches and a record that is wrong now and then.
    told = note_in_stock_days(monkeypatch, orders=True)
    result = run(world_store(SEED, 2, MONDAY, QUARTER))
    stocked = {(s.day, s.variant_id) for s in result.observed.snapshots if s.recorded_units > 0}
    truly = {(b.day, b.variant_id) for b in result.hidden.balances if b.physical_units > 0}

    def in_stock_days(rows: set[tuple[date, str]], last: date, variant: str) -> int | None:
        # Nothing is in the rows before the first day, so the first evenings count what is there.
        return sum((last - n * DAY, variant) in rows for n in range(28))

    assert len(told) == QUARTER * len(result.observed.catalog)
    assert told == {key: in_stock_days(stocked, *key) for key in told}
    assert told != {key: in_stock_days(truly, *key) for key in told}
    assert {0, 28} < set(told.values())


@pytest.mark.parametrize(("stock_aware", "ordered"), [(True, 28), (False, 8)])
def test_a_variant_that_was_empty_most_of_the_month_gets_a_bigger_order(
    monkeypatch: pytest.MonkeyPatch, stock_aware: bool, ordered: int
) -> None:
    """The worked example in ml/docs/world/BUYING.md: in stock on 8 of 28 days, 28 units sold
    and 8 days to cover. That is a target of 8 at 28 days' pace, and of 28 at 8 days' pace."""
    monkeypatch.setattr(
        assembly_back_office, "supplier_terms", lambda *_, **__: SupplierTerms(7, 1, 1)
    )
    monkeypatch.setattr(assembly_back_office, "buyer", lambda *_, **__: Buyer(1, 0, 1, 0))
    office, row = small_office(
        launch=MONDAY - 10 * DAY, opening_cash=0, stock_aware_buying=stock_aware
    )
    sold = {(row.variant_id, MONDAY + n * DAY): 4 for n in range(20, 27)}
    for number, day in enumerate(days_from(MONDAY, 28)):
        if number == 27:
            office.book.cash_cents = 1_000_000  # broke until tonight, so nothing is on order
        view = WrittenView({row.variant_id: 3 if 19 <= number < 27 else 0}, sold)
        orders = office.evening(day, view).orders
        assert number == 27 or orders == ()
    assert [order.units for order in orders] == [ordered]


# --- What the owner wanted and had no money for ---


@pytest.fixture
def daily_buyer(monkeypatch: pytest.MonkeyPatch) -> None:
    """An owner who reviews every evening and keeps no money back. Goods take 7 days."""
    monkeypatch.setattr(
        assembly_back_office, "supplier_terms", lambda *_, **__: SupplierTerms(7, 1, 1)
    )
    monkeypatch.setattr(assembly_back_office, "buyer", lambda *_, **__: Buyer(1, 0, 1, 0))


@pytest.mark.usefixtures("daily_buyer")
@pytest.mark.parametrize(("cash", "can_pay"), [(0, False), (1_000_000, True)])
def test_an_owner_without_money_reports_the_first_buy_it_put_off(cash: int, can_pay: bool) -> None:
    office, row = small_office(launch=MONDAY + 5 * DAY, opening_cash=cash)
    (tonight,) = days_from(MONDAY, 1)
    evening = office.evening(tonight, WrittenView())
    ordered = tuple(order.variant_id for order in evening.orders)
    assert (ordered, evening.deferred) == (
        ((row.variant_id,), ()) if can_pay else ((), (row.variant_id,))
    )


@pytest.mark.usefixtures("daily_buyer")
@pytest.mark.parametrize(("cash", "can_pay"), [(5_000, False), (1_000_000, True)])
def test_money_already_promised_to_a_supplier_is_not_free(cash: int, can_pay: bool) -> None:
    office, row = small_office(launch=MONDAY - 10 * DAY, opening_cash=cash)
    monday, tuesday = days_from(MONDAY, 2)
    sold = {(row.variant_id, MONDAY): 1}
    first = office.evening(monday, WrittenView({}, sold))
    # Two units at 1,000 cents. That can be paid, and it leaves 3,000 of the 5,000 free.
    assert [order.units for order in first.orders] == [2]
    assert first.deferred == ()
    # Four more would cost 4,000: less than what is in the bank and more than what is free.
    second = office.evening(tuesday, WrittenView({}, {**sold, (row.variant_id, tuesday.day): 4}))
    assert second.cash_cents == cash
    assert [order.units for order in second.orders] == ([4] if can_pay else [])
    assert second.deferred == (() if can_pay else (row.variant_id,))


@pytest.mark.usefixtures("daily_buyer")
def test_an_owner_who_wants_nothing_puts_nothing_off() -> None:
    office, row = small_office(launch=MONDAY - 10 * DAY, opening_cash=0)
    (tonight,) = days_from(MONDAY, 1)
    evening = office.evening(tonight, WrittenView({row.variant_id: 500}))
    assert evening.orders == evening.deferred == ()


@pytest.mark.usefixtures("daily_buyer")
def test_a_refill_that_costs_more_than_all_the_money_in_the_bank_is_not_reported() -> None:
    # A known limit, and not something we want. For a refill the world's policy looks at the
    # bank first (decide in world/merchant.py) and drops one that costs more than all of it, so
    # Plan.deferred never has it. If this fails because the policy now reports it, good: change
    # this test and the sentence about it in measure.py, hidden.py and the data card.
    office, row = small_office(launch=MONDAY - 10 * DAY, opening_cash=0)
    (tonight,) = days_from(MONDAY, 1)
    evening = office.evening(tonight, WrittenView({}, {(row.variant_id, MONDAY): 4}))
    assert evening.orders == evening.deferred == ()


def test_the_hidden_table_has_every_order_the_buying_policy_put_off(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    put_off: list[tuple[str, date, str]] = []

    def watched(
        seed: int, store_id: str, day: date, given: list[Line], policy: Buyer, **cents: int
    ) -> Plan:
        decided = plan(seed, store_id, day, given, policy, **cents)
        put_off.extend((store_id, day, variant_id) for variant_id in decided.deferred)
        return decided

    monkeypatch.setattr(assembly_back_office, "plan", watched)
    # Two quiet stores that are short of money.
    result = run(*(world_store(SEED, index, MONDAY, MONTH) for index in (3, 5)))
    rows = result.hidden.deferred_orders
    assert [(row.store_id, row.day, row.variant_id) for row in rows] == put_off
    assert {row.store_id for row in rows} == {"store-3", "store-5"}
    closes = {(row.store_id, row.day): row.closes_at for row in result.observed.store_days}
    for row in rows:
        assert row.at == closes[row.store_id, row.day]
        assert row.event_id == f"evening/{row.day}"


def test_writing_down_what_was_put_off_changes_nothing_else(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    normal = one_store(3, NORMAL, MONTH)

    def forgets(*given: object, **cents: int) -> Plan:
        return replace(plan(*given, **cents), deferred=())

    monkeypatch.setattr(assembly_back_office, "plan", forgets)
    silent = run(world_store(SEED, 3, MONDAY, MONTH))
    assert normal.hidden.deferred_orders
    assert silent.observed == normal.observed
    assert silent.hidden == replace(normal.hidden, deferred_orders=())


def test_without_stock_aware_buying_the_policy_is_told_nothing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # None is what a Snapshot has when nobody fills the field, so every order is the old one.
    told = note_in_stock_days(monkeypatch, orders=True)
    without = run(world_store(SEED, 0, MONDAY, QUARTER, WorldOptions(stock_aware_buying=False)))
    assert len(told) == QUARTER * len(without.observed.catalog)
    assert set(told.values()) == {None}

    # The switch is all about what the owner orders.
    normal = quarter()[0].observed.for_store("store-0").purchase_orders
    assert sum(o.units for o in normal) > sum(o.units for o in without.observed.purchase_orders)


def test_the_first_60_days_do_not_depend_on_the_length_of_the_run() -> None:
    # By day 60 the count of in-stock days has been at work for a month.
    whole, start = one_store(2, NORMAL), one_store(2, NORMAL, 60)
    assert rows_of(whole, "store-2", MONDAY + 59 * DAY) == rows_of(start, "store-2")


# --- The adaptive buying rule, and the old one ---


def test_the_owner_buys_adaptively_unless_it_is_switched_off() -> None:
    normal = world_store(SEED, 0, MONDAY, 1).back_office
    old = world_store(SEED, 0, MONDAY, 1, WorldOptions(adaptive_buying=False)).back_office
    assert normal.policy == buyer(SEED, "store-0", allowance_floor=True)
    assert (normal.policy.adaptive, old.policy.adaptive) == (True, False)
    # The switch picks the rule. The owner's own habits (how often, how careful) stay.
    assert replace(old.policy, adaptive=True) == normal.policy
    # And it leaves the other buying switch alone.
    assert old.stock_aware_buying


@pytest.mark.parametrize("adaptive", [True, False])
def test_a_new_run_keeps_the_choice_of_buying_rule(adaptive: bool) -> None:
    options = WorldOptions(adaptive_buying=adaptive)
    office = world_store(SEED, 0, MONDAY, 1, options).back_office
    assert office.fresh().policy == office.fresh().fresh().policy == office.policy
    assert office.fresh().policy.adaptive == adaptive


def test_without_adaptive_buying_a_quarter_is_the_one_of_an_owner_with_the_old_rule(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Both of these are kept for other tests, so they are made before the owner is swapped.
    adaptive = quarter()[0].observed.for_store("store-0").purchase_orders
    switched_off = one_store(0, WorldOptions(adaptive_buying=False))
    # The same store with every setting on, and an owner who was drawn with the old rule.
    monkeypatch.setattr(
        assembly_back_office,
        "buyer",
        lambda *who, **how: replace(buyer(*who, **how), adaptive=False),
    )
    old_owner = run(world_store(SEED, 0, MONDAY, QUARTER))
    assert switched_off.observed == old_owner.observed
    assert switched_off.hidden == old_owner.hidden
    # The switch does something: with it on, the same store orders otherwise.
    without = switched_off.observed.purchase_orders
    assert without
    assert [(o.order_id, o.units) for o in adaptive] != [(o.order_id, o.units) for o in without]


# --- The wait the owner has seen from each supplier ---


@dataclass(frozen=True)
class Buy:
    """One order line, and what the supplier will do with it. The owner cannot see the boxes."""

    evening: int  # the number of the evening it is placed on, from 0
    boxes: tuple[tuple[int, int, int], ...]  # days after the order, units that come, cancelled
    item: int = 0


def told_waits(monkeypatch: pytest.MonkeyPatch) -> dict[tuple[date, str], int | None]:
    """The wait the buying policy is told, by evening and variant. The policy does its work."""
    told: dict[tuple[date, str], int | None] = {}

    def watched(
        seed: int, store_id: str, day: date, given: list[Line], policy: Buyer, **cents: int
    ) -> Plan:
        told.update({(day, s.variant_id): s.observed_lead_days for s in (g.visible for g in given)})
        return plan(seed, store_id, day, given, policy, **cents)

    monkeypatch.setattr(assembly_back_office, "plan", watched)
    return told


class WaitingOffice:
    """An owner with one item per supplier named, who is promised 7 days and orders by a script.

    The orders are placed and the boxes booked in by the office itself. Only the choice of what
    to order and what the supplier does with it are written by hand.
    """

    def __init__(
        self,
        monkeypatch: pytest.MonkeyPatch,
        buys: Sequence[Buy],
        suppliers: Sequence[str] = ("ann",),
        store: int = 1,
        **changes: object,
    ) -> None:
        profile = business(SEED, store)
        old = replace(catalog(SEED, profile, MONDAY)[0], launch=MONDAY - 10 * DAY, cost_cents=1000)
        rows = tuple(
            replace(old, style_id=f"item-{n}", supplier_id=name) for n, name in enumerate(suppliers)
        )
        monkeypatch.setattr(
            assembly_back_office, "supplier_terms", lambda *_, **__: SupplierTerms(7, 1, 1)
        )
        self.monkeypatch = monkeypatch
        self.buys = {(MONDAY + b.evening * DAY, rows[b.item].variant_id): b for b in buys}
        self.told: dict[str, int | None] = {}
        self.office = WorldBackOffice(
            seed=SEED,
            store_id=profile.store_id,
            currency=profile.currency,
            first_day=MONDAY,
            rows=rows,
            opening_cash=1_000_000,
            markdowns=False,
            campaigns=False,
            **changes,
        )

    def _plan(
        self, seed: int, store_id: str, day: date, given: list[Line], *_: object, **__: int
    ) -> Plan:
        self.told = {g.visible.variant_id: g.visible.observed_lead_days for g in given}
        orders = tuple(
            Order(f"{day}/{g.visible.variant_id}", g.visible.variant_id, day, units, g.terms)
            for g in given
            if (buy := self.buys.get((day, g.visible.variant_id))) is not None
            for units in [sum(came + cancelled for _, came, cancelled in buy.boxes)]
        )
        return Plan(0, 0, orders, (), (), ())

    def _deliveries(
        self, seed: int, supplier_id: str, order: Order, **_: object
    ) -> tuple[Fulfillment, ...]:
        boxes = self.buys[order.placed, order.variant_id].boxes
        names = ("partial", "final")[-len(boxes) :]
        return tuple(
            Fulfillment(f"{order.order_id}/{name}", order.placed + after * DAY, came, cancelled)
            for name, (after, came, cancelled) in zip(names, boxes, strict=True)
        )

    def live(self, number: int) -> list[int | None]:
        """One whole day, morning and evening. The wait the owner goes by for each item."""
        self.monkeypatch.setattr(assembly_back_office, "plan", self._plan)
        self.monkeypatch.setattr(assembly_back_office, "deliveries", self._deliveries)
        (day,) = days_from(MONDAY + number * DAY, 1)
        self.office.morning(day, WrittenView())
        self.office.evening(day, WrittenView())
        return list(self.told.values())

    def waits(self, days: int) -> list[int | None]:
        """What the owner goes by for its first item, on each evening."""
        return [self.live(number)[0] for number in range(days)]


ON_TIME = ((7, 5, 0),)


def test_the_owner_knows_no_wait_until_something_of_an_order_has_come(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Ordered on evening 0 and promised for day 7. It is booked in before the store opens, so
    # the review of that same evening knows about it.
    assert WaitingOffice(monkeypatch, [Buy(0, ON_TIME)]).waits(9) == [None] * 7 + [7, 7]


def test_after_one_late_delivery_the_owner_goes_by_the_late_wait(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert WaitingOffice(monkeypatch, [Buy(0, ((19, 5, 0),))]).waits(20) == [None] * 19 + [19]


def test_the_mean_wait_of_several_orders_is_rounded_up(monkeypatch: pytest.MonkeyPatch) -> None:
    # Waits of 7, 8 and 8 days: 7, then 7.5, then 7.67.
    buys = [Buy(0, ON_TIME), Buy(1, ((8, 5, 0),)), Buy(2, ((8, 5, 0),))]
    assert WaitingOffice(monkeypatch, buys).waits(11)[7:] == [7, 7, 8, 8]
    # A mean that is a whole number stays as it is: 7 and 9 give 8.
    buys = [Buy(0, ON_TIME), Buy(1, ((9, 5, 0),))]
    assert WaitingOffice(monkeypatch, buys).waits(11)[10] == 8


def test_an_order_counts_once_whatever_its_size(monkeypatch: pytest.MonkeyPatch) -> None:
    # 7 days for one unit and 9 for 50 units are two orders, so the mean is 8 and not 9.
    buys = [Buy(0, ((7, 1, 0),)), Buy(0, ((9, 50, 0),), item=1)]
    office = WaitingOffice(monkeypatch, buys, suppliers=("ann", "ann"))
    assert office.waits(10)[7:] == [7, 7, 8]


def test_a_split_delivery_counts_once_at_its_first_box(monkeypatch: pytest.MonkeyPatch) -> None:
    split = Buy(0, ((7, 2, 0), (20, 3, 0)))
    assert WaitingOffice(monkeypatch, [split]).waits(22) == [None] * 7 + [7] * 15
    # Also when the rest of it is cancelled in the end.
    dropped = Buy(0, ((7, 2, 0), (20, 0, 3)))
    assert WaitingOffice(monkeypatch, [dropped]).waits(22) == [None] * 7 + [7] * 15


def test_an_order_that_is_cancelled_whole_never_counts(monkeypatch: pytest.MonkeyPatch) -> None:
    cancelled = Buy(0, ((7, 0, 5),))
    assert WaitingOffice(monkeypatch, [cancelled]).waits(12) == [None] * 12
    both = [cancelled, Buy(1, ((9, 5, 0),))]
    assert WaitingOffice(monkeypatch, both).waits(12)[9:] == [None, 9, 9]


def test_word_that_nothing_came_is_not_a_receipt_and_a_later_box_is(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The world's books refuse this today: a part cannot be cancelled first. So they look away.
    waiting = WaitingOffice(monkeypatch, [Buy(0, ((7, 0, 2), (12, 3, 0)))])
    monkeypatch.setattr(waiting.office.book, "settle", lambda *_, **__: None)
    assert waiting.waits(14) == [None] * 12 + [12, 12]


def test_each_supplier_has_its_own_wait_and_all_its_items_share_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    buys = [Buy(0, ON_TIME, item=0), Buy(0, ((10, 5, 0),), item=1)]
    waiting = WaitingOffice(monkeypatch, buys, suppliers=("ann", "bob", "ann", "eve"))
    evenings = [waiting.live(number) for number in range(11)]
    assert evenings[6] == [None, None, None, None]
    assert evenings[7] == [7, None, 7, None]
    assert evenings[10] == [7, 10, 7, None]


def test_a_store_does_not_know_what_another_store_waited(monkeypatch: pytest.MonkeyPatch) -> None:
    # Two stores buy from one supplier and live through the same days, side by side.
    first = WaitingOffice(monkeypatch, [Buy(0, ON_TIME)], store=1)
    second = WaitingOffice(monkeypatch, [Buy(0, ((11, 5, 0),))], store=2)
    lived = [(first.live(number)[0], second.live(number)[0]) for number in range(12)]
    assert lived == [(None, None)] * 7 + [(7, None)] * 4 + [(7, 11)]


def test_a_box_on_the_day_of_the_order_is_a_wait_of_one_day(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # No day of a run has this: boxes are booked in before opening and orders placed after the
    # close. The rule takes no wait below one day, so it is one.
    waiting = WaitingOffice(monkeypatch, [Buy(0, ((0, 5, 0),))])
    waiting.live(0)
    ((order, box),) = waiting.office._coming[MONDAY]
    waiting.office._settle(order, box, MONDAY)
    assert waiting.live(1) == [1]


def test_boxes_still_on_their_way_change_nothing_the_owner_goes_by(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The supplier's plan for the second order is written down the evening it is placed. Two
    owners whose plans differ must not differ in what they know before a box is there."""
    soon = WaitingOffice(monkeypatch, [Buy(0, ON_TIME), Buy(2, ((9, 5, 0),))])
    late = WaitingOffice(monkeypatch, [Buy(0, ON_TIME), Buy(2, ((40, 5, 0),))])
    assert soon.waits(11) == late.waits(11) == [None] * 7 + [7] * 4
    assert set(soon.office._coming) != set(late.office._coming)
    # The morning it is booked in makes the difference.
    assert (soon.live(11), late.live(11)) == ([8], [7])


def test_a_new_run_starts_with_no_memory_of_the_waits(monkeypatch: pytest.MonkeyPatch) -> None:
    waiting = WaitingOffice(monkeypatch, [Buy(0, ON_TIME)])
    assert waiting.waits(9)[-1] == 7
    lived, waiting.office = waiting.office, waiting.office.fresh()
    assert waiting.live(9) == [None]
    waiting.office = lived
    assert waiting.live(9) == [7]


def test_without_seen_wait_buying_the_policy_is_told_no_wait(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    off = WaitingOffice(monkeypatch, [Buy(0, ON_TIME)], seen_wait_buying=False)
    assert off.waits(12) == [None] * 12
    assert off.office._received  # it did come


def test_a_quarter_without_seen_wait_buying_is_told_nothing_and_orders_otherwise(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Store 2, which sees waits longer than the allowance. An owner who only saw shorter ones
    # orders the same either way, because of wait_floor.
    normal = one_store(2, NORMAL).observed
    told = told_waits(monkeypatch)
    without = run(world_store(SEED, 2, MONDAY, QUARTER, WorldOptions(seen_wait_buying=False)))
    assert len(told) == QUARTER * len(without.observed.catalog)
    assert set(told.values()) == {None}
    # Until the first box is there, the two owners know the same.
    first_box = min(row.day for row in normal.receipts)

    def orders(observed: ObservedLog, before: date = date.max) -> list[tuple[str, int]]:
        return [(o.order_id, o.units) for o in observed.purchase_orders if o.day < before]

    assert orders(normal, first_box) == orders(without.observed, first_box) != []
    assert orders(normal) != orders(without.observed)


def test_the_old_rule_does_not_look_at_the_seen_wait() -> None:
    old = WorldOptions(adaptive_buying=False)
    told, not_told = one_store(0, old), one_store(0, replace(old, seen_wait_buying=False))
    assert told.observed == not_told.observed
    assert told.hidden == not_told.hidden


@pytest.mark.parametrize("index", [2, 7])
def test_over_a_quarter_the_seen_wait_follows_from_the_stores_own_orders_and_receipts(
    monkeypatch: pytest.MonkeyPatch, index: int
) -> None:
    """Someone with only the store's own tables, and none of the hidden ones, gets the same."""
    told = told_waits(monkeypatch)
    observed = run(world_store(SEED, index, MONDAY, QUARTER)).observed
    orders = {order.order_id: order for order in observed.purchase_orders}
    first_box: dict[str, date] = {}
    for box in sorted(observed.receipts, key=lambda row: row.at):
        # A box can be typed in as 0 units by mistake. The row then has no cancelled units
        # either, and that is how anyone can tell it from word of a cancellation.
        if box.received_units > 0 or box.cancelled_units == 0:
            first_box.setdefault(box.order_id, box.day)

    waits: dict[str, list[tuple[date, int]]] = defaultdict(list)
    for order_id, day in first_box.items():
        waits[orders[order_id].supplier_id].append((day, (day - orders[order_id].day).days))

    def seen_by(evening: date, supplier_id: str) -> int | None:
        days = [wait for day, wait in waits[supplier_id] if day <= evening]
        return math.ceil(Fraction(sum(days), len(days))) if days else None

    supplier = {row.variant_id: row.supplier_id for row in observed.catalog}
    assert len(told) == QUARTER * len(supplier)
    assert told == {(day, item): seen_by(day, supplier[item]) for day, item in told}
    assert all(wait is None or (type(wait) is int and wait >= 1) for wait in told.values())
    # Some suppliers are known by the end, and not all of them by what they promised.
    promised = {o.supplier_id: (o.promised_day - o.day).days for o in orders.values()}
    last = {supplier[item]: wait for (_, item), wait in told.items() if wait is not None}
    assert any(wait != promised[name] for name, wait in last.items())
