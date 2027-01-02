"""One store's run through time.

A store is run one business day at a time. The day's events are collected, put in one fixed
order (see ordering.py) and processed once:

- At the opening, products the store hears of today are added to its list.
- Before opening, the back office (the owner's side, when there is one) says what arrives, what
  everything costs today and what gets counted.
- During the day deliveries come first, then new prices, then the shoppers in the order they
  walk in. A count fixes the record. A request goes to the checkout. Between the shoppers,
  buyers of earlier days bring items back, now and then a unit goes missing, and the late sales
  of an earlier day are keyed in.
- At the close the recorded units go to the observed layer and the true shelf to the hidden one.
- After the close the back office does its evening: it orders, pays bills and closes the books.

On a day the store is closed nobody comes in, so nothing is sold, brought back or lost. The
owner's side goes on as usual, and so do the closing rows.

A store can close for good, on an evening its back office says so. Its rows then end as they would
in a shorter run that stops on that day. What was still on its way never comes.

A late sale happens when it happens: the item leaves the shelf and the shopper's outcome is
written. Its row, its number and its place on the record wait for the moment it is keyed in, which
is an event of its own among the others of that day. Until then nothing in the records shows that
it is missing: no gap in the numbers, and no record that is lower than its rows say. So someone
who counts the shelf before that moment finds a unit too few, corrects the record, and the entry
then takes the unit off once more.

Going day by day matters. A day's shoppers are only made when the days before it are over, so
they can react to a price the owner set the evening before, and the owner can only ever react
to days that have already been.
"""

from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, field, fields, replace
from datetime import date, datetime, timedelta

from jambo_ml.simulate.core.checks import (
    check_closed_day,
    check_evening,
    check_exchange,
    check_floor_day,
    check_late_entry,
    check_late_spell,
    check_loss,
    check_morning,
    check_put_back,
    check_request,
    check_return_visit,
    check_rung_up,
    check_scenario,
    check_try_on,
    check_typed_units,
    check_who_asks,
    check_who_comes,
    check_who_comes_again,
    check_who_moves_on,
    check_who_waits,
    offered_on,
)
from jambo_ml.simulate.core.clock import BusinessDay, business_days, local_day
from jambo_ml.simulate.core.interfaces import (
    Adjustment,
    Cleared,
    DayDemand,
    Delivery,
    FloorDay,
    LateEntry,
    LateSpell,
    Loss,
    Morning,
    PatientDemand,
    Request,
    ReturnVisit,
    Service,
    StoreScenario,
    Unserved,
    VariantInfo,
    first_open_day,
)
from jambo_ml.simulate.core.ordering import EventKind, Scheduled, in_processing_order
from jambo_ml.simulate.core.owner_view import OwnerRecords
from jambo_ml.simulate.inventory.checkout import checkout
from jambo_ml.simulate.inventory.ledger import Inventory
from jambo_ml.simulate.observations.hidden import (
    EXCHANGE,
    NOBODY_FREE,
    NOT_FOUND,
    NOT_WON,
    AdjustmentCause,
    Clearance,
    DeferredOrder,
    DeliveryPlan,
    Employee,
    HelpedShopper,
    HiddenLog,
    HitAgain,
    LastingLossBegun,
    MarkdownCoin,
    NotOnTheWall,
    NotServed,
    OpeningBalance,
    OrderTooSmall,
    OwnerCancellation,
    OwnerEvening,
    PhysicalBalance,
    RangeDrop,
    ReceiptError,
    RequestOutcome,
    RescueStep,
    ReturnReason,
    SaleEnteredLate,
    ShopperKind,
    StayedHome,
    StockLoss,
    StoreClosing,
    SupplierEnding,
    TrafficDay,
    TriedOn,
    UnspokenWish,
    WaitingBox,
    WaitingShopper,
    WalkedOut,
    WonBack,
    WrongBox,
    WrongRing,
    is_first_ask,
)
from jambo_ml.simulate.observations.observed import (
    AdviceGiven,
    BrandDeal,
    CashBalance,
    CatalogRow,
    ObservedAdjustment,
    ObservedAnswer,
    ObservedLog,
    ObservedOffer,
    ObservedOrder,
    ObservedPosting,
    ObservedReceipt,
    ObservedReturn,
    ObservedSale,
    OpeningStock,
    PassedOver,
    PriceChange,
    PriceListChange,
    RequestNote,
    StockSnapshot,
    StoreDay,
    StoreProfile,
    WorkedShift,
    WriteOff,
)

# The hidden cause of a change to the record that came from counting the shelf.
RECOUNT = "recount"
# And the one of a change that came from clearing out what was left of an item.
CLEARED = "cleared"
# And the cause when somebody writes off what broke.
WRITTEN_OFF = "written off"

A_DAY = timedelta(days=1)


@dataclass
class _Rows:
    """Everything a run has written so far. The lists are named after the tables."""

    sales: list[ObservedSale] = field(default_factory=list)
    snapshots: list[StockSnapshot] = field(default_factory=list)
    adjustments: list[ObservedAdjustment] = field(default_factory=list)
    catalog: list[CatalogRow] = field(default_factory=list)
    opening_stock: list[OpeningStock] = field(default_factory=list)
    purchase_orders: list[ObservedOrder] = field(default_factory=list)
    receipts: list[ObservedReceipt] = field(default_factory=list)
    price_changes: list[PriceChange] = field(default_factory=list)
    postings: list[ObservedPosting] = field(default_factory=list)
    cash: list[CashBalance] = field(default_factory=list)
    returns: list[ObservedReturn] = field(default_factory=list)
    stores: list[StoreProfile] = field(default_factory=list)
    store_days: list[StoreDay] = field(default_factory=list)
    supplier_answers: list[ObservedAnswer] = field(default_factory=list)
    write_offs: list[WriteOff] = field(default_factory=list)
    request_notes: list[RequestNote] = field(default_factory=list)
    advice_given: list[AdviceGiven] = field(default_factory=list)
    supplier_offers: list[ObservedOffer] = field(default_factory=list)
    brand_deals: list[BrandDeal] = field(default_factory=list)
    passed_over: list[PassedOver] = field(default_factory=list)
    price_list_changes: list[PriceListChange] = field(default_factory=list)
    shifts: list[WorkedShift] = field(default_factory=list)

    outcomes: list[RequestOutcome] = field(default_factory=list)
    balances: list[PhysicalBalance] = field(default_factory=list)
    adjustment_causes: list[AdjustmentCause] = field(default_factory=list)
    traffic: list[TrafficDay] = field(default_factory=list)
    opening_balances: list[OpeningBalance] = field(default_factory=list)
    delivery_plans: list[DeliveryPlan] = field(default_factory=list)
    deferred_orders: list[DeferredOrder] = field(default_factory=list)
    return_reasons: list[ReturnReason] = field(default_factory=list)
    losses: list[StockLoss] = field(default_factory=list)
    receipt_errors: list[ReceiptError] = field(default_factory=list)
    late_entries: list[SaleEnteredLate] = field(default_factory=list)
    range_drops: list[RangeDrop] = field(default_factory=list)
    owner_cancellations: list[OwnerCancellation] = field(default_factory=list)
    clearances: list[Clearance] = field(default_factory=list)
    closings: list[StoreClosing] = field(default_factory=list)
    supplier_endings: list[SupplierEnding] = field(default_factory=list)
    rescue_steps: list[RescueStep] = field(default_factory=list)
    shopper_kinds: list[ShopperKind] = field(default_factory=list)
    tried_on: list[TriedOn] = field(default_factory=list)
    stayed_home: list[StayedHome] = field(default_factory=list)
    won_back: list[WonBack] = field(default_factory=list)
    lasting_losses: list[LastingLossBegun] = field(default_factory=list)
    waiting_shoppers: list[WaitingShopper] = field(default_factory=list)
    unspoken_wishes: list[UnspokenWish] = field(default_factory=list)
    not_on_the_wall: list[NotOnTheWall] = field(default_factory=list)
    walked_out: list[WalkedOut] = field(default_factory=list)
    wrong_rings: list[WrongRing] = field(default_factory=list)
    wrong_boxes: list[WrongBox] = field(default_factory=list)
    orders_too_small: list[OrderTooSmall] = field(default_factory=list)
    hits_again: list[HitAgain] = field(default_factory=list)
    not_served: list[NotServed] = field(default_factory=list)
    helped: list[HelpedShopper] = field(default_factory=list)
    employees: list[Employee] = field(default_factory=list)
    waiting_boxes: list[WaitingBox] = field(default_factory=list)
    owner_evenings: list[OwnerEvening] = field(default_factory=list)
    markdown_coins: list[MarkdownCoin] = field(default_factory=list)

    def as_logs(self) -> tuple[ObservedLog, HiddenLog]:
        """The two output layers. A table without a list here is an error, never a gap."""

        def tables(log_type: type) -> dict[str, tuple[object, ...]]:
            return {table.name: tuple(getattr(self, table.name)) for table in fields(log_type)}

        return ObservedLog(**tables(ObservedLog)), HiddenLog(**tables(HiddenLog))


