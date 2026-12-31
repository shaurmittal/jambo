"""What is in a run: how big it is, how often nothing sells, how often the shelf is empty.

We look at these numbers before making more data. A simulator can run without an error and
still make stores that sell nothing, or never run out, and a model trained on those would
learn the wrong things. The numbers describe the simulator only. They say nothing about real
stores.

There are always two sets of numbers, kept apart:

- observed: what the store's own records show. A real store could work these out too.
- hidden: what really happened. Only the simulator knows.

One store is read at a time, so memory depends on the largest store and not on how many
there are.
"""

import json
from calendar import monthrange
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass, replace
from datetime import date, timedelta
from pathlib import Path
from statistics import mean, median
from typing import Final

import polars as pl

from jambo_ml.simulate.storage.parquet import read_manifest
from jambo_ml.simulate.truth import (
    FIRST_ASK,
    IN_EXCHANGE,
    closed_on_purpose,
    closing_days,
    first_wishes,
    hidden_table,
)
from jambo_ml.simulate.weekly import observed_table, weekly_sales_table
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.fixed_costs import FixedCosts, bills


@dataclass(frozen=True)
class Stockouts:
    """How often, and for how long, a variant had no units left at closing time.

    A variant-day is one variant on one day it was on offer. A stockout is a row of empty days
    without a gap. One that was already going when the run began, or was still going when it
    ended, is cut short here, so the real lengths are longer than these.
    """

    variant_days: int
    empty_variant_days: int
    empty_share: float | None
    stockouts: int
    median_days: float | None
    mean_days: float | None
    longest_days: int | None
    still_empty_at_the_end: int


@dataclass(frozen=True)
class SizeShare:
    """How much of a store's sales one size makes up."""

    size_index: int  # the size's place in the size run, smallest first
    size: str
    units: int
    share: float | None


@dataclass(frozen=True)
class Returns:
    """What shoppers brought back. One return is one item, and so is one sale."""

    returns: int
    returned_share: float | None  # of all sales
    restocked: int
    restocked_share: float | None  # of all returns
    refund_cents: dict[str, int]  # per currency


@dataclass(frozen=True)
class Counts:
    """How often someone counted a variant on the shelf, and what that did to the record.

    A store writes the same kind of row for any change it makes to the record by hand, so a
    correction made without counting would be in here too. The simulator makes none today.
    """

    counts: int
    found_a_difference: int
    units_added: int
    units_taken_off: int  # above zero: 3 means that three units were taken off


@dataclass(frozen=True)
class Buying:
    """What the owner ordered and what came of it, as far as the store's records say."""

    order_lines: int
    units_ordered: int
    units_received: int  # as typed in
    units_cancelled: int
    never_received: int  # order lines without a single unit by the end of the run
    never_received_share: float | None
    # Both are over the order lines that did receive something.
    median_wait_days: float | None  # from the order to the first box
    median_promised_days: float | None


@dataclass(frozen=True)
class Cash:
    """The money in the bank at closing time, for stores that use one currency."""

    lowest_cents: int  # the lowest of any one store on any day
    first_cents: int  # after the first day, all these stores together
    last_cents: int  # after the last day, all these stores together


@dataclass(frozen=True)
class ObservedMeasures:
    """What the store's own records show.

    returns, counts and buying are None when the run has no such table, as in a run made by
    older code. Unknown is not 0.
    """

    variants_listed: int  # in the catalog, with launches that are still to come
    variants_on_offer: int  # launched before the run ended
    units_sold: int
    paid_cents: dict[str, int]  # per currency, because dollars of two countries do not add up
    variant_days: int
    variant_days_without_a_sale: int
    zero_sales_day_share: float | None
    style_color_weeks: int
    style_color_weeks_without_a_sale: int
    zero_sales_week_share: float | None
    stockouts: Stockouts
    # Both are left empty for a whole run: the smallest size of a clothing store and of a shoe
    # store have nothing in common, so adding them up would mean nothing.
    best_size_share: float | None
    sizes: tuple[SizeShare, ...]
    returns: Returns | None
    counts: Counts | None
    buying: Buying | None
    units_sold_at_a_discount: int
    discounted_share: float | None  # of the units sold
    cash: dict[str, Cash]  # per currency. Empty when nobody kept the books
    # Order lines that a supplier called off because it had none, those of them for a shoe that is
    # not made any more, and how many such shoes the stores were told of. None when no supplier
    # ever said so, which is every run without supplier_stock.
    orders_refused: int | None = None
    orders_refused_for_good: int | None = None
    shoes_not_made_any_more: int | None = None
    # What the staff were owed over the run, per currency. None in a run without cuts_hours.
    wages_cents: dict[str, int] | None = None
    # What the owners took out of their shops, per currency. None in a run without owner_pay.
    owner_took_cents: dict[str, int] | None = None


@dataclass(frozen=True)
class StockErrors:
    """How far the record and the shelf come apart, and two of the reasons.

    units_lost and wrong_deliveries are None when the run has no such table.
    """

    units_lost: int | None  # gone from the shelf without a record
    lost_share: float | None  # compared with the units sold
    wrong_deliveries: int | None
    wrong_delivery_share: float | None  # of the deliveries that really brought something
    disagreeing_variant_days: int
    disagreeing_share: float | None
    # Ghost stock: the record says there is some and the shelf is empty.
    ghost_variant_days: int
    ghost_share: float | None


@dataclass(frozen=True)
class DemandGroup:
    """The variants that are asked for about equally often, best sellers apart from the rest."""

    requests_per_28_days: str  # first choices, per 28 days on offer
    variants: int
    requests: int
    unmet_first_choices: int
    unmet_share: float | None
    variant_days: int
    empty_variant_days: int  # the shelf was really empty at closing
    empty_share: float | None
    mean_recorded_units: float | None  # at closing, over all variant-days


@dataclass(frozen=True)
class MonthOfRequests:
    """One calendar month: how many shoppers did not get what they asked for first.

    A request belongs to the day it was on the store's own calendar.
    """

    month: str  # the year and the month, for example "2026-03"
    # How many days of the month are in the run. When the stores of a run do not cover the same
    # days, it is the number of the store that has the fewest.
    days_covered: int
    days_in_month: int
    partial: bool  # at least one store does not have the whole month
    requests: int
    unmet_first_choices: int
    unmet_first_choice_share: float | None
    walk_aways: int
    walk_away_rate: float | None


@dataclass(frozen=True)
class UnmetReason:
    """How many first choices were not met for one reason. _REASONS says what each one means."""

    reason: str
    unmet_first_choices: int
    share: float | None  # of all unmet first choices, so the shares add up to 1


@dataclass(frozen=True)
class DeferredOrders:
    """The order lines owners wanted and put off, because the free money did not cover them.

    A line is one variant on one evening. An owner who stays without money puts the same variant
    off again the next evening, and that is another line. So this says how often money was the
    reason for not ordering, and not how many different items were missing.

    A refill that costs more than all the money in the bank is not counted. The buying policy
    drops it without saying so, so for a store with next to nothing these numbers are too low.

    What was too small an order for its brand (smallest_order) is not counted either. Money was not
    the reason for that.
    """

    lines_put_off: int
    lines_ordered: int  # from the store's own records
    put_off_share: float | None  # of the two above together: all the lines an owner wanted
    evenings_with_a_line_put_off: int
    # One for each store and day, so a whole run of 2 stores and 90 days has 180.
    evenings: int


@dataclass(frozen=True)
class OpeningStockMeasures:
    """The stock one store began with, next to what its shoppers asked for."""

    units: int  # on the record on the first morning
    requests_per_week: float  # over the whole run
    # How long the units would last if every request took one and nothing came in. It is about
    # the total: the units can still be in sizes that nobody asks for.
    weeks_of_demand: float | None  # None when nobody asked for anything