@dataclass(frozen=True)
class _NewPrice:
    """The event of a price at the till changing."""

    variant_id: str


@dataclass(frozen=True)
class _Recount:
    """The event of someone counting one variant on the shelf."""

    variant_id: str


@dataclass(frozen=True)
class _ClearOut:
    """The event of all that is left of one variant leaving the store in one go."""

    variant_id: str


@dataclass(frozen=True)
class _Sold:
    """One item that was sold: everything its row will say once it is written."""

    request_id: str
    outcome: int  # the place of the request's row in the outcomes
    at: datetime
    day: date
    variant_id: str  # what left the shelf
    rung_up: str  # what the till was told: nearly always the same. The books only know this one
    paid_cents: int
    discount_bps: int
    # If the buyer brings it back: on which day, and how. See _return_of for the end of the run.
    comes_back: tuple[BusinessDay, ReturnVisit] | None


@dataclass(frozen=True)
class _BroughtBack:
    """The event of a buyer coming back with what they bought."""

    sold: _Sold
    visit: ReturnVisit


@dataclass(frozen=True)
class _LeavesUnheard:
    """The event of somebody who sees that their shoe is not there and asks nobody for it."""

    wants: Request
    asks_for_second: bool  # their second wish is a request of its own today


@dataclass(frozen=True)
class _LeavesUnserved:
    """The event of somebody who came for something and leaves because of the staff."""

    person: Unserved


@dataclass(frozen=True)
class _Lands:
    """The event of a box that is booked in at the door and waits to be unpacked."""

    delivery: Delivery


@dataclass(frozen=True)
class _Unpacked:
    """The event of a box that has waited, and is on the shelf now."""

    delivery_id: str


@dataclass(frozen=True)
class _KeyedIn:
    """The event of a late sale reaching the records."""

    sold: _Sold
    cause: str