@dataclass(frozen=True)
class HiddenMeasures:
    """What really happened. Only the simulator knows.

    Everything about requests counts persons. Whoever comes again for what was gone is counted for
    the first time they asked. Only the visits and the conversion are of all who came in.

    With baskets a person can want two things. Each that they asked for is a request here, and one
    that they never spoke of is in no number. The conversion still counts people.

    With on_the_wall these are of what people asked for, as a shop hears it. The two numbers named
    wishes are of what they wanted, and so is the answer key (truth.py).
    """

    visits: int | None  # None when the run did not count them
    requests: int
    substitutions: int
    walk_aways: int
    unmet_first_choices: int
    conversion: float | None
    substitution_rate: float | None
    walk_away_rate: float | None
    unmet_first_choice_share: float | None
    stockouts: Stockouts
    stock_errors: StockErrors
    # First choices that were not met although the record had said "in stock" at the last close.
    # Either the shelf was empty then already, or a real last unit went before this shopper came.
    unmet_with_stock_on_record: int
    unmet_with_stock_on_record_share: float | None  # of all requests, like the shares above
    # Those of them where the shelf had been empty at that close already.
    unmet_on_ghost_stock: int
    unmet_on_ghost_stock_share: float | None
    demand_groups: tuple[DemandGroup, ...]  # from the least wanted to the best sellers
    months: tuple[MonthOfRequests, ...]  # every month of the run, also one without a request
    unmet_reasons: tuple[UnmetReason, ...]  # each unmet first choice is in exactly one
    deferred_orders: DeferredOrders | None  # None when the run has no such table
    # Left empty for a whole run: a few busy stores would hide how the others began. It is also
    # None for a store without a list of its opening stock. Unknown is not 0.
    opening_stock: OpeningStockMeasures | None
    # Who did not come and would have asked for something. In no other number here. None when the
    # run has no such table, which is every run without lost_shoppers.
    requests_that_stayed_home: int | None = None
    # Who only came because an owner tried to win shoppers back, and who of them asked for
    # something. They are visits and requests like all others here. None when nobody ever did.
    visits_won_back: int | None = None
    requests_won_back: int | None = None
    # Who went home to wait for a markdown, and who of them came back while the run lasted. Those
    # who went are in no other number here, and those who came are requests of that day. None when
    # nobody ever waited, which is every run without patient_shoppers.
    requests_that_wait: int | None = None
    requests_that_came_back: int | None = None
    # Who left with nothing and came again for it, each person once, and who of them then bought
    # something. None when nobody ever did, which is every run without comes_again.
    people_who_came_again: int | None = None
    people_who_then_bought: int | None = None
    # Who brought something back and asked for another size of it, and who of them got that. In no
    # other number here about requests. None when nobody ever did, which is every run without
    # exchanges.
    asked_for_an_exchange: int | None = None
    got_the_exchange: int | None = None
    # Of the substitutions, those who took another size of the shoe they came for. None when nobody
    # ever did, which is every run without next_size.
    took_another_size: int | None = None
    # Whose shoe was there in no size: who asked for another one, and who asked for nothing. One
    # person with two wishes can be in both. None when there was nobody, which is every run without
    # on_the_wall. So are the two below: the requests, and those not met, by what was wanted.
    asked_for_another_shoe: int | None = None
    left_without_a_word: int | None = None
    wishes: int | None = None
    wishes_not_met: int | None = None
    # Visitors who only tried something on. None in a run whose stores have no kinds of shoppers.
    only_tried_on: int | None = None
    # Leftovers of dropped items that left in one go, not to a shopper. None when the run has no
    # such table, which is every run without level_shelves.
    units_cleared: int | None = None
    # Shoes that a supplier stopped making during the run, whether or not the store heard of it.
    # None without supplier_stock.
    shoes_stopped: int | None = None
    # Stores with a payday for fewer hours than usual, and stores with one for more hours than the
    # payday before it. None in a run without cuts_hours.
    stores_that_cut_hours: int | None = None
    stores_that_gave_hours_back: int | None = None


@dataclass(frozen=True)
class StoreMeasures:
    store_id: str
    days: int  # fewer than the run's for a store that closed for good
    observed: ObservedMeasures
    hidden: HiddenMeasures
    closed_for_good: bool = False
    # Whether the owner closed it, and not the landlord or the staff. None in a run without rescues.
    closed_on_purpose: bool | None = None


@dataclass(frozen=True)
class Variation:
    """How far apart the stores are on one number. A store that has no such number is left out."""

    measure: str
    stores: int  # how many stores have the number
    smallest: float | None
    median: float | None
    largest: float | None


@dataclass(frozen=True)
class RunMeasures:
    run_id: str
    stores: int
    days: int  # per store
    observed: ObservedMeasures
    hidden: HiddenMeasures
    observed_variation: tuple[Variation, ...]
    hidden_variation: tuple[Variation, ...]
    by_store: tuple[StoreMeasures, ...]

    def to_json(self) -> str:
        said = asdict(self)
        for part in (said, *said["by_store"]):
            if part["observed"]["owner_took_cents"] is None:
                # A run without owner_pay keeps the report it always had.
                del part["observed"]["owner_took_cents"]
        for store in said["by_store"]:
            if store["closed_on_purpose"] is None:
                # A run without rescues keeps the report it always had.
                del store["closed_on_purpose"]
        return json.dumps(said, indent=2)

    def to_markdown(self) -> str:
        """A short report, with one sentence on what each number means."""
        return _markdown(self)


# The numbers that are compared between stores. Money is not one of them: currencies differ.
_OBSERVED_COMPARED: Final = (
    "variants_on_offer",
    "units_sold",
    "zero_sales_day_share",
    "zero_sales_week_share",
    "best_size_share",
    "returns.returned_share",
    "stockouts.empty_share",
    "stockouts.median_days",
)
_HIDDEN_COMPARED: Final = (
    "visits",
    "requests",
    "conversion",
    "substitution_rate",
    "walk_away_rate",
    "unmet_first_choice_share",
    "stock_errors.disagreeing_share",
    "stockouts.empty_share",
    "stockouts.median_days",
    "opening_stock.units",
    "opening_stock.requests_per_week",
    "opening_stock.weeks_of_demand",
)

# How often a variant is asked for, in first choices per 28 days on offer. A group starts at its
# own number and stops just before the next one.
_GROUPS: Final = (
    (0, "under 1"),
    (1, "1 to 4"),
    (4, "4 to 12"),
    (12, "12 to 40"),
    (40, "40 and up"),
)

# Why a first choice was not met. The shelf and the record are looked at as they were at the
# close before. Each one is in here once: its name in the JSON, its name in the written report,
# and what it means.
_REASONS: Final = (
    (
        "shelf_and_record_empty",
        "Shelf and record both empty",
        "There was none at the close before, and the record said so",
    ),
    (
        "ghost_stock",
        "Ghost stock",
        "The shelf was empty at the close before and the record said there was stock. The same "
        "shoppers as in the row on ghost stock further up",
    ),
    (
        "ran_out_on_the_day",
        "Ran out during the day",
        "There was a real unit at the close before, whether or not the record showed it. It was "
        "sold, stolen or broken before this shopper came",
    ),
    (
        "no_close_before",
        "No evening before to look at",
        "Shoppers on the day a variant launched. In a run without a list of the opening stock, "
        "those of the first day too",
    ),
)
# With tight_space there is one more, and only a run in which it happened has the row.
_NOT_FOUND: Final = (
    "there_but_not_found",
    "There, and not found",
    "There was a real unit at that moment. The shop was too full, and nobody found it in time",
)


def measure_run(run_dir: Path) -> RunMeasures:
    """Measure a saved run, store by store and as a whole."""
    manifest = read_manifest(run_dir)
    settings = manifest["scenario"]["stores"]
    weeks = weekly_sales_table(run_dir).with_columns(
        store_id=pl.col("series_id").str.split("|").list.first()
    )
    parts = [_count_store(run_dir, manifest["seed"], store, weeks) for store in settings]
    closed, on_purpose = closing_days(run_dir), closed_on_purpose(run_dir)
    by_store = tuple(
        StoreMeasures(
            store_id=store["store_id"],
            days=part.days,
            closed_for_good=store["store_id"] in closed,
            closed_on_purpose=store["store_id"] in on_purpose
            if "rescues" in store.get("source", {}).get("resolved", {})
            else None,
            observed=_observed_measures([part], part.sizes),
            hidden=_hidden_measures([part], _opening_stock(part, part.days)),
        )
        for store, part in zip(settings, parts, strict=True)
    )
    return RunMeasures(
        run_id=manifest["run_id"],
        stores=len(by_store),
        days=max((store["days"] for store in settings), default=0),
        observed=_observed_measures(parts, ()),
        hidden=_hidden_measures(parts, None),
        observed_variation=_variation([s.observed for s in by_store], _OBSERVED_COMPARED),
        hidden_variation=_variation([s.hidden for s in by_store], _HIDDEN_COMPARED),
        by_store=by_store,
    )


# --- Counting one store ---


@dataclass(frozen=True)
class _Shelf:
    """The closing units of one store, from the record or from the truth."""

    variant_days: int
    stockout_days: tuple[int, ...]  # the length of each stockout
    still_empty: int


@dataclass(frozen=True)
class _StoreCounts:
    """Plain counts, which can be added up over stores. Shares are only worked out at the end."""

    days: int  # the days this store had. Fewer than the run's when it closed for good
    counts: Counter[str]
    paid_cents: Counter[str]
    recorded: _Shelf
    physical: _Shelf
    sizes: tuple[SizeShare, ...]
    refund_cents: Counter[str]
    waits: tuple[int, ...]  # in days, one for each order line that received something
    promised_waits: tuple[int, ...]  # for the same lines
    cash: dict[str, Cash]
    groups: tuple[Counter[str], ...]  # one for each of _GROUPS
    months: dict[date, Counter[str]]  # by the first day of the month
    opening_units: int | None  # on the record. None when the store has no such list
    missing: frozenset[str]  # tables this run does not have, because older code made it
    wages_cents: Counter[str] | None  # None for a store that has nobody who can cut the hours
    owner_took_cents: Counter[str] | None  # None for a store without owner_pay


def _count_store(
    run_dir: Path, seed: int, store: Mapping[str, object], weeks: pl.DataFrame
) -> _StoreCounts:
    # The returns and cash tables have no currency column. A store has one currency and knows it,
    # so taking it from the run's settings gives nothing hidden away.
    store_id, currency = store["store_id"], store["currency"]
    missing = set()

    def observed(table: str, *columns: str) -> pl.DataFrame:
        rows = observed_table(run_dir, table)
        return rows.filter(pl.col("store_id") == store_id).select(columns).collect()

    def hidden(table: str, *columns: str) -> pl.DataFrame:
        rows = hidden_table(run_dir, table)
        return rows.filter(pl.col("store_id") == store_id).select(columns).collect()

    def if_there(
        read: Callable[..., pl.DataFrame], table: str, *columns: str
    ) -> pl.DataFrame | None:
        try:
            return read(table, *columns)
        except FileNotFoundError:
            missing.add(table)
            return None

    catalog = observed("catalog", "variant_id", "style_id", "color", "size_index", "size")
    snapshots = observed("snapshots", "variant_id", "day", "recorded_units")
    sales = observed(
        "sales", "variant_id", "day", "units", "paid_cents", "currency", "discount_bps"
    )
    balances = hidden("balances", "variant_id", "day", "physical_units")
    asks = hidden("outcomes", "event_id", "at", "first_choice", "fulfilled_variant").with_columns(
        # Someone who left with nothing did not get their first choice either.
        unmet=pl.col("fulfilled_variant").ne_missing(pl.col("first_choice")),
        # The date on the store's own calendar. The time is in UTC.
        day=pl.col("at").dt.convert_time_zone(store["timezone"]).dt.date(),
    )
    # One person who comes three times for one pair is one request and one missed wish.
    # And who brings it back and asks for another size is no new person.
    outcomes, exchanged = asks.filter(FIRST_ASK), asks.filter(IN_EXCHANGE)
    again = asks.filter(~FIRST_ASK, ~IN_EXCHANGE)
    traffic = hidden("traffic", "visits", "requests")
    # What a run made by older code may not have.
    returns = if_there(observed, "returns", "refund_cents", "restocked")
    adjustments = if_there(observed, "adjustments", "event_id", "delta_units")
    clearances = if_there(hidden, "clearances", "observed_event_id", "units")
    if adjustments is not None and clearances is not None:
        # Clearing an item out changes the record too, and nobody counted anything to correct it.
        adjustments = adjustments.join(
            clearances, left_on="event_id", right_on="observed_event_id", how="anti"
        )
    orders = if_there(observed, "purchase_orders", "order_id", "day", "units", "promised_day")
    receipts = if_there(
        observed, "receipts", "event_id", "order_id", "day", "received_units", "cancelled_units"
    )
    answers = if_there(observed, "supplier_answers", "variant_id", "more_from_day")
    cash = if_there(observed, "cash", "day", "cash_cents")
    recorded_opening = if_there(observed, "opening_stock", "variant_id", "day", "recorded_units")
    physical_opening = if_there(hidden, "opening_balances", "variant_id", "day", "physical_units")
    losses = if_there(hidden, "losses", "units")
    receipt_errors = if_there(hidden, "receipt_errors", "observed_event_id", "true_units")
    deferred = if_there(hidden, "deferred_orders", "day")
    stayed_home = if_there(hidden, "stayed_home", "requests")
    won_back = if_there(hidden, "won_back", "visits", "requests")
    tried_on = if_there(hidden, "tried_on", "visit_id")
    waiting = if_there(hidden, "waiting_shoppers", "came_back_day")
    unasked = if_there(hidden, "not_on_the_wall", "asked_for")
    not_found = if_there(hidden, "not_found", "event_id", "variant_id")
    if unasked is not None:
        wishes = first_wishes(run_dir).filter(pl.col("store_id") == store_id)
        wishes = wishes.select("first_choice", "fulfilled_variant").collect()
    days = _days_open(run_dir, store)
    paydays = None
    if "cuts_hours" in store.get("source", {}).get("resolved", {}):
        paydays = (
            observed("postings", "day", "kind", "reference", "cents")
            .filter(pl.col("kind") == "invoice", pl.col("reference").str.starts_with("staff/"))
            .sort("day")
            .select("day", "cents")
        )

    taken = None
    if "owner_pay" in store.get("source", {}).get("resolved", {}):
        taken = observed("postings", "kind", "cents").filter(pl.col("kind") == "owner")

    closing = snapshots.join(balances, on=["variant_id", "day"])
    opening = None
    if recorded_opening is not None and physical_opening is not None:
        opening = recorded_opening.join(physical_opening, on=["variant_id", "day"])
    waits = _waits(orders, receipts)
    shoes = catalog.select("variant_id", shoe=pl.struct("style_id", "color"))
    # What the store drew. It is hidden, so it is only for the numbers that are.
    supplier_stock = store.get("source", {}).get("resolved", {}).get("supplier_stock")
    if supplier_stock is None:
        missing.add("supplier_stock")
    swapped = (
        outcomes.filter(pl.col("fulfilled_variant") != pl.col("first_choice"))
        .join(shoes, left_on="first_choice", right_on="variant_id")
        .join(shoes, left_on="fulfilled_variant", right_on="variant_id", suffix="_taken")
    )

    sold = sales.filter(pl.col("units") > 0).select("variant_id", "day").unique()
    store_weeks = weeks.filter(pl.col("store_id") == store_id)
    bought = outcomes["fulfilled_variant"]
    return _StoreCounts(
        days=days,
        counts=_total(
            [
                Counter(
                    variants_listed=catalog.height,
                    variants_on_offer=snapshots["variant_id"].n_unique(),
                    units_sold=sales["units"].sum(),
                    variant_days=snapshots.height,
                    days_without_a_sale=snapshots.join(
                        sold, on=["variant_id", "day"], how="anti"
                    ).height,
                    weeks=store_weeks.height,
                    weeks_without_a_sale=store_weeks.filter(pl.col("y") <= 0).height,
                    days_with_traffic=traffic.height,
                    visits=traffic["visits"].sum(),
                    requests_of_visitors=traffic["requests"].sum(),
                    requests=outcomes.height,
                    substitutions=(bought != outcomes["first_choice"]).sum(),
                    walk_aways=bought.null_count(),
                    another_size=swapped.filter(pl.col("shoe") == pl.col("shoe_taken")).height,
                    sales=sales.height,
                    units_sold_at_a_discount=sales.filter(pl.col("discount_bps") > 0)[
                        "units"
                    ].sum(),
                    units_lost=0 if losses is None else losses["units"].sum(),
                    units_cleared=0 if clearances is None else clearances["units"].sum(),
                    tried_on=0 if tried_on is None else tried_on.height,
                    asked_for_another=0 if unasked is None else unasked["asked_for"].count(),
                    without_a_word=0 if unasked is None else unasked["asked_for"].null_count(),
                    wishes=0 if unasked is None else wishes.height,
                    wishes_not_met=0
                    if unasked is None
                    else wishes["fulfilled_variant"].ne_missing(wishes["first_choice"]).sum(),
                    stayed_home=0 if stayed_home is None else stayed_home["requests"].sum(),
                    won_back=0 if won_back is None else won_back["visits"].sum(),
                    won_back_asked=0 if won_back is None else won_back["requests"].sum(),
                    went_to_wait=0 if waiting is None else waiting.height,
                    came_back=0 if waiting is None else waiting["came_back_day"].count(),
                    shoes_stopped=0 if supplier_stock is None else len(supplier_stock["stopped"]),
                    # The first ask of somebody is the part before the last slash.
                    came_again=again["event_id"].str.replace("/[^/]*$", "").n_unique(),
                    # Nobody comes again who bought something, so nobody is here twice.
                    then_bought=again["fulfilled_variant"].count(),
                    exchanges_asked=exchanged.height,
                    exchanges_made=exchanged["fulfilled_variant"].count(),
                ),
                _count_returns(returns),
                _count_adjustments(adjustments),
                _count_buying(orders, receipts),
                _count_answers(answers, shoes),
                _count_deferred(deferred, orders, days),
                _count_deliveries(receipts, receipt_errors),
                _count_disagreements(closing),
                _count_unmet(outcomes, closing, opening, not_found),
                _count_hours(seed, store, paydays),
            ]
        ),
        paid_cents=Counter(
            dict(sales.group_by("currency").agg(pl.col("paid_cents").sum()).sort("currency").rows())
        ),
        recorded=_shelf(snapshots, "recorded_units"),
        physical=_shelf(balances, "physical_units"),
        sizes=_sizes(catalog, sales),
        refund_cents=Counter()
        if returns is None
        else Counter({currency: returns["refund_cents"].sum()}),
        waits=tuple(waits["waited"]),
        promised_waits=tuple(waits["promised"]),
        cash=_cash(cash, currency),
        groups=_demand_groups(outcomes, closing),
        months=_count_months(outcomes, date.fromisoformat(store["first_day"]), store["days"]),
        opening_units=None
        if recorded_opening is None or recorded_opening.is_empty()
        else recorded_opening["recorded_units"].sum(),
        missing=frozenset(missing),
        wages_cents=None if paydays is None else Counter({currency: paydays["cents"].sum()}),
        owner_took_cents=None if taken is None else Counter({currency: taken["cents"].sum()}),
    )