class StoreRun:
    """One store's run: its stock, and the numbers that carry on from one day to the next."""

    def __init__(self, run_id: str, scenario: StoreScenario) -> None:
        self.run_id = run_id
        self.scenario = scenario
        self.rows = _Rows()
        self.days = business_days(scenario.store, scenario.first_day, scenario.days)
        self.day_of = {day.day: day for day in self.days}
        check_scenario(scenario, self.days)
        # The stock is set up once, here. After this only events change it.
        self.inventory = Inventory(scenario.opening_units, scenario.opening_record)
        self.owner_records = OwnerRecords(self.inventory.record)
        self.back_office = None if scenario.back_office is None else scenario.back_office.fresh()
        self.memory = None if scenario.memory is None else scenario.memory.fresh()
        # Of today's shoppers, who stays at home: everyone, and those who would have asked.
        self.staying_home = (0, 0)
        # And who comes only because the owner tried to win shoppers back, counted the same way.
        self.came_for_it = (0, 0)
        # The last day on which each variant had a unit at the opening, for who goes by the wall.
        self.last_there: dict[str, date] = {}
        # Today's: the shoes that are there, who leaves unheard, what everybody wanted whose request
        # is another one now, by its id, and each wish that is asked for another shoe, by its own.
        self.on_the_wall: set[tuple[str, ...]] = set()
        # The shoes that are there and that somebody did not see today, by the id of each wish.
        self.overlooked: dict[str, set[tuple[str, ...]]] = {}
        self.unheard: list[_LeavesUnheard] = []
        self.asks_today = 0
        self.answered_from = 0  # the row of outcomes that the shopper at the till begins
        self.wanted_today: Mapping[str, Request] = {}
        self.wanted_instead: dict[str, Request] = {}
        self.patience = None if scenario.patience is None else scenario.patience.fresh()
        # Today's, and for everybody who still waits the place of their row, by their visit.
        self.patient_day: PatientDemand | None = None
        self.waiting: dict[str, int] = {}
        self.hope = None if scenario.hope is None else scenario.hope.fresh()
        # Of those who come again today, the id of the first request they made, by today's.
        self.again_today: Mapping[str, str] = {}
        # What each of those first asked for who left with nothing and have not got it since.
        self.let_down: dict[str, Request] = {}
        # The variants of which a box brought a unit since the last evening the store was open.
        self.came_in: set[str] = set()
        # Of those who came today and asked for the first time: how many people, and how many of
        # them left with nothing at all.
        self.asked = self.disappointed = 0
        # Today's requests of everybody who left with nothing at all, also of who came again.
        self.empty_handed: list[Request] = []
        self.morning: Morning | None = None  # today's, of the back office
        self.crew = None if scenario.crew is None else scenario.crew.fresh()
        self.floor_day: FloorDay | None = None  # today's, of the staff
        # What landed and is not on the shelf yet, by the delivery's id, with when it landed.
        self.in_the_back: dict[str, tuple[Delivery, datetime]] = {}
        # What the till charges today, and the discounts already in those prices.
        self.price_cents = dict(scenario.price_cents)
        self.discount_bps: dict[str, int] = {}
        # Every list price as of today, and the new ones still to come, by their day.
        self.list_price_cents = dict(scenario.price_cents)
        self.new_prices: dict[date, list[VariantInfo]] = {}
        for variant in scenario.variants:
            for new in variant.new_prices:
                self.new_prices.setdefault(new.day, []).append(variant)
        # The shoes that the owner dropped from the range, each a style and a colour.
        self.dropped: set[tuple[str, ...]] = set()
        # Items that will come back, by the day they do. Known here from the moment of the
        # sale, and to nobody in the store before that day.
        self.coming_back: dict[date, list[Scheduled]] = {}
        # Late sales that still have to be keyed in, by the day that happens.
        self.to_key_in: dict[date, list[Scheduled]] = {}
        self.late_spell: LateSpell | None = None  # today's, if there is one
        # Items the store has not heard of yet, by the day they are listed. One whose day is
        # after the run is never listed, and nothing in the store's records mentions it.
        self.to_list: dict[date, list[VariantInfo]] = {}
        for variant in scenario.variants:
            if (listed := scenario.listed_later.get(variant.variant_id)) is not None:
                self.to_list.setdefault(listed, []).append(variant)
        self.sequence = 0
        self.observed_count = 0
        self.used_ids: set[str] = set()

    def run(self) -> tuple[ObservedLog, HiddenLog]:
        self._write_opening()
        adjustments = [
            Scheduled(a.at, EventKind.COUNT, a.adjustment_id, a) for a in self.scenario.adjustments
        ]
        for number, day in enumerate(self.days, start=1):
            self._write_day(number, day)
            # An adjustment made after closing time belongs to the next day's events. The owner
            # finds it in the system in the morning, so it is processed before the day is planned.
            self._process([event for event in adjustments if event.at < day.opens_at])
            self._write_catalog(self.to_list.pop(day.day, ()), day)
            self._write_passed_over(day)
            self._write_new_prices(day)
            if self.crew is None:
                self.late_spell = self._late_spell_of(day)
            self.asked = self.disappointed = 0
            self.empty_handed = []
            due = [event for event in adjustments if day.opens_at <= event.at <= day.closes_at]
            adjustments = [event for event in adjustments if event.at > day.closes_at]
            self._process(
                [
                    *due,
                    *self.to_key_in.pop(day.day, ()),
                    *self._troubles_of(day),
                    *self._mornings_events(day),
                    *self._shoppers_and_close(day),
                ]
            )
            self._remember()
            self._let_hope(day)
            self._write_shifts(day)
            if self._evening(day):
                adjustments = []  # of days that this store does not have any more
                break
        # What is keyed in after the last day still has its rows. They say when it became
        # available, which is after the run, so nothing in the run ever saw them. That moment is
        # the one it has in a longer run. The numbers of these rows are not: a longer run first
        # numbers what else happens before that moment.
        still_to_come = [event for events in self.to_key_in.values() for event in events]
        self._process([*adjustments, *still_to_come])
        for delivery, landed in self.in_the_back.values():
            self._write_waiting_box(delivery, landed, None)
        return self.rows.as_logs()

    # --- Which days the store is open ---

    def _is_open(self, day: BusinessDay) -> bool:
        return day.day not in self.scenario.closed_days

    def _open_day_from(self, day: date) -> BusinessDay:
        """This day if the store is open on it, or else the next one it is, in the run or after."""
        day = first_open_day(day, self.scenario.closed_days)
        return self.day_of.get(day) or business_days(self.scenario.store, day, 1)[0]

    # --- Collecting the day's events ---

    def _troubles_of(self, day: BusinessDay) -> list[Scheduled]:
        """The items that come back today, and the units that go missing.

        This is asked before the day begins, so what goes missing was in the store overnight.
        """
        losses = [loss for loss in self.scenario.losses if day.opens_at <= loss.at < day.closes_at]
        if self.scenario.troubles is not None and self._is_open(day):
            drawn = self.scenario.troubles.losses_on(day, self._shelf_of_listed())
            for loss in drawn:
                check_loss(self.scenario, loss, [day])
            losses.extend(drawn)
        return [
            *self.coming_back.pop(day.day, ()),
            *(Scheduled(loss.at, EventKind.LOSS, loss.loss_id, loss) for loss in losses),
        ]

    def _shelf_of_listed(self) -> Mapping[str, int]:
        """What is on the shelf of the items the store has heard of. The others have nothing."""
        shelf = self.inventory.shelf
        unheard = {v.variant_id for variants in self.to_list.values() for v in variants}
        return {v: units for v, units in shelf.items() if v not in unheard} if unheard else shelf

    def _late_spell_of(self, day: BusinessDay) -> LateSpell | None:
        """The part of today, if any, whose sales reach the records late."""
        if self.scenario.troubles is None or not self._is_open(day):
            return None
        troubles = self.scenario.troubles
        if self.floor_day is None:
            spell = troubles.late_spell(day)
        else:
            spell = troubles.late_spell(day, likelier=self.floor_day.mistakes)
        if spell is not None:
            check_late_spell(self.scenario, spell, day)
        return spell

    def _mornings_events(self, day: BusinessDay) -> list[Scheduled]:
        """What the back office has settled for today: deliveries, prices, counts, clearings."""
        if self.back_office is None:
            return []
        visible = self.owner_records.view_at(day.opens_at)
        morning = self.back_office.morning(day, visible)
        check_morning(self.scenario, day.day, morning, self.dropped)
        self.morning = morning

        def event(kind: EventKind, key: str, payload: object) -> Scheduled:
            return Scheduled(day.opens_at, kind, key, payload)

        return [
            *(
                event(EventKind.RECEIPT, d.event_id, d)
                for d in morning.deliveries
                if not self._waits_to_be_unpacked(d)
            ),
            *(
                event(
                    EventKind.PRICE_CHANGE, f"price/{day.day}/{variant_id}", _NewPrice(variant_id)
                )
                for variant_id in self._set_prices(morning)
            ),
            *(
                event(EventKind.COUNT, f"recount/{day.day}/{variant_id}", _Recount(variant_id))
                for variant_id in morning.recounts
            ),
            # Somebody goes to the shelf for it, as for a count, so it has the same place in the
            # order: after a box that comes at the opening, and before every later shopper.
            *(
                event(EventKind.COUNT, f"clearing/{day.day}/{variant_id}", _ClearOut(variant_id))
                for variant_id in morning.clearings
            ),
        ]

    def _set_prices(self, morning: Morning) -> list[str]:
        """Put today's prices in the till. Returns the variants whose price is a new one."""
        # A variant on its first day on sale has no price from yesterday. Its list price is
        # what a buyer would have expected, so that is what it is compared with.
        before = {**self.list_price_cents, **self.price_cents}
        self.price_cents = dict(morning.price_cents)
        self.discount_bps = dict(morning.discount_bps)
        return [v for v, cents in self.price_cents.items() if cents != before[v]]

    def _shoppers_and_close(self, day: BusinessDay) -> list[Scheduled]:
        """The day's requests, its close and, with a demand source, its line of traffic."""
        requests = [r for r in self.scenario.requests if day.opens_at <= r.at < day.closes_at]
        events = [Scheduled(day.closes_at, EventKind.CLOSE, f"close/{day.day}", day)]
        if self.scenario.demand is not None:
            demand = self.scenario.demand.requests_for(day, dict(self.discount_bps))
            if not self._is_open(day):
                check_closed_day(self.scenario, demand, day)
            # Who stays at home goes by the number of the visit, so the others join after it.
            demand = self._who_is_won_back(day, self._who_comes(day, demand))
            demand = self._who_asks(day, demand)
            demand = self._who_waits(day, demand)
            # After those above, so that none sends somebody home or to the wall who comes again.
            demand = self._who_comes_again(day, demand)
            demand = self._who_is_helped(day, demand)
            demand, more = self._who_is_served(day, demand)
            events.extend(more)
            for person in self.unheard:
                check_request(self.scenario, person.wants, [day])
                key = person.wants.request_id
                events.append(Scheduled(person.wants.at, EventKind.REQUEST, key, person))
            for request in demand.requests:
                check_request(self.scenario, request, [day])
            for visitor in demand.tried_on:
                check_try_on(self.scenario, visitor, day)
            requests.extend(demand.requests)
            self.asks_today = len(demand.requests)
            events.append(Scheduled(day.closes_at, EventKind.CLOSE, f"traffic/{day.day}", demand))
        elif self.crew is not None:
            events.extend(self._who_is_served(day, DayDemand(0))[1])
        events.extend(Scheduled(r.at, EventKind.REQUEST, r.request_id, r) for r in requests)
        return events

    def _who_comes(self, day: BusinessDay, made: DayDemand) -> DayDemand:
        """The shoppers the demand source made, less those who stay at home."""
        if self.memory is None:
            return made
        came = self.memory.who_comes(day, made)
        check_who_comes(self.scenario, made, came)
        self.staying_home = (made.visits - came.visits, len(made.requests) - len(came.requests))
        return came

    def _who_is_won_back(self, day: BusinessDay, made: DayDemand) -> DayDemand:
        """These shoppers, and with them those whom the owner's own effort brings in today."""
        self.came_for_it = (0, 0)
        share = 0.0 if self.morning is None else self.morning.more_visits
        if share == 0 or not self._is_open(day):
            return made
        more = self.scenario.demand.more_requests(day, dict(self.discount_bps), share)
        self.came_for_it = (more.visits, len(more.requests))
        return DayDemand(
            made.visits + more.visits,
            (*made.requests, *more.requests),
            (*made.tried_on, *more.tried_on),
        )

    def _who_asks(self, day: BusinessDay, made: DayDemand) -> DayDemand:
        """These shoppers with what they ask for, now that they see which shoes are there."""
        self.unheard, self.wanted_today, self.wanted_instead = [], {}, {}
        self.overlooked = {}
        if self.scenario.wall is None:
            return made
        there = self._there_at_the_opening()
        self.last_there |= dict.fromkeys(there, day.day)
        if not self._is_open(day):
            return made
        last_there = dict(self.last_there)
        if self.scenario.wall_places is not None:
            visible = self.owner_records.view_at(day.opens_at)
            back = self.scenario.wall_places.in_the_back(day, there, visible)
            shoes = self.scenario.shoes
            if not back <= there or {shoes[v] for v in back} & {shoes[v] for v in there - back}:
                raise ValueError(f"{self.scenario.store.store_id}: half a shoe is on the wall")
            there -= back
            # To a shopper it is as if it had gone yesterday.
            last_there |= dict.fromkeys(back, day.day - timedelta(days=1))
        said = self.scenario.wall.who_asks(day, made, dict(self.discount_bps), last_there)
        if said.made is not None:
            check_who_moves_on(self.scenario, made, said.made, there)
            made = said.made
        check_who_asks(self.scenario, made, said, there)
        self.wanted_today = said.wanted
        self.on_the_wall = {self.scenario.shoes[variant_id] for variant_id in there}
        for wants in made.requests:
            if unseen := said.overlooked.get(wants.request_id):
                for wish in (wants, wants.second):
                    if wish is not None:
                        self.overlooked[wish.request_id] = {self.scenario.shoes[v] for v in unseen}
        asks = {request.request_id: request for request in said.demand.requests}
        for name, wants in said.wanted.items():
            ask, second = asks.get(name), wants.second
            if ask is None:
                also = None if second is None else asks.get(second.request_id)
                self.unheard.append(_LeavesUnheard(wants, asks_for_second=also is not None))
            else:
                also = ask.second
                if ask.first_choice != wants.first_choice:
                    self.wanted_instead[name] = wants
            if also is not None and also.first_choice != second.first_choice:
                self.wanted_instead[second.request_id] = second
        return said.demand

    def _there_at_the_opening(self) -> set[str]:
        """The variants with a unit when the doors open today, once the boxes are in."""
        there = {v for v, units in self.inventory.shelf.items() if units > 0}
        if self.morning is not None:
            boxes = [d for d in self.morning.deliveries if not self._waits_to_be_unpacked(d)]
            there |= {box.variant_id for box in boxes if box.received}
            there -= set(self.morning.clearings)
        return there

    def _who_waits(self, day: BusinessDay, made: DayDemand) -> DayDemand:
        """These shoppers, less those who go home to wait for a markdown, and with who is back."""
        self.patient_day = None
        if self.patience is None or not self._is_open(day):
            return made
        said = self.patience.who_waits(day, made, dict(self.discount_bps))
        rows, back = self.rows.waiting_shoppers, self.waiting.keys() & set(said.comes.values())
        wanted = {visit_id: rows[self.waiting[visit_id]].variant_id for visit_id in back}
        check_who_waits(self.scenario, made, said, wanted)
        self.patient_day = said
        return said.demand

    def _write_who_waits(self, event: Scheduled, said: PatientDemand) -> None:
        """Write down who went home today, and put the day in the rows of those who are back."""
        rows, today = self.rows.waiting_shoppers, self._local_day(event.at)
        for visit_id in said.comes.values():
            place = self.waiting.pop(visit_id)
            rows[place] = replace(rows[place], came_back_day=today)
        for request in said.waits:
            self.waiting[request.request_id] = len(rows)
            rows.append(
                WaitingShopper(
                    **self._hidden(event.at, event.key),
                    day=today,
                    visit_id=request.request_id,
                    variant_id=request.first_choice,
                    came_back_day=None,
                )
            )
            if (wanted := self.wanted_instead.get(request.request_id)) is not None:
                # They saw another shoe first, and it is that one that they wait for.
                self._write_not_on_the_wall(wanted, request.first_choice)

    def _who_comes_again(self, day: BusinessDay, made: DayDemand) -> DayDemand:
        """These shoppers, and with them those who come again for what was gone."""
        self.again_today = {}
        if self.hope is None or not self._is_open(day):
            return made
        said = self.hope.who_comes_again(day, made)
        check_who_comes_again(self.scenario, made, said, self.let_down)
        self.again_today = said.again
        return said.demand

    def _who_is_helped(self, day: BusinessDay, made: DayDemand) -> DayDemand:
        """These shoppers, less those who walk out because nobody finds what is there."""
        room = self.scenario.room
        if room is None or not self._is_open(day):
            return made
        there = self._there_at_the_opening()
        units = sum(units for units in self.inventory.shelf.values() if units > 0)
        asks = [r.request_id for r in made.requests if r.first_choice in there]
        gone = dict.fromkeys(room.not_found(units, asks), NOT_FOUND)
        for request in made.requests:
            if request.request_id not in gone:
                continue
            wanted = self.wanted_instead.pop(request.request_id, request).first_choice
            self.rows.walked_out.append(
                WalkedOut(
                    **self._hidden(request.at, request.request_id),
                    wanted=wanted,
                    was_there=wanted in there,
                    why=gone[request.request_id],
                )
            )
            # Whoever came again goes on hoping, and to everybody else the shop was no help.
            self.again_today.pop(request.request_id, None)
            if is_first_ask(request.request_id):
                self.asked += 1
                self.disappointed += 1
        left = tuple(r for r in made.requests if r.request_id not in gone)
        return replace(made, requests=left)

    def _who_is_served(
        self, day: BusinessDay, made: DayDemand
    ) -> tuple[DayDemand, list[Scheduled]]:
        """These shoppers as far as somebody helps them, and what else happens on the floor today.

        That is who leaves without being served, and the boxes that land and are unpacked.
        """
        if self.crew is None:
            return made, []
        landed = () if self.morning is None else self.morning.deliveries
        landed = tuple(d for d in landed if self._waits_to_be_unpacked(d))
        hours_bps = 10_000 if self.morning is None else self.morning.hours_bps
        said = self.crew.day(day, made, landed, hours_bps=hours_bps, is_open=self._is_open(day))
        self.in_the_back |= {d.event_id: (d, day.opens_at) for d in landed}
        check_floor_day(self.scenario, day, made, said, self._is_open(day))
        self.floor_day = said
        self.late_spell = self._late_spell_of(day)
        for new in said.new_faces:
            self.rows.employees.append(
                Employee(
                    **self._hidden(day.opens_at, f"employee/{new.person_id}"),
                    person_id=new.person_id,
                    began=new.began,
                    ability=new.ability,
                )
            )
        came = {request.request_id: request for request in made.requests}
        quiet = {}
        for request in said.demand.requests:
            whole = came[request.request_id]
            if whole.second is not None and request.second is None:
                # Nobody asked them what else they need, and they said nothing.
                quiet[request.request_id] = self.wanted_today.get(request.request_id, whole)
        self.wanted_today = {**self.wanted_today, **quiet}
        events = [
            Scheduled(
                one.request.at, EventKind.REQUEST, one.request.request_id, _LeavesUnserved(one)
            )
            for one in said.left
        ]
        if self.crew.books_boxes == "at the door":
            events += [
                Scheduled(day.opens_at, EventKind.RECEIPT, d.event_id, _Lands(d)) for d in landed
            ]
        for delivery_id, at in said.on_the_shelf.items():
            if delivery_id in self.in_the_back:  # if not, it was cleared out before
                events.append(
                    Scheduled(at, EventKind.RECEIPT, f"shelf/{delivery_id}", _Unpacked(delivery_id))
                )
        return said.demand, events

    def _waits_to_be_unpacked(self, delivery: Delivery) -> bool:
        """Whether this is a box that somebody has to unpack, and not only news of an order."""
        return bool(delivery.received) and self.crew is not None and bool(self.crew.books_boxes)

    def _service_of(self, request_id: str) -> Service | None:
        """Who helps this visitor today. What else they want is for the same person."""
        if self.floor_day is None:
            return None
        served = self.floor_day.served
        return served.get(request_id) or served.get(request_id.removesuffix("/2"))

    def _let_hope(self, day: BusinessDay) -> None:
        """Say who left with nothing at all today, and what came in."""
        if self.hope is None or not self._is_open(day):
            return
        nothing = {request.request_id: request for request in self.empty_handed}
        for request_id, person in self.again_today.items():
            if request_id not in nothing:
                del self.let_down[person]  # they have it now, or something instead of it
        for request_id, request in nothing.items():
            self.let_down.setdefault(self.again_today.get(request_id, request_id), request)
        self.hope.after_close(day, let_down=self.empty_handed, came_in=frozenset(self.came_in))
        self.came_in.clear()

    def _remember(self) -> None:
        """Tell the shoppers' memory how the day went."""
        if self.memory is None:
            return
        self.memory.after_close(
            asked=self.asked,
            disappointed=self.disappointed,
            stayed_away=self.staying_home[1],
        )

    # --- Processing them ---

    def _process(self, events: Iterable[Scheduled]) -> None:
        for event in in_processing_order(events):
            self._take_id(event.key)
            match event.payload:
                case Delivery() as delivery:
                    self._receive(event, delivery)
                case _NewPrice(variant_id):
                    self._change_price(event, variant_id)
                case _BroughtBack() as back:
                    self._take_back(event, back)
                case Request() as request:
                    self._serve(event, request)
                case _LeavesUnheard() as person:
                    self._leave_unheard(person)
                case _LeavesUnserved(person):
                    self._leave_unserved(person)
                case _Lands(delivery):
                    self._book_in(event, delivery)
                case _Unpacked(delivery_id):
                    self._unpack(event, delivery_id)
                case _KeyedIn() as entry:
                    self._key_in(event, entry)
                case Loss() as loss:
                    self._lose(event, loss)
                case Adjustment(variant_id=variant_id, delta_units=units, cause=cause):
                    self._adjust(event, variant_id, units, cause)
                case _Recount(variant_id):
                    # Only now does anyone look at the shelf. The record is set to what is there,
                    # or to what whoever counts writes down.
                    # A box that is booked in and still closed counts too: it stands there.
                    there = self.inventory.physical(variant_id) + self._booked_and_closed(
                        variant_id
                    )
                    if there:
                        there = max(0, there + self.morning.miscounts.get(variant_id, 0))
                    difference = there - self.inventory.recorded(variant_id)
                    self._adjust(event, variant_id, difference, RECOUNT)
                case _ClearOut(variant_id):
                    self._clear_out(event, variant_id)
                case BusinessDay() as day:
                    self._close(event, day)
                case DayDemand() as demand:
                    self._count_traffic(event, demand)

    def _receive(self, event: Scheduled, delivery: Delivery) -> None:
        # Cancelled units never existed for the store. What arrived goes on the shelf, and what
        # someone typed in goes on the record. The store's own row can only show the second.
        typed = self._typed_units(delivery)
        self.inventory.receive(
            delivery.event_id, delivery.variant_id, delivery.received, recorded_units=typed
        )
        if delivery.received:
            self.came_in.add(delivery.variant_id)
        self._write_receipt(event, delivery, typed)

    def _book_in(self, event: Scheduled, delivery: Delivery) -> None:
        """Somebody goes by the slip on the box. What is in it is not on the shelf yet."""
        typed = self._typed_units(delivery)
        self.inventory.book_in(delivery.event_id, delivery.variant_id, typed)
        self._write_receipt(event, delivery, typed)

    def _unpack(self, event: Scheduled, delivery_id: str) -> None:
        """What was in this box is on the shelf now, and on the record if it was not before."""
        if delivery_id not in self.in_the_back:
            return  # it was cleared out this morning, before anybody got to it
        delivery, landed = self.in_the_back.pop(delivery_id)
        if self.crew.books_boxes == "at the door":
            self.inventory.receive(event.key, delivery.variant_id, delivery.received, 0)
            self.came_in.add(delivery.variant_id)
        else:
            self._take_id(delivery_id, counts=False)
            self._receive(replace(event, key=delivery_id), delivery)
        self._write_waiting_box(delivery, landed, event.at)

    def _booked_and_closed(self, variant_id: str) -> int:
        """The units of this variant that are on the record, in boxes nobody has opened."""
        if self.crew is None or self.crew.books_boxes != "at the door":
            return 0
        boxes = (delivery for delivery, _ in self.in_the_back.values())
        return sum(box.received for box in boxes if box.variant_id == variant_id)

    def _write_waiting_box(
        self, delivery: Delivery, landed: datetime, on_shelf_at: datetime | None
    ) -> None:
        self.rows.waiting_boxes.append(
            WaitingBox(
                **self._hidden(landed, delivery.event_id),
                variant_id=delivery.variant_id,
                units=delivery.received,
                booked_at_the_door=self.crew.books_boxes == "at the door",
                on_shelf_at=on_shelf_at,
            )
        )

    def _write_receipt(self, event: Scheduled, delivery: Delivery, typed: int) -> None:
        seen = ObservedReceipt(
            **self._observed(event.at),
            day=self._local_day(event.at),
            delivery_id=delivery.event_id,
            order_id=delivery.order_id,
            variant_id=delivery.variant_id,
            received_units=typed,
            cancelled_units=delivery.cancelled,
        )
        self.rows.receipts.append(seen)
        self.owner_records.add(seen)
        if delivery.answer is not None:
            self._write_answer(seen, delivery.answer.more_from)
        if typed != delivery.received:
            self.rows.receipt_errors.append(
                ReceiptError(
                    **self._hidden(event.at, event.key),
                    variant_id=delivery.variant_id,
                    observed_event_id=seen.event_id,
                    true_units=delivery.received,
                    typed_units=typed,
                )
            )

    def _write_answer(self, seen: ObservedReceipt, more_from: date | None) -> None:
        """Write down what the supplier said with an order it called off.

        It is one message, written to two tables, so both rows have one number. With a number of its
        own a gap would show where an answer was to whoever does not have this table.
        """
        answer = ObservedAnswer(
            run_id=seen.run_id,
            store_id=seen.store_id,
            event_id=seen.event_id,
            sequence=seen.sequence,
            at=seen.at,
            available_at=seen.available_at,
            day=seen.day,
            order_id=seen.order_id,
            variant_id=seen.variant_id,
            more_from_day=more_from,
        )
        self.rows.supplier_answers.append(answer)
        self.owner_records.add(answer)

    def _typed_units(self, delivery: Delivery) -> int:
        """What someone types into the stock system for this delivery. Usually what came."""
        typed = self.scenario.typed_units.get(delivery.event_id)
        if typed is None:
            troubles = self.scenario.troubles
            if troubles is None:
                typed = delivery.received
            elif self.floor_day is None:
                typed = troubles.typed_units(delivery)
            else:
                typed = troubles.typed_units(delivery, likelier=self.floor_day.mistakes)
        check_typed_units(self.scenario, delivery, typed)
        return typed

    def _change_price(self, event: Scheduled, variant_id: str) -> None:
        self.rows.price_changes.append(
            PriceChange(
                **self._observed(event.at),
                day=self._local_day(event.at),
                variant_id=variant_id,
                price_cents=self.price_cents[variant_id],
                discount_bps=self.discount_bps.get(variant_id, 0),
            )
        )

    def _serve(self, event: Scheduled, request: Request) -> None:
        """One shopper, who can want two things. One receipt has both, so both are late or none."""
        late = self._late_entry_of(event)
        self.answered_from = len(self.rows.outcomes)
        if (service := self._service_of(request.request_id)) is not None:
            self.rows.helped.append(
                HelpedShopper(
                    **self._hidden(request.at, request.request_id),
                    person_id=service.person_id,
                    waited_minutes=service.waited_minutes,
                    rush=service.rush,
                    offered=service.offered,
                )
            )
        bought = [self._sell(request, late)]
        wants = self.wanted_today.get(request.request_id, request)
        if (second := request.second) is not None:
            self._take_id(second.request_id)
            if bought[0] or request.second_anyway:
                bought.append(self._sell(second, late))
            else:
                self._write_unspoken(wants.second)
        elif wants.second is not None:
            self._keep_quiet(wants.second, its_turn=bool(bought[0]) or wants.second_anyway)
        if is_first_ask(request.request_id):
            self._say_what_was_missed(event, request)
        sold = [one for one in bought if one is not None]
        if late is not None and sold:
            self._put_off(sold, late)
        if not sold:
            self.empty_handed.append(request)
        # One person who comes again and again must not spoil the store's name every time.
        if is_first_ask(request.request_id):
            self.asked += 1
            self.disappointed += not sold

    def _say_what_was_missed(self, event: Scheduled, request: Request) -> None:
        """Somebody may not have got the shoe they named. Perhaps the owner hears of it."""
        ears, answer = self.scenario.ears, self.rows.outcomes[self.answered_from]
        if answer.fulfilled_variant == request.first_choice:
            return
        if self.scenario.adviser_knows_all:
            self.back_office.tell_the_adviser(self._local_day(event.at), request.first_choice)
        if ears is None:
            return
        heard = ears.heard_as(request.request_id, request.first_choice, self.asks_today)
        if heard is None:
            return
        day = self._local_day(event.at)
        self.owner_records.add_heard(day, heard)
        if ears.notebook:
            # They write it up when the shop has shut.
            closed = self.day_of[day].closes_at
            self.rows.request_notes.append(
                RequestNote(
                    run_id=self.run_id,
                    store_id=self.scenario.store.store_id,
                    event_id=f"note/{len(self.rows.request_notes) + 1}",
                    sequence=len(self.rows.request_notes) + 1,
                    at=closed,
                    available_at=closed,
                    day=day,
                    variant_id=heard,
                )
            )

    def _leave_unserved(self, person: Unserved) -> None:
        """Somebody leaves without having asked. Whom nobody helped goes home with nothing."""
        request = person.request
        wanted = self.wanted_instead.get(request.request_id, request).first_choice
        self.rows.not_served.append(
            NotServed(
                **self._hidden(request.at, request.request_id),
                wanted=wanted,
                why=NOBODY_FREE if person.nobody_free else NOT_WON,
                waited_minutes=person.waited_minutes,
                person_id=person.person_id,
            )
        )
        if request.request_id in self.again_today:
            self.empty_handed.append(request)  # they still want what they came back for
        if not person.nobody_free:
            return
        if request.second is not None:
            self._keep_quiet(request.second, its_turn=False)
        if is_first_ask(request.request_id):
            self.asked += 1
            self.disappointed += 1

    def _leave_unheard(self, person: _LeavesUnheard) -> None:
        """Somebody sees that their shoe is not there and says nothing. Their first wish is not met.

        Nobody told them no, so neither the memory of the shoppers nor their hope hears of them.
        """
        wants = person.wants
        self._write_not_on_the_wall(wants, None)
        if wants.second is not None and not person.asks_for_second:
            self._keep_quiet(wants.second, its_turn=wants.second_anyway)

    def _keep_quiet(self, second: Request, *, its_turn: bool) -> None:
        """Write down a second wish that is not asked for because of what is on the wall.

        its_turn: they would have come to it. One that is there is in what they ask for instead of
        the first, so it falls away like one whose turn never came.
        """
        self._take_id(second.request_id)
        shoe = self.scenario.shoes[second.first_choice]
        sees_it = self.scenario.wall is None or (
            shoe in self.on_the_wall
            and shoe not in self.overlooked.get(second.request_id, frozenset())
        )
        if its_turn and not sees_it:
            self._write_not_on_the_wall(second, None)
        else:
            self._write_unspoken(second)

    def _write_unspoken(self, second: Request) -> None:
        self.rows.unspoken_wishes.append(
            UnspokenWish(
                **self._hidden(second.at, second.request_id),
                first_choice=second.first_choice,
                alternatives=second.alternatives,
            )
        )

    def _write_not_on_the_wall(self, wanted: Request, asked_for: str | None) -> None:
        self.rows.not_on_the_wall.append(
            NotOnTheWall(
                **self._hidden(wanted.at, wanted.request_id),
                wanted=wanted.first_choice,
                asked_for=asked_for,
            )
        )

    def _sell(self, request: Request, late: LateEntry | None) -> _Sold | None:
        """Answer one wish, and say what was sold. A late sale has no row yet."""
        till = self.scenario.till
        # With a till the record waits a moment: until it is known what the till was told.
        variant_id = checkout(request, self.inventory, on_record=late is None and till is None)
        self._look_for_it(request, variant_id)
        self._put_back(request)
        self.rows.outcomes.append(
            RequestOutcome(
                **self._hidden(request.at, request.request_id),
                first_choice=request.first_choice,
                alternatives=request.alternatives,
                fulfilled_variant=variant_id,
                sale_event_id=None,  # filled in when the sale has its row
                return_after_days=request.return_after_days,
            )
        )
        if (wanted := self.wanted_instead.get(request.request_id)) is not None:
            self._write_not_on_the_wall(wanted, request.first_choice)
        if request.kind is not None:
            self.rows.shopper_kinds.append(
                ShopperKind(**self._hidden(request.at, request.request_id), kind=request.kind)
            )
        if variant_id is None:
            return None
        rung_up = variant_id
        if till is not None:
            if (service := self._service_of(request.request_id)) is None:
                rung_up = till.rung_up_as(request.request_id, variant_id)
            else:
                rung_up = till.rung_up_as(request.request_id, variant_id, service.mistakes)
            if rung_up != variant_id:
                check_rung_up(self.scenario, request, variant_id, rung_up)
            if late is None:
                self.inventory.enter_sale(f"till/{request.request_id}", rung_up)
        day = self._local_day(request.at)
        sold = _Sold(
            request_id=request.request_id,
            outcome=len(self.rows.outcomes) - 1,
            at=request.at,
            day=day,
            variant_id=variant_id,
            rung_up=rung_up,
            # They pay what the till says, on the day they buy it.
            paid_cents=self.price_cents[rung_up],
            discount_bps=self.discount_bps.get(rung_up, 0),
            comes_back=self._return_of(request, day),
        )
        if sold.comes_back is not None:
            back_on, visit = sold.comes_back
            self.coming_back.setdefault(back_on.day, []).append(
                Scheduled(
                    back_on.opens_at + visit.after_opening,
                    EventKind.RETURN,
                    f"return/{request.request_id}",
                    _BroughtBack(sold, visit),
                )
            )
        if late is None:
            self._write_sale(sold, available_at=request.at)
        return sold

    def _put_back(self, request: Request) -> None:
        """What they tried on goes back into its box, or now and then into that of another size.

        INTERIM: this is after each wish. Who has two wishes is still in the store after the first.
        """
        if self.scenario.floor is None:
            return
        service = self._service_of(request.request_id)
        about = (request.request_id, request.first_choice, self.inventory.shelf)
        if service is None:
            mixed = self.scenario.floor.put_back_as(*about)
        else:
            mixed = self.scenario.floor.put_back_as(*about, service.mistakes)
        if mixed is None:
            return
        check_put_back(self.scenario, request, *mixed)
        pair, box = mixed
        self.inventory.mix_up(f"box/{request.request_id}", pair, box)
        self.rows.wrong_boxes.append(
            WrongBox(**self._hidden(request.at, request.request_id), pair=pair, box=box)
        )

    def _look_for_it(self, request: Request, got: str | None) -> None:
        """Whoever serves a shopper finds the shelf empty of what the record says is there.

        This goes by what the shopper asked for and did not get, and by the store's own record.
        """
        for variant_id in (request.first_choice, *request.alternatives):
            if variant_id == got:
                return
            if self.inventory.recorded(variant_id) > 0:
                self.owner_records.add_found_empty(self._local_day(request.at), variant_id)

    def _late_entry_of(self, event: Scheduled) -> LateEntry | None:
        """How a sale to this shopper would reach the records late, or None if it would not."""
        if event.key in self.scenario.late_entries:
            return self.scenario.late_entries[event.key]
        if self.late_spell is not None and event.at >= self.late_spell.begins_at:
            return self.late_spell.entry
        return None

    def _put_off(self, receipt: Sequence[_Sold], late: LateEntry) -> None:
        """Put one shopper's receipt down to be keyed in on the next day the store is open."""
        day = self._open_day_from(receipt[0].day + A_DAY)
        entered_at = day.opens_at + late.after_opening
        for sold in receipt:
            check_late_entry(self.scenario, sold.request_id, late, day)
            if sold.comes_back is not None and sold.comes_back[0] == day:
                # Nobody can refund a sale the system does not have. If the buyer is back before the
                # rest is keyed in, their receipt is keyed in while they stand there.
                entered_at = min(entered_at, day.opens_at + sold.comes_back[1].after_opening)
        for sold in receipt:
            self.to_key_in.setdefault(day.day, []).append(
                Scheduled(
                    entered_at,
                    EventKind.LATE_ENTRY,
                    f"entry/{sold.request_id}",
                    _KeyedIn(sold, late.cause),
                )
            )

    def _key_in(self, event: Scheduled, entry: _KeyedIn) -> None:
        """A late sale reaches the records: it gets its row, and the record goes down."""
        sold = entry.sold
        self.inventory.enter_sale(event.key, sold.rung_up)
        sale = self._write_sale(sold, available_at=event.at)
        self.rows.late_entries.append(
            SaleEnteredLate(
                **self._hidden(sold.at, event.key),
                entered_at=event.at,
                variant_id=sold.variant_id,
                observed_event_id=sale.event_id,
                cause=entry.cause,
            )
        )

    def _write_sale(self, sold: _Sold, *, available_at: datetime) -> ObservedSale:
        """Write the sale's row, and put its number in the shopper's outcome.

        The row says what was rung up. If that is not what was sold, only a hidden row says so.
        """
        sale = ObservedSale(
            **self._observed(sold.at, available_at),
            day=sold.day,
            variant_id=sold.rung_up,
            units=1,
            paid_cents=sold.paid_cents,
            currency=self.scenario.store.currency,
            discount_bps=sold.discount_bps,
        )
        self.rows.sales.append(sale)
        self.owner_records.add(sale)
        self.rows.outcomes[sold.outcome] = replace(
            self.rows.outcomes[sold.outcome], sale_event_id=sale.event_id
        )
        if sold.rung_up != sold.variant_id:
            self.rows.wrong_rings.append(
                WrongRing(
                    **self._hidden(sold.at, sold.request_id),
                    bought=sold.variant_id,
                    rung_up=sold.rung_up,
                    observed_event_id=sale.event_id,
                )
            )
        return sale

    def _return_of(self, request: Request, sold_on: date) -> tuple[BusinessDay, ReturnVisit] | None:
        """If this buyer means to bring the item back: the day they do, and how it goes."""
        if request.return_after_days is None:
            return None
        # A buyer who finds the store shut comes again on the next day it is open.
        day = self._open_day_from(sold_on + timedelta(days=request.return_after_days))
        # Nobody comes back once the run is over. But a late sale of the last day is keyed in at
        # the next opening, or earlier that day if its buyer is back. So for that one day it has
        # to be known, or the time of the entry would depend on where the run ends.
        if day.day not in self.day_of and day != self._open_day_from(sold_on + A_DAY):
            return None
        visit = self.scenario.return_visits.get(request.request_id)
        if visit is None and self.scenario.troubles is not None:
            visit = self.scenario.troubles.return_visit(request.request_id, day)
        if visit is None:
            return None
        check_return_visit(self.scenario, request.request_id, visit, day)
        return day, visit

    def _take_back(self, event: Scheduled, back: _BroughtBack) -> None:
        """Refund the item, and put it back on the shelf if it can be sold again."""
        # The item and the money are those of the sale. What they bring is what they really bought,
        # and the books take back what was rung up, at the price that was really paid. By now the
        # sale has its row, also if it was late: see _put_off.
        sold, visit = back.sold, back.visit
        with_what = self.rows.outcomes[sold.outcome]  # the request they bought it with
        if visit.sellable:
            self.inventory.take_back(event.key, sold.variant_id, recorded_as=sold.rung_up)
        seen = ObservedReturn(
            **self._observed(event.at),
            day=self._local_day(event.at),
            sale_id=with_what.sale_event_id,
            variant_id=sold.rung_up,
            refund_cents=sold.paid_cents,
            restocked=visit.sellable,
        )
        self.rows.returns.append(seen)
        self.owner_records.add(seen)
        self.rows.return_reasons.append(
            ReturnReason(
                **self._hidden(event.at, event.key),
                variant_id=sold.variant_id,
                request_id=sold.request_id,
                observed_event_id=seen.event_id,
                reason=visit.reason,
            )
        )
        if visit.sellable and self.scenario.exchanges is not None:
            self._exchange(event.at, sold, with_what.first_choice)

    def _exchange(self, at: datetime, back: _Sold, came_for: str) -> None:
        """Somebody has their money back, and may ask for another size of the same shoe.

        They ask at once, and what they brought back is on the shelf by then. They would keep it, so
        nobody exchanges twice. They are nobody new: no visit is counted, and neither the memory of
        the shoppers nor their hope hears whether they got it.
        """
        asks = self.scenario.exchanges.asks_instead(back.request_id, came_for, back.variant_id)
        if asks is None:
            return
        request = Request(f"{back.request_id}{EXCHANGE}", at, asks)
        check_exchange(self.scenario, request, back.variant_id, self.day_of[self._local_day(at)])
        self._take_id(request.request_id)
        late = self._late_entry_of(Scheduled(at, EventKind.REQUEST, request.request_id))
        sold = self._sell(request, late)
        if sold is not None and late is not None:
            self._put_off([sold], late)

    def _lose(self, event: Scheduled, loss: Loss) -> None:
        """Take units off the shelf. The hidden row is the only trace of what nobody writes off."""
        # Shoppers may have bought some of them since the morning.
        units = min(loss.units, self.inventory.physical(loss.variant_id))
        if units == 0:
            return
        self.inventory.lose(event.key, loss.variant_id, units)
        self.rows.losses.append(
            StockLoss(
                **self._hidden(event.at, event.key),
                day=self._local_day(event.at),
                variant_id=loss.variant_id,
                units=units,
                cause=loss.cause,
            )
        )
        if loss.written_off:
            self._write_off(event, loss, units)

    def _write_off(self, event: Scheduled, loss: Loss, units: int) -> None:
        """Somebody takes what broke off the record and types in why.

        A till takes off no more than it says there is.
        """
        said = min(units, self.inventory.recorded(loss.variant_id))
        if said <= 0:
            return
        self.inventory.adjust_record(f"{event.key}/written-off", loss.variant_id, -said)
        seen = self._write_adjustment(event, loss.variant_id, -said, WRITTEN_OFF)
        number = len(self.rows.write_offs) + 1
        self.rows.write_offs.append(
            WriteOff(
                run_id=self.run_id,
                store_id=self.scenario.store.store_id,
                event_id=f"write-off/{number}",
                sequence=number,
                at=event.at,
                available_at=event.at,
                day=self._local_day(event.at),
                adjustment_id=seen.event_id,
                variant_id=loss.variant_id,
                units=said,
                reason=loss.cause,
            )
        )

    def _clear_out(self, event: Scheduled, variant_id: str) -> None:
        """What is left of this variant leaves the store, and the owner hears how many it was."""
        # Somebody opens what is still in a box. It leaves with the rest.
        boxes = [d.event_id for d, _ in self.in_the_back.values() if d.variant_id == variant_id]
        for delivery_id in boxes:
            self._unpack(replace(event, key=f"shelf/{delivery_id}"), delivery_id)
        units, said = self.inventory.clear_out(event.key, variant_id)
        if units == said == 0:
            return
        seen = self._write_adjustment(event, variant_id, -said, CLEARED) if said else None
        self.rows.clearances.append(
            Clearance(
                **self._hidden(event.at, event.key),
                day=self._local_day(event.at),
                variant_id=variant_id,
                units=units,
                observed_event_id=None if seen is None else seen.event_id,
            )
        )
        if units:
            self.owner_records.add_cleared(self._local_day(event.at), Cleared(variant_id, units))

    def _adjust(self, event: Scheduled, variant_id: str, delta_units: int, cause: str) -> None:
        self.inventory.adjust_record(event.key, variant_id, delta_units)
        self._write_adjustment(event, variant_id, delta_units, cause)

    def _write_adjustment(
        self, event: Scheduled, variant_id: str, delta_units: int, cause: str
    ) -> ObservedAdjustment:
        """Write a change to the record down, and why it was made in the hidden layer."""
        seen = ObservedAdjustment(
            **self._observed(event.at),
            day=self._local_day(event.at),
            variant_id=variant_id,
            delta_units=delta_units,
        )
        self.rows.adjustments.append(seen)
        self.rows.adjustment_causes.append(
            AdjustmentCause(
                **self._hidden(event.at, event.key),
                variant_id=variant_id,
                observed_event_id=seen.event_id,
                cause=cause,
            )
        )
        return seen

    def _close(self, event: Scheduled, day: BusinessDay) -> None:
        for variant_id in self.inventory.variants:
            if not offered_on(self.scenario, variant_id, day.day):
                continue
            self.rows.snapshots.append(
                StockSnapshot(
                    **self._observed(event.at),
                    day=day.day,
                    variant_id=variant_id,
                    recorded_units=self.inventory.recorded(variant_id),
                )
            )
            self.rows.balances.append(
                PhysicalBalance(
                    **self._hidden(event.at, event.key),
                    day=day.day,
                    variant_id=variant_id,
                    physical_units=self.inventory.physical(variant_id),
                )
            )

    def _count_traffic(self, event: Scheduled, demand: DayDemand) -> None:
        self.rows.traffic.append(
            TrafficDay(
                **self._hidden(event.at, event.key),
                day=self._local_day(event.at),
                visits=demand.visits,
                requests=len(demand.requests),
            )
        )
        for visitor in demand.tried_on:
            self.rows.tried_on.append(
                TriedOn(
                    **self._hidden(event.at, event.key),
                    day=self._local_day(event.at),
                    visit_id=visitor.visit_id,
                    tried_at=visitor.at,
                    variant_id=visitor.variant_id,
                )
            )
        if self.memory is not None:
            visits, requests = self.staying_home
            self.rows.stayed_home.append(
                StayedHome(
                    **self._hidden(event.at, event.key),
                    day=self._local_day(event.at),
                    visits=visits,
                    requests=requests,
                )
            )
        if self.came_for_it[0]:
            visits, requests = self.came_for_it
            self.rows.won_back.append(
                WonBack(
                    **self._hidden(event.at, event.key),
                    day=self._local_day(event.at),
                    visits=visits,
                    requests=requests,
                )
            )
        if self.patient_day is not None:
            self._write_who_waits(event, self.patient_day)

        loss = self.scenario.crowd_loss
        if loss is not None and loss.begins == self._local_day(event.at):
            self.rows.lasting_losses.append(
                LastingLossBegun(
                    **self._hidden(event.at, event.key),
                    day=loss.begins,
                    share_lost=loss.share_lost,
                    sets_in_days=loss.sets_in_days,
                    ends_day=loss.ends,
                )
            )

    # --- Before the first opening and after each close ---

    def _write_opening(self) -> None:
        """Say what the store is, and list the products it knows and their stock."""
        day, store = self.days[0], self.scenario.store
        self.rows.stores.append(
            StoreProfile(
                **self._about_the_store(day.opens_at, "store", 1),
                timezone=store.timezone,
                currency=store.currency,
                open_hour=store.open_hour,
                close_hour=store.close_hour,
            )
        )
        known = [
            v for v in self.scenario.variants if v.variant_id not in self.scenario.listed_later
        ]
        # One line of the stock list, written to two tables, so both rows get one number. An item
        # the store hears of later was not there to be counted, so it has no opening stock.
        for row in self._write_catalog(known, day):
            self.rows.opening_stock.append(
                OpeningStock(
                    run_id=row.run_id,
                    store_id=row.store_id,
                    event_id=row.event_id,
                    sequence=row.sequence,
                    at=row.at,
                    available_at=row.available_at,
                    day=day.day,
                    variant_id=row.variant_id,
                    recorded_units=self.inventory.recorded(row.variant_id),
                )
            )
            self.rows.opening_balances.append(
                OpeningBalance(
                    **self._hidden(day.opens_at, "opening"),
                    day=day.day,
                    variant_id=row.variant_id,
                    physical_units=self.inventory.physical(row.variant_id),
                )
            )

    def _write_catalog(self, variants: Iterable[VariantInfo], day: BusinessDay) -> list[CatalogRow]:
        """List these products in the store's records at this day's opening."""
        rows = []
        for variant in sorted(variants, key=lambda variant: variant.variant_id):
            about = asdict(variant.on_day(day.day))
            # The time of the row says when the store heard of it. There is no column for it.
            del about["announced_day"], about["new_prices"]
            rows.append(CatalogRow(**self._observed(day.opens_at), **about))
        self.rows.catalog.extend(rows)
        return rows

    def _write_passed_over(self, day: BusinessDay) -> None:
        """Write down what the owner saw and left, on the day on which they list what they took."""
        sizes: dict[tuple[str, str], list[tuple[VariantInfo, str]]] = defaultdict(list)
        for variant, taken in self.scenario.passed_over:
            heard = max(variant.announced_day or self.scenario.first_day, self.scenario.first_day)
            if first_open_day(heard, self.scenario.closed_days) == day.day:
                sizes[variant.style_id, variant.color].append((variant, taken))
        for shoe in sorted(sizes):
            one, taken = sizes[shoe][0]
            self.rows.passed_over.append(
                PassedOver(
                    **self._observed(day.opens_at),
                    day=day.day,
                    instead_of=taken,
                    style_id=one.style_id,
                    color=one.color,
                    supplier_id=one.supplier_id,
                    sizes=len(sizes[shoe]),
                    launch_day=one.launch_day,
                    cost_cents=one.cost_cents,
                    list_price_cents=one.list_price_cents,
                )
            )

    def _write_new_prices(self, day: BusinessDay) -> None:
        """Write down what costs something else from today on, of what is in the records already.

        A new list is good from its own day, also when the store is closed on it. A variant that is
        listed today has its new price in the catalog, and one listed later will have it there.
        """
        for variant in sorted(self.new_prices.pop(day.day, ()), key=lambda v: v.variant_id):
            now = variant.on_day(day.day)
            self.list_price_cents[variant.variant_id] = now.list_price_cents
            if self.scenario.listed_later.get(variant.variant_id, date.min) >= day.day:
                continue
            self.rows.price_list_changes.append(
                PriceListChange(
                    **self._observed(day.opens_at),
                    day=day.day,
                    variant_id=variant.variant_id,
                    cost_cents=now.cost_cents,
                    list_price_cents=now.list_price_cents,
                )
            )

    def _write_day(self, number: int, day: BusinessDay) -> None:
        """Write down whether the store is open today. Nobody is told before the day comes."""
        self.rows.store_days.append(
            StoreDay(
                **self._about_the_store(day.opens_at, f"day/{day.day}", number),
                day=day.day,
                opens_at=day.opens_at,
                closes_at=day.closes_at,
                is_open=self._is_open(day),
            )
        )

    def _write_shifts(self, day: BusinessDay) -> None:
        """Write down who was on the floor today, for the shop's own schedule."""
        if self.floor_day is None:
            return
        rows = tuple(
            WorkedShift(
                **self._observed(day.closes_at),
                day=day.day,
                person_id=one.person_id,
                starts_at=one.starts_at,
                ends_at=one.ends_at,
            )
            for one in self.floor_day.shifts
        )
        self.rows.shifts.extend(rows)
        self.owner_records.add_shifts(day.day, rows)

    def _evening(self, day: BusinessDay) -> bool:
        """Write down what the owner did after the close: orders, books and cash.

        Returns whether this was the store's last evening, because it closes for good.
        """
        if self.back_office is None:
            return False
        evening = self.back_office.evening(day, self.owner_records.view_at(day.closes_at))
        check_evening(self.scenario, day.day, evening)
        key = f"evening/{day.day}"
        self._take_id(key)
        for order in evening.orders:
            self._take_id(order.order_id, counts=False)
            self.rows.purchase_orders.append(
                ObservedOrder(
                    **self._observed(day.closes_at),
                    day=day.day,
                    order_id=order.order_id,
                    variant_id=order.variant_id,
                    supplier_id=order.supplier_id,
                    units=order.units,
                    unit_cost_cents=order.unit_cost_cents,
                    promised_day=order.promised_day,
                )
            )
        for posting in evening.postings:
            self.rows.postings.append(
                ObservedPosting(
                    **self._observed(day.closes_at),
                    day=day.day,
                    kind=posting.kind,
                    reference=posting.reference,
                    cents=posting.cents,
                    due_day=posting.due_day,
                )
            )
        self.rows.cash.append(
            CashBalance(
                **self._observed(day.closes_at),
                day=day.day,
                cash_cents=evening.cash_cents,
                payable_cents=evening.payable_cents,
            )
        )
        # The suppliers' plans are about the future. They go to the hidden layer and nowhere else.
        for planned in evening.planned:
            self.rows.delivery_plans.append(
                DeliveryPlan(
                    **self._hidden(day.closes_at, key),
                    day=day.day,
                    order_id=planned.order_id,
                    delivery_id=planned.event_id,
                    arrives_day=planned.due_day,
                    units_to_receive=planned.received,
                    units_to_cancel=planned.cancelled,
                )
            )
        for cut in evening.cancels:
            self.rows.owner_cancellations.append(
                OwnerCancellation(
                    **self._hidden(day.closes_at, key),
                    day=day.day,
                    order_id=cut.order_id,
                    delivery_id=cut.event_id,
                    cancels_day=cut.day,
                    units=cut.units,
                    supplier_units=cut.supplier_units,
                    supplier_day=cut.supplier_day,
                )
            )
        # An order that was not placed leaves no trace in the store's own systems.
        for variant_id in evening.deferred:
            self.rows.deferred_orders.append(
                DeferredOrder(
                    **self._hidden(day.closes_at, key), day=day.day, variant_id=variant_id
                )
            )
        for variant_id, too_small in evening.too_small:
            self.rows.orders_too_small.append(
                OrderTooSmall(
                    **self._hidden(day.closes_at, key),
                    day=day.day,
                    variant_id=variant_id,
                    too_small=too_small,
                )
            )
        # Nor does a decision not to order an item any more.
        self.dropped.update(evening.dropped)
        for style_id, color in evening.dropped:
            self.rows.range_drops.append(
                RangeDrop(
                    **self._hidden(day.closes_at, key),
                    day=day.day,
                    style_id=style_id,
                    color=color,
                )
            )
        for toss in evening.coins:
            self.rows.markdown_coins.append(
                MarkdownCoin(
                    **self._hidden(day.closes_at, key),
                    day=day.day,
                    style_id=toss.style_id,
                    color=toss.color,
                    markdown_bps=toss.bps,
                    cut=toss.free_on is None,
                    free_on=toss.free_on,
                )
            )
        # Nor does what an owner tries when the money runs out.
        for effort, step in evening.rescue_steps:
            self.rows.rescue_steps.append(
                RescueStep(
                    **self._hidden(day.closes_at, key), day=day.day, effort=effort, step=step
                )
            )
        # Nor does what a supplier does in the end about money that is late.
        for end in evening.ended_by:
            self.rows.supplier_endings.append(
                SupplierEnding(
                    **self._hidden(day.closes_at, key),
                    day=day.day,
                    supplier_id=end.supplier_id,
                    does=end.does,
                    late_cents=end.late_cents,
                    court_day=end.court_day,
                )
            )
        # Nor does the wish for more of a hit. An order can follow it, and need not.
        for wish in evening.wants_more:
            self.rows.hits_again.append(
                HitAgain(
                    **self._hidden(day.closes_at, key),
                    day=day.day,
                    style_id=wish.style_id,
                    color=wish.color,
                    pace=wish.pace,
                    sold=wish.sold,
                    season_began=wish.season_began,
                )
            )
        for one in evening.advice:
            number = len(self.rows.advice_given) + 1
            self.rows.advice_given.append(
                AdviceGiven(
                    run_id=self.run_id,
                    store_id=self.scenario.store.store_id,
                    event_id=f"advice/{number}",
                    sequence=number,
                    at=day.closes_at,
                    available_at=day.closes_at,
                    day=day.day,
                    variant_id=one.variant_id,
                    units=one.units,
                    why=one.why,
                    answer=one.answer,
                    ordered=one.ordered,
                )
            )
        for number, one in enumerate(evening.brand_deals, len(self.rows.brand_deals) + 1):
            self.rows.brand_deals.append(
                BrandDeal(
                    run_id=self.run_id,
                    store_id=self.scenario.store.store_id,
                    event_id=f"brand-deal/{number}",
                    sequence=number,
                    at=day.closes_at,
                    available_at=day.closes_at,
                    day=day.day,
                    supplier_id=one.supplier_id,
                    kind=one.kind,
                    variant_id=one.variant_id,
                    units=one.units,
                    credit_cents=one.credit_cents,
                    agreed=one.agreed,
                )
            )
        for number, one in enumerate(evening.offers, len(self.rows.supplier_offers) + 1):
            self.rows.supplier_offers.append(
                ObservedOffer(
                    run_id=self.run_id,
                    store_id=self.scenario.store.store_id,
                    event_id=f"offer/{number}",
                    sequence=number,
                    at=day.closes_at,
                    available_at=day.closes_at,
                    day=day.day,
                    offer_id=one.offer_id,
                    supplier_id=one.supplier_id,
                    variant_id=one.variant_id,
                    units_left=one.units_left,
                    unit_cost_cents=one.unit_cost_cents,
                    until_day=one.until,
                    ordered=one.ordered,
                )
            )
        if evening.time_spent is not None:
            self.rows.owner_evenings.append(
                OwnerEvening(
                    **self._hidden(day.closes_at, key), day=day.day, **asdict(evening.time_spent)
                )
            )
        if evening.closes_for_good:
            self.rows.closings.append(StoreClosing(**self._hidden(day.closes_at, key), day=day.day))
        return evening.closes_for_good

    # --- What rows have in common ---

    def _take_id(self, key: str, *, counts: bool = True) -> None:
        """Use up an id. The ordering refuses one used twice in a day. This covers the run.

        An event also takes the next place in the run's hidden order of events.
        """
        if key in self.used_ids:
            raise ValueError(f"The event id {key!r} is used twice")
        self.used_ids.add(key)
        if counts:
            self.sequence += 1

    def _observed(self, at: datetime, available_at: datetime | None = None) -> dict[str, object]:
        """The first columns of the next observed row. Hidden events never use up a number.

        available_at is given only when the systems show the row later than it happened.
        """
        self.observed_count += 1
        return {
            "run_id": self.run_id,
            "store_id": self.scenario.store.store_id,
            "event_id": f"obs-{self.observed_count:06d}",
            "sequence": self.observed_count,
            "at": at,
            "available_at": at if available_at is None else available_at,
        }

    def _about_the_store(self, at: datetime, name: str, number: int) -> dict[str, object]:
        """The first columns of a row about the store itself, which has a name of its own.

        It takes no number from the store's records.
        """
        return {
            "run_id": self.run_id,
            "store_id": self.scenario.store.store_id,
            "event_id": name,
            "sequence": number,
            "at": at,
            "available_at": at,
        }

    def _hidden(self, at: datetime, key: str) -> dict[str, object]:
        """The first columns of a hidden row written for the event with this id."""
        return {
            "run_id": self.run_id,
            "store_id": self.scenario.store.store_id,
            "event_id": key,
            "sequence": self.sequence,
            "at": at,
        }

    def _local_day(self, at: datetime) -> date:
        return local_day(at, self.scenario.store.timezone)