def _days_open(run_dir: Path, store: Mapping[str, object]) -> int:
    """How many days the store had until the run ended, or until it closed for good."""
    closed = closing_days(run_dir).get(store["store_id"])
    if closed is None:
        return store["days"]
    return (closed - date.fromisoformat(store["first_day"])).days + 1


def _count_hours(
    seed: int, store: Mapping[str, object], paydays: pl.DataFrame | None
) -> Counter[str]:
    """Whether the staff were ever paid for fewer hours than usual, and for more again after that.

    Each wage bill is laid beside the one that the usual hours would have made on that day. Both
    are in whole cents, so nothing is counted that rounding could have done.
    """
    if paydays is None:
        return Counter()
    source = store["source"]
    usual = replace(FixedCosts(**source["resolved"]["fixed_costs"]), rent_cents=0)
    owes = business(seed, source["index"])
    hours = []  # of each payday, as a share of the usual ones: at least and at most
    for day, cents in paydays.rows():
        (full,) = bills(seed, owes, usual, day)
        hours.append(((cents - 2) / full.cents, (cents + 2) / full.cents))
    return Counter(
        cut_hours=any(most < 1 for _, most in hours),
        gave_hours_back=any(
            least > most for (_, most), (least, _) in zip(hours, hours[1:], strict=False)
        ),
    )


def _count_returns(returns: pl.DataFrame | None) -> Counter[str]:
    if returns is None:
        return Counter()
    return Counter(returns=returns.height, restocked=returns["restocked"].sum())


def _count_adjustments(adjustments: pl.DataFrame | None) -> Counter[str]:
    if adjustments is None:
        return Counter()
    delta = adjustments["delta_units"]
    return Counter(
        counts=delta.len(),
        found_a_difference=(delta != 0).sum(),
        units_added=delta.filter(delta > 0).sum(),
        units_taken_off=-delta.filter(delta < 0).sum(),
    )


def _count_buying(orders: pl.DataFrame | None, receipts: pl.DataFrame | None) -> Counter[str]:
    if orders is None or receipts is None:
        return Counter()
    return Counter(
        order_lines=orders.height,
        units_ordered=orders["units"].sum(),
        units_received=receipts["received_units"].sum(),
        units_cancelled=receipts["cancelled_units"].sum(),
    )


def _count_answers(answers: pl.DataFrame | None, shoes: pl.DataFrame) -> Counter[str]:
    """The order lines a supplier had none for, and the shoes it said it does not make any more."""
    if answers is None:
        return Counter()
    for_good = answers.filter(pl.col("more_from_day").is_null())
    return Counter(
        refused=answers.height,
        refused_for_good=for_good.height,
        shoes_not_made=for_good.join(shoes, on="variant_id")["shoe"].n_unique(),
    )


def _count_deferred(
    deferred: pl.DataFrame | None, orders: pl.DataFrame | None, days: int
) -> Counter[str]:
    """The order lines one store put off, next to the ones it placed."""
    if deferred is None or orders is None:
        return Counter()
    return Counter(
        lines_put_off=deferred.height,
        # Counted here too, because _count_buying says nothing for a run without receipts.
        lines_ordered=orders.height,
        evenings_with_a_line_put_off=deferred["day"].n_unique(),
        evenings=days,
    )


def _waits(orders: pl.DataFrame | None, receipts: pl.DataFrame | None) -> pl.DataFrame:
    """The days from order to first box, and the days promised, per line that got something."""
    if orders is None or receipts is None:
        return pl.DataFrame({"waited": [], "promised": []})
    # A row with 0 units is only word from the supplier. No box came that day.
    first_box = (
        receipts.filter(pl.col("received_units") > 0)
        .group_by("order_id")
        .agg(came=pl.col("day").min())
    )
    return orders.join(first_box, on="order_id").select(
        waited=(pl.col("came") - pl.col("day")).dt.total_days(),
        promised=(pl.col("promised_day") - pl.col("day")).dt.total_days(),
    )


def _count_deliveries(receipts: pl.DataFrame | None, errors: pl.DataFrame | None) -> Counter[str]:
    """How many deliveries really brought something, and how many were typed in wrong."""
    if receipts is None or errors is None:
        return Counter()
    # A receipt without a hidden row was typed in as it came.
    really_came = pl.coalesce("true_units", "received_units")
    came = receipts.join(errors, left_on="event_id", right_on="observed_event_id", how="left")
    return Counter(
        deliveries_with_goods=came.filter(really_came > 0).height, wrong_deliveries=errors.height
    )


def _count_disagreements(closing: pl.DataFrame) -> Counter[str]:
    record, shelf = closing["recorded_units"], closing["physical_units"]
    return Counter(disagreeing=(record != shelf).sum(), ghosts=((record > 0) & (shelf <= 0)).sum())


def _count_unmet(
    outcomes: pl.DataFrame,
    closing: pl.DataFrame,
    opening: pl.DataFrame | None,
    not_found: pl.DataFrame | None = None,
) -> Counter[str]:
    """First choices not met, by what the shelf and the record held at the close before.

    Those that were there and not found (tight_space) have hidden rows of their own and are counted
    by those alone. For all others the shelf was certainly empty at the moment of the request: a
    first choice that is there and found is always sold. The record at that moment is in no row, so
    this looks at the close before. The first day of the run has the opening stock before it. The
    day a variant launches has nothing before it, so a request on that day has no such close.
    """
    before = [closing.with_columns(pl.col("day").dt.offset_by("1d"))]
    if opening is not None:
        before.append(opening)
    unmet = outcomes.filter("unmet").select("event_id", "day", variant_id="first_choice")
    all_unmet = unmet.height
    if not_found is not None:
        unmet = unmet.join(not_found, on=["event_id", "variant_id"], how="anti")
    evening = unmet.join(pl.concat(before), on=["variant_id", "day"], how="left")
    on_record, on_shelf = pl.col("recorded_units") > 0, pl.col("physical_units") > 0
    # A comparison with a missing close is neither true nor false, and filter leaves it out.
    return Counter(
        unmet_with_stock_on_record=evening.filter(on_record).height,
        unmet_on_ghost_stock=evening.filter(on_record & ~on_shelf).height,
        unmet_on_empty_record=evening.filter(~on_record & ~on_shelf).height,
        unmet_with_stock_on_shelf=evening.filter(on_shelf).height,
        unmet_without_a_close=evening.filter(pl.col("physical_units").is_null()).height,
        unmet_and_not_found=all_unmet - unmet.height,
    )


def _count_months(outcomes: pl.DataFrame, first_day: date, days: int) -> dict[date, Counter[str]]:
    """Requests and how they ended, for every month the run has a day in."""
    calendar = pl.date_range(first_day, first_day + timedelta(days=days - 1), eager=True)
    covered = (
        calendar.alias("day").to_frame().group_by(month=pl.col("day").dt.month_start()).len("days")
    )
    asked = outcomes.group_by(month=pl.col("day").dt.month_start()).agg(
        requests=pl.len(),
        unmet=pl.col("unmet").sum(),
        walk_aways=pl.col("fulfilled_variant").null_count(),
    )
    # A month without a request still has its row, with zeros.
    months = covered.join(asked, on="month", how="left").fill_null(0).sort("month")
    return {row.pop("month"): Counter(row) for row in months.to_dicts()}


def _cash(cash: pl.DataFrame | None, currency: str) -> dict[str, Cash]:
    if cash is None or cash.is_empty():
        return {}
    cents = cash.sort("day")["cash_cents"]
    return {currency: Cash(lowest_cents=cents.min(), first_cents=cents[0], last_cents=cents[-1])}


def _demand_groups(outcomes: pl.DataFrame, closing: pl.DataFrame) -> tuple[Counter[str], ...]:
    """Put every variant that was on offer in its group, also one that nobody asked for."""
    asked = outcomes.group_by(variant_id="first_choice").agg(
        requests=pl.len().cast(pl.Int64), unmet=pl.col("unmet").sum().cast(pl.Int64)
    )
    per_28_days = pl.col("requests") * 28 / pl.col("days")
    groups = (
        closing.group_by("variant_id")
        .agg(
            days=pl.len().cast(pl.Int64),
            empty_days=(pl.col("physical_units") <= 0).sum().cast(pl.Int64),
            recorded_units=pl.col("recorded_units").sum(),
        )
        .join(asked, on="variant_id", how="left")
        .with_columns(pl.col("requests", "unmet").fill_null(0))
        .with_columns(group=pl.sum_horizontal(per_28_days >= start for start, _ in _GROUPS) - 1)
        .group_by("group")
        .agg(
            pl.col("requests", "unmet", "days", "empty_days", "recorded_units").sum(),
            variants=pl.len(),
        )
    )
    by_number = {row.pop("group"): Counter(row) for row in groups.to_dicts()}
    return tuple(by_number.get(number, Counter()) for number in range(len(_GROUPS)))


def _shelf(closing: pl.DataFrame, units: str) -> _Shelf:
    """Find the stockouts of every variant: the days in a row with no units at closing time."""
    empty = closing.filter(pl.col(units) <= 0).sort("variant_id", "day")
    # Number a variant's empty days 1, 2, 3 and take that number off the date. Days in a row
    # all land on the same date, and a gap moves the next ones to another.
    number = pl.duration(days=pl.int_range(pl.len()).over("variant_id"))
    stockouts = (
        empty.with_columns(together=pl.col("day") - number)
        .group_by("variant_id", "together")
        .agg(days=pl.len(), until=pl.col("day").max())
    )
    return _Shelf(
        variant_days=closing.height,
        stockout_days=tuple(stockouts["days"]),
        still_empty=stockouts.filter(pl.col("until") == closing["day"].max()).height,
    )


def _sizes(catalog: pl.DataFrame, sales: pl.DataFrame) -> tuple[SizeShare, ...]:
    """Every size the store lists, smallest first, with its share of the units sold."""
    units = sales.group_by("variant_id").agg(pl.col("units").sum())
    by_size = (
        catalog.join(units, on="variant_id", how="left")
        .group_by("size_index", "size")
        .agg(pl.col("units").sum())
        .sort("size_index")
    )
    total = by_size["units"].sum()
    return tuple(
        SizeShare(size_index=index, size=size, units=sold, share=_share(sold, total))
        for index, size, sold in by_size.rows()
    )


# --- From counts to measures, for one store or for all of them ---


def _observed_measures(
    parts: Sequence[_StoreCounts], sizes: tuple[SizeShare, ...]
) -> ObservedMeasures:
    n = _total([part.counts for part in parts])
    missing = frozenset().union(*(part.missing for part in parts))
    shares = [size.share for size in sizes if size.share is not None]
    return ObservedMeasures(
        variants_listed=n["variants_listed"],
        variants_on_offer=n["variants_on_offer"],
        units_sold=n["units_sold"],
        paid_cents=_money([part.paid_cents for part in parts]),
        variant_days=n["variant_days"],
        variant_days_without_a_sale=n["days_without_a_sale"],
        zero_sales_day_share=_share(n["days_without_a_sale"], n["variant_days"]),
        style_color_weeks=n["weeks"],
        style_color_weeks_without_a_sale=n["weeks_without_a_sale"],
        zero_sales_week_share=_share(n["weeks_without_a_sale"], n["weeks"]),
        stockouts=_stockouts([part.recorded for part in parts]),
        best_size_share=max(shares, default=None),
        sizes=sizes,
        returns=None
        if "returns" in missing
        else Returns(
            returns=n["returns"],
            returned_share=_share(n["returns"], n["sales"]),
            restocked=n["restocked"],
            restocked_share=_share(n["restocked"], n["returns"]),
            refund_cents=_money([part.refund_cents for part in parts]),
        ),
        counts=None
        if "adjustments" in missing
        else Counts(
            counts=n["counts"],
            found_a_difference=n["found_a_difference"],
            units_added=n["units_added"],
            units_taken_off=n["units_taken_off"],
        ),
        buying=None if missing & {"purchase_orders", "receipts"} else _buying(n, parts),
        units_sold_at_a_discount=n["units_sold_at_a_discount"],
        discounted_share=_share(n["units_sold_at_a_discount"], n["units_sold"]),
        cash=_cash_together([part.cash for part in parts]),
        **{
            name: None if "supplier_answers" in missing else n[counted]
            for name, counted in (
                ("orders_refused", "refused"),
                ("orders_refused_for_good", "refused_for_good"),
                ("shoes_not_made_any_more", "shoes_not_made"),
            )
        },
        wages_cents=_money([part.wages_cents for part in parts if part.wages_cents is not None])
        if _anybody_cuts_hours(parts)
        else None,
        owner_took_cents=_money(
            [part.owner_took_cents for part in parts if part.owner_took_cents is not None]
        )
        if any(part.owner_took_cents is not None for part in parts)
        else None,
    )


def _anybody_cuts_hours(parts: Sequence[_StoreCounts]) -> bool:
    """Whether these stores were made with cuts_hours, also when no owner ever cut any."""
    return any(part.wages_cents is not None for part in parts)


def _buying(n: Counter[str], parts: Sequence[_StoreCounts]) -> Buying:
    waits = [days for part in parts for days in part.waits]
    promised = [days for part in parts for days in part.promised_waits]
    never = n["order_lines"] - len(waits)
    return Buying(
        order_lines=n["order_lines"],
        units_ordered=n["units_ordered"],
        units_received=n["units_received"],
        units_cancelled=n["units_cancelled"],
        never_received=never,
        never_received_share=_share(never, n["order_lines"]),
        median_wait_days=float(median(waits)) if waits else None,
        median_promised_days=float(median(promised)) if promised else None,
    )


def _cash_together(stores: Sequence[dict[str, Cash]]) -> dict[str, Cash]:
    """Add up the stores of each currency. The lowest is not added up: it is one store's."""
    together = {}
    for currency in sorted({currency for store in stores for currency in store}):
        same = [store[currency] for store in stores if currency in store]
        together[currency] = Cash(
            lowest_cents=min(cash.lowest_cents for cash in same),
            first_cents=sum(cash.first_cents for cash in same),
            last_cents=sum(cash.last_cents for cash in same),
        )
    return together


def _opening_stock(part: _StoreCounts, days: int) -> OpeningStockMeasures | None:
    if part.opening_units is None:
        return None
    requests_per_week = part.counts["requests"] * 7 / days
    return OpeningStockMeasures(
        units=part.opening_units,
        requests_per_week=requests_per_week,
        weeks_of_demand=_share(part.opening_units, requests_per_week),
    )


def _hidden_measures(
    parts: Sequence[_StoreCounts], opening_stock: OpeningStockMeasures | None
) -> HiddenMeasures:
    n = _total([part.counts for part in parts])
    missing = frozenset().union(*(part.missing for part in parts))
    unmet = n["substitutions"] + n["walk_aways"]
    cuts_hours = _anybody_cuts_hours(parts)
    return HiddenMeasures(
        visits=n["visits"] if n["days_with_traffic"] else None,
        requests=n["requests"],
        substitutions=n["substitutions"],
        walk_aways=n["walk_aways"],
        unmet_first_choices=unmet,
        conversion=_share(n["requests_of_visitors"], n["visits"]),
        substitution_rate=_share(n["substitutions"], n["requests"]),
        walk_away_rate=_share(n["walk_aways"], n["requests"]),
        unmet_first_choice_share=_share(unmet, n["requests"]),
        stockouts=_stockouts([part.physical for part in parts]),
        stock_errors=_stock_errors(n, missing),
        unmet_with_stock_on_record=n["unmet_with_stock_on_record"],
        unmet_with_stock_on_record_share=_share(n["unmet_with_stock_on_record"], n["requests"]),
        unmet_on_ghost_stock=n["unmet_on_ghost_stock"],
        unmet_on_ghost_stock_share=_share(n["unmet_on_ghost_stock"], n["requests"]),
        demand_groups=tuple(
            _demand_group(name, _total([part.groups[number] for part in parts]))
            for number, (_, name) in enumerate(_GROUPS)
        ),
        months=_months([part.months for part in parts]),
        unmet_reasons=_unmet_reasons(n, unmet),
        deferred_orders=None
        if missing & {"deferred_orders", "purchase_orders"}
        else _deferred_orders(n),
        opening_stock=opening_stock,
        took_another_size=n["another_size"] or None,
        **{
            name: None if "not_on_the_wall" in missing else n[counted]
            for name, counted in (
                ("asked_for_another_shoe", "asked_for_another"),
                ("left_without_a_word", "without_a_word"),
                ("wishes", "wishes"),
                ("wishes_not_met", "wishes_not_met"),
            )
        },
        only_tried_on=None if "tried_on" in missing else n["tried_on"],
        requests_that_stayed_home=None if "stayed_home" in missing else n["stayed_home"],
        visits_won_back=None if "won_back" in missing else n["won_back"],
        requests_won_back=None if "won_back" in missing else n["won_back_asked"],
        requests_that_wait=None if "waiting_shoppers" in missing else n["went_to_wait"],
        requests_that_came_back=None if "waiting_shoppers" in missing else n["came_back"],
        people_who_came_again=n["came_again"] or None,
        people_who_then_bought=n["then_bought"] if n["came_again"] else None,
        asked_for_an_exchange=n["exchanges_asked"] or None,
        got_the_exchange=n["exchanges_made"] if n["exchanges_asked"] else None,
        units_cleared=None if "clearances" in missing else n["units_cleared"],
        shoes_stopped=None if "supplier_stock" in missing else n["shoes_stopped"],
        stores_that_cut_hours=n["cut_hours"] if cuts_hours else None,
        stores_that_gave_hours_back=n["gave_hours_back"] if cuts_hours else None,
    )


def _months(stores: Sequence[dict[date, Counter[str]]]) -> tuple[MonthOfRequests, ...]:
    """Add the stores up, month by month. Only the days are not added: the fewest count."""
    rows = []
    for month in sorted({month for store in stores for month in store}):
        same = [store.get(month, Counter()) for store in stores]
        n = _total(same)
        days_covered = min(store["days"] for store in same)
        days_in_month = monthrange(month.year, month.month)[1]
        rows.append(
            MonthOfRequests(
                month=f"{month:%Y-%m}",
                days_covered=days_covered,
                days_in_month=days_in_month,
                partial=days_covered < days_in_month,
                requests=n["requests"],
                unmet_first_choices=n["unmet"],
                unmet_first_choice_share=_share(n["unmet"], n["requests"]),
                walk_aways=n["walk_aways"],
                walk_away_rate=_share(n["walk_aways"], n["requests"]),
            )
        )
    return tuple(rows)


def _unmet_reasons(n: Counter[str], unmet: int) -> tuple[UnmetReason, ...]:
    counted = {
        "shelf_and_record_empty": n["unmet_on_empty_record"],
        "ghost_stock": n["unmet_on_ghost_stock"],
        "ran_out_on_the_day": n["unmet_with_stock_on_shelf"],
        "no_close_before": n["unmet_without_a_close"],
    }
    if n["unmet_and_not_found"]:
        counted[_NOT_FOUND[0]] = n["unmet_and_not_found"]
    return tuple(
        UnmetReason(reason, count, _share(count, unmet)) for reason, count in counted.items()
    )


def _deferred_orders(n: Counter[str]) -> DeferredOrders:
    return DeferredOrders(
        lines_put_off=n["lines_put_off"],
        lines_ordered=n["lines_ordered"],
        put_off_share=_share(n["lines_put_off"], n["lines_put_off"] + n["lines_ordered"]),
        evenings_with_a_line_put_off=n["evenings_with_a_line_put_off"],
        evenings=n["evenings"],
    )


def _stock_errors(n: Counter[str], missing: frozenset[str]) -> StockErrors:
    no_losses = "losses" in missing
    no_errors = bool(missing & {"receipts", "receipt_errors"})
    return StockErrors(
        units_lost=None if no_losses else n["units_lost"],
        lost_share=None if no_losses else _share(n["units_lost"], n["units_sold"]),
        wrong_deliveries=None if no_errors else n["wrong_deliveries"],
        wrong_delivery_share=None
        if no_errors
        else _share(n["wrong_deliveries"], n["deliveries_with_goods"]),
        disagreeing_variant_days=n["disagreeing"],
        disagreeing_share=_share(n["disagreeing"], n["variant_days"]),
        ghost_variant_days=n["ghosts"],
        ghost_share=_share(n["ghosts"], n["variant_days"]),
    )


def _demand_group(name: str, n: Counter[str]) -> DemandGroup:
    return DemandGroup(
        requests_per_28_days=name,
        variants=n["variants"],
        requests=n["requests"],
        unmet_first_choices=n["unmet"],
        unmet_share=_share(n["unmet"], n["requests"]),
        variant_days=n["days"],
        empty_variant_days=n["empty_days"],
        empty_share=_share(n["empty_days"], n["days"]),
        mean_recorded_units=_share(n["recorded_units"], n["days"]),
    )


def _stockouts(shelves: Sequence[_Shelf]) -> Stockouts:
    lengths = [days for shelf in shelves for days in shelf.stockout_days]
    variant_days = sum(shelf.variant_days for shelf in shelves)
    return Stockouts(
        variant_days=variant_days,
        empty_variant_days=sum(lengths),
        empty_share=_share(sum(lengths), variant_days),
        stockouts=len(lengths),
        median_days=float(median(lengths)) if lengths else None,
        mean_days=float(mean(lengths)) if lengths else None,
        longest_days=max(lengths, default=None),
        still_empty_at_the_end=sum(shelf.still_empty for shelf in shelves),
    )


def _variation(stores: Sequence[object], names: Sequence[str]) -> tuple[Variation, ...]:
    rows = []
    for name in names:
        values = [value for store in stores if (value := _get(store, name)) is not None]
        rows.append(
            Variation(
                measure=name,
                stores=len(values),
                smallest=min(values, default=None),
                median=median(values) if values else None,
                largest=max(values, default=None),
            )
        )
    return tuple(rows)


def _get(measures: object, name: str) -> float | None:
    """A number by its name. "stockouts.empty_share" is the empty_share inside stockouts."""
    for part in name.split("."):
        measures = None if measures is None else getattr(measures, part)
    return measures


def _total(counters: Sequence[Counter[str]]) -> Counter[str]:
    """Add counters up. Python's own + drops every total below zero, and a record can be."""
    total = Counter()
    for counter in counters:
        total.update(counter)
    return total


def _money(counters: Sequence[Counter[str]]) -> dict[str, int]:
    """Cents per currency, leaving out a currency without any."""
    return {currency: cents for currency, cents in sorted(_total(counters).items()) if cents}


def _share(part: float, whole: float) -> float | None:
    """A share of nothing is unknown. Writing 0 would say something was measured."""
    return part / whole if whole else None


# --- The written report ---

_NAMES: Final = {
    "variants_on_offer": "Variants on offer",
    "units_sold": "Units sold",
    "zero_sales_day_share": "Days without a sale, per variant",
    "zero_sales_week_share": "Weeks without a sale, per style and colour",
    "best_size_share": "Share of the best-selling size",
    "visits": "Visits",
    "requests": "Requests",
    "conversion": "Conversion",
    "substitution_rate": "Took something else",
    "walk_away_rate": "Left with nothing",
    "unmet_first_choice_share": "First choice not met",
    "returns.returned_share": "Sales that came back",
    "stock_errors.disagreeing_share": "Record and shelf disagree",
    "stockouts.empty_share": "Empty shelves",
    "stockouts.median_days": "Median stockout, in days",
    "opening_stock.units": "Units on the record on the first morning",
    "opening_stock.requests_per_week": "Requests per week",
    "opening_stock.weeks_of_demand": "Weeks of demand in the opening stock",
}


def _markdown(run: RunMeasures) -> str:
    seen, true = run.observed, run.hidden
    lines = [
        f"## What is in {run.run_id}",
        "",
        f"{run.stores} generated stores, {run.days} days each. These numbers describe the "
        "simulator, not real stores.",
        *_closed_lines(run),
        "",
        "A variant is one style in one colour and one size. The median is the middle value when "
        "all are put in order.",
        "",
        "### What the stores' own records show (observed)",
        "",
        "| Number | Value | What it means |",
        "|---|---:|---|",
        _row("Variants listed", seen.variants_listed, "In the catalogs, launched or still to come"),
        _row("Variants on offer", seen.variants_on_offer, "Launched before the run ended"),
        _row("Units sold", seen.units_sold, "One line on the till is one unit"),
        *(
            _row(f"Money taken, {currency}", _dollars(cents), "What shoppers paid")
            for currency, cents in seen.paid_cents.items()
        ),
        _row(
            "Days without a sale",
            _percent(seen.zero_sales_day_share),
            f"Of {seen.variant_days:,} variant-days on offer, the share on which none sold",
        ),
        _row(
            "Weeks without a sale",
            _percent(seen.zero_sales_week_share),
            f"Of {seen.style_color_weeks:,} weeks of one style and colour in one store, sizes "
            "together, the share in which none sold",
        ),
        *_stockout_rows(seen.stockouts, "the record said 0 units or fewer"),
        *_return_rows(seen.returns),
        *_count_rows(seen.counts),
        *_buying_rows(seen.buying),
        *_refused_rows(seen),
        _row(
            "Sold at a discount",
            _percent(seen.discounted_share),
            "The share of units sold for less than the list price",
        ),
        *(
            _row(
                f"Wages, {currency}",
                _dollars(cents),
                "What the staff were owed for the hours they worked, paid or not",
            )
            for currency, cents in (seen.wages_cents or {}).items()
        ),
        *(
            _row(
                f"Taken out by the owners, {currency}",
                _dollars(cents),
                "What they paid themselves and took home. It is no cost of the shop, but the cash "
                "below is less by it",
            )
            for currency, cents in (seen.owner_took_cents or {}).items()
        ),
        *_cash_rows(seen.cash),
        "",
        "### What really happened (hidden)",
        "",
        "Only the simulator knows these. They are never shown to a model.",
        "",
        "| Number | Value | What it means |",
        "|---|---:|---|",
        _row("Visits", _number(true.visits), "Everyone who came in"),
        _row("Requests", true.requests, "Shoppers who asked for one product"),
        *_tried_on_rows(true),
        *_stayed_home_rows(true),
        *_won_back_rows(true),
        *_waiting_rows(true),
        *_again_rows(true),
        *_exchange_rows(true),
        _row("Conversion", _percent(true.conversion), "The share of visits that made a request"),
        _row(
            "Took something else",
            _percent(true.substitution_rate),
            "The share of requests that ended in the sale of another variant",
        ),
        *_another_size_rows(true),
        _row(
            "Left with nothing",
            _percent(true.walk_away_rate),
            "The share of requests that ended without a sale",
        ),
        _row(
            "First choice not met",
            _percent(true.unmet_first_choice_share),
            "The two above added together",
        ),
        *_wall_rows(true),
        *_stockout_rows(true.stockouts, "the shelf was really empty"),
        *_stock_error_rows(true.stock_errors),
        *_cleared_rows(true),
        *_stopped_rows(true),
        *_hours_rows(true),
        _row(
            "Not met, with stock on the record",
            _of(true.unmet_with_stock_on_record, true.unmet_with_stock_on_record_share),
            "First choices that failed on an empty shelf although the record had said there was "
            "stock at the close before, and their share of all requests. Some are ghost stock (the "
            "next row). For the rest there was a real unit, which went before this shopper came",
        ),
        _row(
            "Not met because of ghost stock",
            _of(true.unmet_on_ghost_stock, true.unmet_on_ghost_stock_share),
            "The part of the row above where the shelf was already empty at that close. Both sides "
            "are from the close before, so a unit lost on the day itself is not in here",
        ),
        "",
        *_unmet_reason_lines(true.unmet_reasons),
        "",
        *_month_lines(true.months),
        "",
        *_deferred_lines(run),
        "### Who finds an empty shelf: best sellers and slow sellers (hidden)",
        "",
        "Variants grouped by how often they are asked for first, per 28 days on offer. A group "
        "starts at its first number and stops just before its second. If the best sellers were "
        "kept in stock, the shares would not go up from the first row to the last.",
        "",
        "| Requests per 28 days | Variants | Requests | First choice not met | Days with an empty "
        "shelf | Mean units on record at closing |",
        "|---|---:|---:|---:|---:|---:|",
        *(
            f"| {group.requests_per_28_days} | {group.variants:,} | {group.requests:,} "
            f"| {_percent(group.unmet_share)} | {_percent(group.empty_share)} "
            f"| {_number(group.mean_recorded_units)} |"
            for group in true.demand_groups
        ),
        "",
        "### How different the stores are",
        "",
        "Each number is worked out per store first. A store without the number is left out.",
        "",
        "The weeks of demand in the opening stock are the units a store had on the record on the "
        "first morning, divided by its requests per week over the whole run. At 4, the stock "
        "would last four weeks if every request took one unit and nothing came in.",
        "",
        "| Layer | Number | Smallest | Median | Largest |",
        "|---|---|---:|---:|---:|",
        *(_variation_row("observed", row) for row in run.observed_variation),
        *(_variation_row("hidden", row) for row in run.hidden_variation),
        "",
        "### Sizes, per store (observed)",
        "",
        "The share of a store's units sold in each size, from the smallest size to the largest.",
        "",
        "| Store | Units sold | Best-selling size | Every size |",
        "|---|---:|---:|---|",
        *(
            f"| {store.store_id} | {store.observed.units_sold:,} "
            f"| {_percent(store.observed.best_size_share)} "
            f"| {', '.join(f'{s.size}: {_percent(s.share)}' for s in store.observed.sizes)} |"
            for store in run.by_store
        ),
    ]
    return "\n".join(lines) + "\n"


def _row(name: str, value: int | str, meaning: str) -> str:
    return f"| {name} | {value if isinstance(value, str) else _number(value)} | {meaning} |"


def _stockout_rows(stockouts: Stockouts, empty: str) -> list[str]:
    return [
        _row(
            "Empty shelves",
            _percent(stockouts.empty_share),
            f"Of {stockouts.variant_days:,} variant-days, the share on which {empty} at closing",
        ),
        _row(
            "Stockouts",
            stockouts.stockouts,
            f"Rows of empty days without a gap. {stockouts.still_empty_at_the_end:,} were still "
            "going when the run ended, so they really last longer than counted here",
        ),
        _row(
            "Median stockout, in days",
            _number(stockouts.median_days),
            "The middle length: at least half last this long",
        ),
        _row(
            "Mean stockout, in days",
            _number(stockouts.mean_days),
            "The ordinary average, which a few very long ones pull up",
        ),
        _row("Longest stockout, in days", _number(stockouts.longest_days), "The worst one"),
    ]


def _return_rows(returns: Returns | None) -> list[str]:
    if returns is None:
        return []
    return [
        _row(
            "Sales that came back",
            _of(returns.returns, returns.returned_share),
            "Items shoppers brought back, and their share of all sales",
        ),
        _row(
            "Put back on the shelf",
            _percent(returns.restocked_share),
            "The share of returns that could be sold again. The rest was written off",
        ),
        *(
            _row(f"Money refunded, {currency}", _dollars(cents), "What those shoppers got back")
            for currency, cents in returns.refund_cents.items()
        ),
    ]


def _count_rows(counts: Counts | None) -> list[str]:
    if counts is None:
        return []
    return [
        _row("Counts of the shelf", counts.counts, "One variant, counted once"),
        _row(
            "Counts that found a difference",
            counts.found_a_difference,
            "The record was wrong and was corrected",
        ),
        _row("Units added by counts", counts.units_added, "There was more than the record said"),
        _row(
            "Units taken off by counts",
            counts.units_taken_off,
            "There was less than the record said",
        ),
    ]


def _buying_rows(buying: Buying | None) -> list[str]:
    if buying is None:
        return []
    return [
        _row("Order lines", buying.order_lines, "One variant, ordered once"),
        _row("Units ordered", buying.units_ordered, "All order lines together"),
        _row("Units received", buying.units_received, "As typed in when the boxes came"),
        _row("Units cancelled", buying.units_cancelled, "The supplier will never send these"),
        _row(
            "Order lines that never brought a unit",
            _percent(buying.never_received_share),
            "By the end of the run. Some were cancelled and some were still on their way",
        ),
        _row(
            "Median wait for the first box, in days",
            _number(buying.median_wait_days),
            "From the order to the first units, over the order lines that brought any",
        ),
        _row(
            "Median promised wait, in days",
            _number(buying.median_promised_days),
            "What the suppliers had said for the same order lines",
        ),
    ]


def _refused_rows(seen: ObservedMeasures) -> list[str]:
    """What suppliers had none of, or nothing for a run in which none ever said so."""
    if seen.orders_refused is None:
        return []
    return [
        _row(
            "Order lines refused",
            seen.orders_refused,
            "The supplier had none, and said from when there is more. In a carton one size that is "
            "gone calls all of them off. They are among the cancelled units above",
        ),
        _row(
            "Refused for good",
            seen.orders_refused_for_good,
            "Those of them for a shoe that is not made any more. No size of it is ordered again. "
            f"The stores heard it of {seen.shoes_not_made_any_more:,} shoes",
        ),
    ]


def _cash_rows(cash: dict[str, Cash]) -> list[str]:
    return [
        row
        for currency, money in cash.items()
        for row in (
            _row(
                f"Lowest cash, {currency}",
                _dollars(money.lowest_cents),
                "The least any one store had in the bank at the end of a day",
            ),
            _row(
                f"Cash after the first day, {currency}",
                _dollars(money.first_cents),
                "All stores with this currency together",
            ),
            _row(
                f"Cash after the last day, {currency}",
                _dollars(money.last_cents),
                "The same stores at the end of the run",
            ),
        )
    ]


def _unmet_reason_lines(reasons: Sequence[UnmetReason]) -> list[str]:
    in_words = {reason: (name, meaning) for reason, name, meaning in (*_REASONS, _NOT_FOUND)}
    rows = []
    for row in reasons:
        name, meaning = in_words[row.reason]
        rows.append(f"| {name} | {row.unmet_first_choices:,} | {_percent(row.share)} | {meaning} |")
    return [
        "### Why a first choice was not met (hidden)",
        "",
        "Every first choice that was not met is in exactly one row. The shares are of those, not "
        "of all requests, so they add up to 100%. The rows go by the close before. What came in or "
        "went out on the day itself is not looked at, so a box that came that morning and sold "
        "out before this shopper is not seen here.",
        "",
        "| Reason | First choices not met | Share of them | What it means |",
        "|---|---:|---:|---|",
        *rows,
    ]


def _month_lines(months: Sequence[MonthOfRequests]) -> list[str]:
    return [
        "### First choices not met, month by month (hidden)",
        "",
        "This shows how long the stores need to find their feet after the first day. A month "
        "goes by each store's own calendar. A partial month is one the run does not have every "
        "day of, so its counts are lower than those of a whole month.",
        "",
        "| Month | Days in the run | Requests | First choice not met | Share of requests "
        "| Left with nothing |",
        "|---|---:|---:|---:|---:|---:|",
        *(
            f"| {row.month} | {_days_covered(row)} | {row.requests:,} "
            f"| {row.unmet_first_choices:,} | {_percent(row.unmet_first_choice_share)} "
            f"| {_percent(row.walk_away_rate)} |"
            for row in months
        ),
    ]


def _cleared_rows(true: HiddenMeasures) -> list[str]:
    """How many units were cleared out, or nothing for a run in which no owner does that."""
    if true.units_cleared is None:
        return []
    return [
        _row(
            "Units cleared out",
            true.units_cleared,
            "What was left of dropped items and went to somebody who buys in bulk. They are in no "
            "sale and in no count of the shelf",
        )
    ]


def _stopped_rows(true: HiddenMeasures) -> list[str]:
    """How many shoes were stopped, or nothing for a run in which every shoe is made for ever."""
    if true.shoes_stopped is None:
        return []
    return [
        _row(
            "Shoes that a supplier stopped making",
            true.shoes_stopped,
            "A style in a colour, stopped while the run lasted. A store only hears of it when it "
            "orders one, and fewer and fewer people want it",
        )
    ]


def _hours_rows(true: HiddenMeasures) -> list[str]:
    """How many stores cut the hours, or nothing for a run in which no owner does that."""
    if true.stores_that_cut_hours is None:
        return []
    return [
        _row(
            "Stores that cut the hours of their staff",
            true.stores_that_cut_hours,
            "At least one payday was for fewer hours than usual, because the store had lost money. "
            "Nobody was served differently",
        ),
        _row(
            "Stores that gave hours back",
            true.stores_that_gave_hours_back,
            "Those of them with a payday for more hours than the one before",
        ),
    ]


def _wall_rows(true: HiddenMeasures) -> list[str]:
    """Who saw that their shoe was not there, or nothing for a run in which nobody goes by that."""
    if true.wishes_not_met is None:
        return []
    return [
        _row(
            "Asked for another shoe",
            true.asked_for_another_shoe,
            "The one they wanted was there in no size, so they asked for one that was. The rows "
            "above have what they asked for. Some then went home to wait for a markdown",
        ),
        _row(
            "Left without a word",
            true.left_without_a_word,
            "Wishes for a shoe that was there in no size and that nobody spoke of. They are in no "
            "row above but the visits",
        ),
        _row(
            "Did not get what they wanted",
            _of(true.wishes_not_met, _share(true.wishes_not_met, true.wishes)),
            "First choices not met once more, with those two by what they wanted and not by what "
            "they asked for. The demand that a forecast is scored against counts this way",
        ),
    ]


def _another_size_rows(true: HiddenMeasures) -> list[str]:
    """Who took another size of the same shoe, or nothing for a run in which nobody ever does."""
    if true.took_another_size is None:
        return []
    return [
        _row(
            "Took another size of the same shoe",
            _of(true.took_another_size, _share(true.took_another_size, true.requests)),
            "The part of the row above who left with the style and colour they came for, a size up "
            "or down. The others took another style or colour",
        )
    ]


def _tried_on_rows(true: HiddenMeasures) -> list[str]:
    """How many only tried something on, or nothing for a run in which nobody does."""
    if true.only_tried_on is None:
        return []
    return [
        _row(
            "Only tried on",
            true.only_tried_on,
            "Of the visits. They wanted to buy nothing here: no request and no lost sale",
        )
    ]


def _stayed_home_rows(true: HiddenMeasures) -> list[str]:
    """How many requests never came, or nothing for a run in which everybody always comes."""
    if true.requests_that_stayed_home is None:
        return []
    return [
        _row(
            "Stayed at home",
            true.requests_that_stayed_home,
            "Shoppers who would have asked, and stayed away because the store had let many down "
            "lately. They are in no other number here, so the shares below look too good",
        )
    ]


def _won_back_rows(true: HiddenMeasures) -> list[str]:
    """Who came because an owner wrote to them, or nothing for a run in which nobody ever did."""
    if true.visits_won_back is None:
        return []
    return [
        _row(
            "Came because the owner tried to win them back",
            f"{_number(true.visits_won_back)}, and {_number(true.requests_won_back)} of them asked",
            "Of the visits and the requests above. Without the owner's effort they are not there",
        )
    ]


def _waiting_rows(true: HiddenMeasures) -> list[str]:
    """Who waits for a markdown, or nothing for a run in which nobody ever does."""
    if true.requests_that_wait is None:
        return []
    return [
        _row(
            "Went home to wait for a markdown",
            true.requests_that_wait,
            "Shoppers who would have asked at the full price. They are in no other number here "
            "and no lost sales: the item was for sale",
        ),
        _row(
            "Came back for one",
            true.requests_that_came_back,
            "Those of them who came while the run lasted. They are among the requests",
        ),
    ]


def _again_rows(true: HiddenMeasures) -> list[str]:
    """Who came again for what was gone, or nothing for a run in which nobody ever did."""
    if true.people_who_came_again is None:
        return []
    return [
        _row(
            "Came again for what was gone",
            true.people_who_came_again,
            "Of those who left with nothing. A person counts once here, however often they came. "
            "Every other number about requests is of the first time each person asked, so in those "
            "these people left with nothing. Only the visits and the conversion are of everybody "
            "who came in, so the conversion is not the requests divided by the visits",
        ),
        _row(
            "Bought something then",
            true.people_who_then_bought,
            "Those of them who did not leave with nothing in the end, while the run lasted",
        ),
    ]


def _exchange_rows(true: HiddenMeasures) -> list[str]:
    """Who wanted another size of what they brought back, or nothing for a run without any."""
    if true.asked_for_an_exchange is None:
        return []
    return [
        _row(
            "Brought it back and asked for another size",
            true.asked_for_an_exchange,
            "Shoppers who had their money back first. They are nobody new, so they are in no other "
            "number here about visits or requests, met or not",
        ),
        _row(
            "Got the other size",
            _of(true.got_the_exchange, _share(true.got_the_exchange, true.asked_for_an_exchange)),
            "Those of them for whom it was there. Each is a sale of its own, after the refund",
        ),
    ]


def _closed_lines(run: RunMeasures) -> list[str]:
    """Which stores did not last, or nothing when all of them did."""
    closed = [s for s in run.by_store if s.closed_for_good]
    if not closed:
        return []
    unpaid = [f"{s.store_id} on day {s.days}" for s in closed if not s.closed_on_purpose]
    gave_up = [f"{s.store_id} on day {s.days}" for s in closed if s.closed_on_purpose]
    said = []
    if unpaid:
        said.append(f"Closed for good, because rent or wages stayed unpaid: {', '.join(unpaid)}.")
    if gave_up:
        said.append(f"Closed for good on purpose: {', '.join(gave_up)}.")
    return [
        "",
        f"{' '.join(said)} A store has no rows after that evening, and every number here is about "
        "the days it had.",
    ]


def _deferred_lines(run: RunMeasures) -> list[str]:
    """The section on orders put off, or nothing for a run that did not write them down."""
    rows = [
        ("All stores", run.hidden.deferred_orders),
        *((store.store_id, store.hidden.deferred_orders) for store in run.by_store),
    ]
    table = [
        f"| {name} | {row.lines_put_off:,} | {row.lines_ordered:,} "
        f"| {_percent(row.put_off_share)} "
        f"| {row.evenings_with_a_line_put_off:,} of {row.evenings:,} |"
        for name, row in rows
        if row is not None
    ]
    if not table:
        return []
    return [
        "### Orders put off for lack of money (hidden)",
        "",
        "In the evening an owner may want to order something and not have the free money for it. "
        "Free money is what is in the bank, less what is owed or already promised to suppliers, "
        "less what a careful owner keeps back. An order line is one variant on one evening. "
        "While the money is short, the same variant is put off again every evening and counts "
        "every time. The share is of all the lines an owner wanted: put off and ordered "
        "together. For all stores, the evenings of every store are added up. A refill that costs "
        "more than everything in the bank is not counted, because the buying rule drops it "
        "without a word.",
        "",
        "| Store | Order lines put off | Order lines placed | Share put off "
        "| Evenings with a line put off |",
        "|---|---:|---:|---:|---:|",
        *table,
        "",
    ]


def _days_covered(month: MonthOfRequests) -> str:
    if not month.partial:
        return f"{month.days_covered}"
    return f"{month.days_covered} of {month.days_in_month} (partial)"


def _stock_error_rows(errors: StockErrors) -> list[str]:
    rows = []
    if errors.units_lost is not None:
        rows.append(
            _row(
                "Units lost without a record",
                _of(errors.units_lost, errors.lost_share),
                "Stolen or broken, and how many that is compared with the units sold",
            )
        )
    if errors.wrong_deliveries is not None:
        rows.append(
            _row(
                "Deliveries typed in wrong",
                _of(errors.wrong_deliveries, errors.wrong_delivery_share),
                "And their share of the deliveries that brought goods",
            )
        )
    return [
        *rows,
        _row(
            "Record and shelf disagree",
            _percent(errors.disagreeing_share),
            "The share of variant-days on which the two were not the same at closing",
        ),
        _row(
            "Ghost stock",
            _percent(errors.ghost_share),
            "The share of variant-days on which the record said there was stock at closing and "
            "the shelf was empty",
        ),
    ]


def _variation_row(layer: str, row: Variation) -> str:
    show = _percent if row.measure.endswith(("_share", "_rate", "conversion")) else _number
    values = " | ".join(show(value) for value in (row.smallest, row.median, row.largest))
    return f"| {layer} | {_NAMES[row.measure]} | {values} |"


def _of(count: int, share: float | None) -> str:
    """A count with its share behind it, as in "12 (3.4%)"."""
    return f"{count:,}" if share is None else f"{count:,} ({share:.1%})"


def _dollars(cents: int) -> str:
    return f"{cents / 100:,.2f}"


def _percent(share: float | None) -> str:
    return "nothing to measure" if share is None else f"{share:.1%}"


def _number(value: float | None) -> str:
    if value is None:
        return "nothing to measure"
    return f"{value:,.1f}".removesuffix(".0")
