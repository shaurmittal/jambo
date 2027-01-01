"""The hidden layer: the truth only the simulator knows.

A real store never sees any of this. It is here to check the simulator, and later to score a
model's guess at the demand that empty shelves hid. None of it may reach a model's inputs.

sequence is an event's place in its store's run, counting every event.
"""

import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field, fields
from datetime import date, datetime
from typing import Final

from jambo_ml.simulate.observations.observed import ONLY_WITH_ROWS

# How the id of a request ends when somebody asks again for what was gone the first time. What comes
# before it is the id of the request they first made. Only a run with comes_again has such ids.
ASKED_AGAIN: Final = "/again-[0-9]+$"
# And when somebody who brings an item back asks for another size of it. What comes before it is the
# id of the request they bought it with. Only a run with exchanges has such ids.
EXCHANGE: Final = "/exchange"
# Both of them: everything that somebody asks for after the visit on which they first came for it.
LATER_ASK: Final = f"{ASKED_AGAIN}|{EXCHANGE}$"


def is_first_ask(request_id: str) -> bool:
    """Whether this is the first time that somebody asks for something, and not a later one.

    One person who comes three times for one pair is one missed wish. So whoever counts missed first
    choices, or people, counts first asks only. The second thing that somebody wants in one visit
    (/2, with baskets) is another wish, and asking for it is a first ask. Who brings an item back
    and asks for another size of it (exchanges) is no new person and has no new wish.
    """
    return re.search(LATER_ASK, request_id) is None


def is_asked_again(request_id: str) -> bool:
    """Whether somebody comes again for what was gone, with comes_again."""
    return re.search(ASKED_AGAIN, request_id) is not None


@dataclass(frozen=True)
class RequestOutcome:
    """What one shopper asked for and what happened. Every request has exactly one.

    Somebody who comes again for what was gone has one for each time they ask (first_ask). So has
    somebody who brings an item back and asks for another size of it, with /exchange behind the id
    of the request they bought it with.

    With baskets on (WorldOptions) a shopper can ask for two things. Then they have two of these, at
    the same moment, and the id of the second is that of the first with /2 behind it.

    With on_the_wall on it is not always what they came for: see NotOnTheWall. And whoever says
    nothing of the first thing can ask for the second alone. Its id still has /2 behind it, and
    there is no row with the id before that.
    """

    run_id: str
    store_id: str
    event_id: str  # the request's id
    sequence: int
    at: datetime  # UTC
    first_choice: str
    alternatives: tuple[str, ...]
    fulfilled_variant: str | None  # None: the shopper left with nothing
    # The only link from a request to its line on the till.
    sale_event_id: str | None
    # The shopper's plan to bring the item back. It can only happen if something was sold.
    return_after_days: int | None = None

    @property
    def first_ask(self) -> bool:
        """The shopper had not asked for this before."""
        return is_first_ask(self.event_id)

    @property
    def substituted(self) -> bool:
        """The shopper bought something other than the first choice."""
        return self.fulfilled_variant is not None and self.fulfilled_variant != self.first_choice

    @property
    def walked_away(self) -> bool:
        """The shopper bought nothing: a sale the store lost."""
        return self.fulfilled_variant is None


@dataclass(frozen=True)
class PhysicalBalance:
    """What was really on the shelf at closing time."""

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    day: date
    variant_id: str
    physical_units: int


@dataclass(frozen=True)
class AdjustmentCause:
    """Why the recorded units were changed, linked to the observed row that shows the change."""

    run_id: str
    store_id: str
    event_id: str  # the adjustment's id
    sequence: int
    at: datetime
    variant_id: str
    observed_event_id: str
    cause: str


@dataclass(frozen=True)
class TrafficDay:
    """How many shoppers came in on one day, and how many of them asked for something.

    Only days with a demand source have one, and requests handed in by hand are not counted.
    Most stores have no door counter, so this is hidden.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    day: date
    visits: int
    requests: int


@dataclass(frozen=True)
class OpeningBalance:
    """What was really on the shelf when the store first opened in the run.

    It comes before every event, so its sequence is 0. Only a store with a catalog has these,
    and only for the variants that have a row in opening_stock.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    day: date
    variant_id: str
    physical_units: int


@dataclass(frozen=True)
class DeliveryPlan:
    """What a supplier will really do about an order: one row for each delivery to come.

    It is written on the evening the order is placed, so it is about the future. The owner is
    only told the promised day. The columns have other names than the owner's own records on
    purpose, so that a test on names can catch one of them turning up there.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # when the order was placed
    day: date  # when the order was placed
    order_id: str
    delivery_id: str
    arrives_day: date
    units_to_receive: int
    units_to_cancel: int


@dataclass(frozen=True)
class OwnerCancellation:
    """An order that the owner, and not the supplier, will end because it is too late.

    Written on the evening of the order, like the DeliveryPlan it cuts short, so it is about the
    future. The store's records show the cancelled units on the day, and not who cancelled them.
    Only a run with late_patience on (WorldOptions) can have these.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # when the order was placed
    day: date  # when the order was placed
    order_id: str
    delivery_id: str  # the row of the deliveries that has the cancelled units
    cancels_day: date
    units: int
    supplier_units: int  # those of them that would still have come
    supplier_day: date  # the day of the supplier's last word on the order


@dataclass(frozen=True)
class DeferredOrder:
    """One variant the owner wanted to order on an evening and put off for lack of free money.

    An owner who still wants it and still cannot pay has a row again the next evening. The
    store's own systems only show orders that were placed, so nothing there says that one is
    missing. That is why this is hidden.

    With partial_refills on (WorldOptions) there is also a row for a refill that was ordered for
    fewer units than wanted. That variant then has an order on the same evening.

    Money is the only reason here. What there was money for, and was too small an order for its
    brand, is in orders_too_small.

    One kind is not here: a refill that costs more than all the money in the bank. The world's
    buying policy drops it without saying so (decide in world/merchant.py).
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    day: date
    variant_id: str


@dataclass(frozen=True)
class OrderTooSmall:
    """One variant there was money for, and too little of it was wanted for the brand to send it.

    It waits for another evening, and has a row again on each one on which it is still too little.
    See world/smallest_order.py.

    The owner goes by the money first. What it did not cover, all of it or a part, is in
    deferred_orders for that evening and not here, also when the rest was then too small an order.
    So no variant is in both on one evening.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    day: date
    variant_id: str
    # "sum": all that the brand would have got tonight came to too little. "pairs": there were too
    # few pairs of this new style, and it waits whatever else is on the order.
    too_small: str


@dataclass(frozen=True)
class ReturnReason:
    """Why a returned item could or could not be sold again, and whose request it goes back to."""

    run_id: str
    store_id: str
    event_id: str  # the return's id
    sequence: int
    at: datetime
    variant_id: str
    request_id: str
    observed_event_id: str  # the observed row of the return
    reason: str


@dataclass(frozen=True)
class StockLoss:
    """Units that left the shelf while the record stayed as it was.

    The store has no row for this. All it ever sees is a count that finds fewer units.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    day: date
    variant_id: str
    units: int
    cause: str


@dataclass(frozen=True)
class ReceiptError:
    """A delivery that was typed in wrong: what came and what the stock system was told."""

    run_id: str
    store_id: str
    event_id: str  # the delivery's id
    sequence: int
    at: datetime
    variant_id: str
    observed_event_id: str  # the observed row of the receipt
    true_units: int
    typed_units: int


@dataclass(frozen=True)
class WrongRing:
    """A sale that was rung up as another size or colour of the shoe. See world/wrong_rings.py.

    The observed row of the sale has what the till was told, and nothing on it says that it is
    wrong. Only this row does.
    """

    run_id: str
    store_id: str
    event_id: str  # the request's id
    sequence: int
    at: datetime  # when the sale was made, also when it was keyed in later
    bought: str  # the variant that left the shelf
    rung_up: str  # the variant on the observed row
    observed_event_id: str  # the observed row of the sale


@dataclass(frozen=True)
class WrongBox:
    """A pair that was put back into the box of another size. See world/wrong_boxes.py.

    From then on the shop has one pair less of the one and one more of the other, by its boxes.
    Nobody saw it, so no observed row and no number of the store's records goes with it.
    """

    run_id: str
    store_id: str
    event_id: str  # the id of the request after which it happened
    sequence: int
    at: datetime  # when that request was made
    pair: str  # the variant that the shelf has one less of
    box: str  # the variant that it has one more of


@dataclass(frozen=True)
class SaleEnteredLate:
    """Why a sale reached the records late. The observed row only shows that it did."""

    run_id: str
    store_id: str
    event_id: str  # the entry's id
    sequence: int  # the entry's place, not that of the sale
    at: datetime  # when the sale was made
    entered_at: datetime  # when it was keyed in
    variant_id: str
    observed_event_id: str  # the observed row of the sale
    cause: str


@dataclass(frozen=True)
class RangeDrop:
    """One item, a style in a colour, that the owner dropped from the range on an evening.

    From that evening on it is never ordered again. What is on its way still comes, and what is
    left is still sold. The store's own systems have no row for it: they only show that orders
    for it stop. Only a run with range_drops or rescues on (WorldOptions) can have these.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    day: date  # the store's own day
    style_id: str
    color: str


@dataclass(frozen=True)
class Clearance:
    """What was left of one variant and left the store in one go, not to a shopper.

    An owner clears an item out some time after dropping it. The store's records show a change to
    the record, as after a count, and the money in the books as a line of the kind "clearing". Only
    a run with level_shelves on (WorldOptions) can have these.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # that day's opening
    day: date  # the store's own day
    variant_id: str
    units: int  # what was really there. 0: the record said there was some, or less than none
    observed_event_id: str | None  # the change to the record. None: it said 0 already


@dataclass(frozen=True)
class StoreClosing:
    """The evening on which a store closed for good, because its rent or wages stayed unpaid, or on
    purpose (rescue_steps says which).

    It is the store's last evening in every table. The days after it have no rows, because a store
    that is gone has no days without a sale. The store's own records only show that they stop. Only
    a run with fixed_costs on (WorldOptions) can have these.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    day: date  # the store's own day


@dataclass(frozen=True)
class SupplierEnding:
    """A supplier that has waited long enough for its money, on the evening it ends it with a shop.

    It lets the money go, sends a collector, or goes to court. A shop that closes on court_day and
    has no "close" among its rescue_steps closed because it did not have what the court asked for.
    Only a run with supplier_ends_it on (WorldOptions) can have these.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    day: date  # the store's own day
    supplier_id: str
    does: str  # "lets go", "collector" or "court"
    late_cents: int  # what was past its day that evening
    court_day: date | None  # when the court takes the money. None: it does not sue


@dataclass(frozen=True)
class RescueStep:
    """Something an owner began or stopped on an evening, to save a shop that runs out of money.

    The store's own records show what comes of it: a loan in the books, a price, an order that is
    not placed. They never say why. An effort that is done in one evening or ends by itself, such as
    a sale, has no row for its end. One that the owner still goes on with has none either. "close"
    begins with the last sale, and ends on the evening on which the shop closes on purpose. A store
    without that second row that closed for good did not do so on purpose. With owner_leaves the
    two rows say "retires" or "illness" when it was not the money. Only a run with rescues
    on (WorldOptions) can have these.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    day: date  # the store's own day
    effort: str  # as in world/rescues.py, for example "loan"
    step: str  # "begins" or "ends"


@dataclass(frozen=True)
class HitAgain:
    """The evening on which an owner decided to order a seasonal item again in its season.

    It holds for the rest of that season, so an item has one row a season at most. Whether an order
    followed, and whether a box came, is in purchase_orders and receipts, and they never say why.
    Only a run with hits_again on (WorldOptions) can have these.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    day: date  # the store's own day
    style_id: str
    color: str
    pace: float  # how fast it sells against the owner's plan. 1 is by plan
    # The pairs behind that pace: what was sold up to this evening since the season began, or since
    # the run or the item did if that was later.
    sold: int
    season_began: date


@dataclass(frozen=True)
class ShopperKind:
    """What kind of shopper made one request, for example one who comes for the price.

    There is one for every request, in the order of the outcomes. A till does not see it. Only a
    run with shopper_types on (WorldOptions) has these.
    """

    run_id: str
    store_id: str
    event_id: str  # the request's id
    sequence: int
    at: datetime
    kind: str


@dataclass(frozen=True)
class UnspokenWish:
    """A second thing that a shopper would have asked for, had they got the first.

    They left, so nobody asked and it is in no outcome. It is not in the demand that a forecast is
    scored on either. It is what an empty shelf costs on top of the first sale. Only a run with
    baskets on (WorldOptions) can have these.

    With on_the_wall on this is what they wanted, there or not. It can also be a thing that is in
    what they asked for instead of the first, and nobody asks for that twice. And they can have left
    without a word of the first, and are then in not_on_the_wall and in no outcome.
    """

    run_id: str
    store_id: str
    event_id: str  # the wish's own id. That of the first request is all of it before the last /
    sequence: int
    at: datetime  # UTC
    first_choice: str
    alternatives: tuple[str, ...]


NOBODY_FREE: Final = "nobody free"
NOT_FOUND: Final = "not found"


@dataclass(frozen=True)
class WalkedOut:
    """Somebody who wanted something and left, and not because it was gone.

    It was in the building and nobody found it (stock_costs). They have no row in the outcomes. This
    is never a loss for want of stock: buying more would not have helped. Who left because
    nobody had time for them is in not_served.
    """

    run_id: str
    store_id: str
    event_id: str  # the id of the request
    sequence: int
    at: datetime  # UTC
    wanted: str  # the variant they would have asked for
    was_there: bool  # in the store that morning. What more staff could have sold
    why: str  # NOT_FOUND


@dataclass(frozen=True)
class NotOnTheWall:
    """A wish for a shoe that was there in no size that morning, and that was not asked for.

    With wall_room also one for a shoe that was there and had no place on the wall, and with
    broken_runs one for a shoe with so few sizes left that they did not notice it.

    They saw that it was not there, and asked for another one or for nothing. The outcomes have what
    was asked for. What was wanted is here and in no other table, and the answer key (truth.py) goes
    by it. Who asked for the missing shoe by its name has no row. Nobody who comes back for a
    markdown or comes again for a size is here on that day. Only a run with on_the_wall on
    (WorldOptions) can have these.

    Whoever saw another shoe and then went home to wait for a markdown of it (WaitingShopper) has a
    row here, and none in the outcomes.
    """

    run_id: str
    store_id: str
    event_id: str  # the id of the request, or the one it would have had
    sequence: int
    at: datetime  # UTC, when they came
    wanted: str  # the variant they would have asked for
    asked_for: str | None  # the one they asked for instead. None: they left without a word of it


@dataclass(frozen=True)
class TriedOn:
    """A visitor who only tried something on, to buy it somewhere else or not at all.

    This is no request: no sale and no missed demand, whether or not the item was on the shelf.
    The outcomes do not have them, and the traffic counts them among the visits. Only a run with
    shopper_types on (WorldOptions) can have these.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time, when the day is counted
    day: date
    visit_id: str
    tried_at: datetime  # UTC
    variant_id: str


@dataclass(frozen=True)
class StayedHome:
    """How many people did not come on one day because the store had let shoppers down lately.

    They are in no other table: the traffic is of those who came, and the outcomes of those of
    them who asked. Only a run with lost_shoppers on (WorldOptions) has these, one for every day.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    day: date  # the store's own day
    visits: int  # everyone who stayed at home
    requests: int  # those of them who would have asked for something


@dataclass(frozen=True)
class WonBack:
    """How many people came on one day only because the owner tried to win shoppers back.

    The traffic has them too, and the outcomes have those of them who asked. So whoever compares
    two owners takes them off (who_set_out in truth.py). They shop like everybody else and have
    visits of their own, with won in the id. Only a run in which an owner does this has these, one
    for every day on which somebody came for it.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time, when the day is counted
    day: date  # the store's own day
    visits: int  # everyone who came for it, also who only looked
    requests: int  # those of them who wanted something


@dataclass(frozen=True)
class LastingLossBegun:
    """The day from which fewer people come to a store, for months or for good.

    Nothing in the store's own records says so, or why. Only a run with lasting_loss on
    (WorldOptions) can have these, one at most for each store, and none for a loss that begins
    after the run or after the store closed for good.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    day: date  # the store's own day, also when it is shut
    share_lost: float  # of the people who would have come, once it is complete
    sets_in_days: int  # 0: all of it from the first day
    ends_day: date | None  # when they start to come back. None: never


@dataclass(frozen=True)
class WaitingShopper:
    """Somebody who would have asked at the full price, and went home to wait for a markdown.

    This is no request and no missed demand: the shoe was for sale, and the traffic does not count
    them on that day. Whoever comes back is an ordinary visit and request of the day they come.
    Only a run with patient_shoppers on (WorldOptions) can have these.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time, when the day is counted
    day: date  # the day they went home, on the store's own calendar
    visit_id: str  # the visit it would have been. It is in no other table but not_on_the_wall
    variant_id: str
    came_back_day: date | None  # None: not while the run lasted


# Why somebody who wanted something left without asking for it (NotServed).
NOT_WON: Final = "not won over"


@dataclass(frozen=True)
class NotServed:
    """Somebody who came for something and left without asking for it, because of the staff.

    The outcomes do not have them, and the traffic counts them among the visits. The shop heard
    nothing: no till and no request log has them. Only a run with busy_floor on (WorldOptions) can
    have these.

    With NOBODY_FREE they wanted that shoe, so truth.py counts them as demand that was not met.
    With NOT_WON (able_staff) nobody talked them into it, and they are like whoever only looked.
    """

    run_id: str
    store_id: str
    event_id: str  # the id their request would have had
    sequence: int
    at: datetime  # when they came
    wanted: str  # the variant they wanted first
    why: str
    waited_minutes: float
    person_id: str | None  # who helped them. None: nobody did


@dataclass(frozen=True)
class HelpedShopper:
    """Who helped somebody that asked for something, and how much time there was for it.

    One row for each request of a visitor, with busy_floor on (WorldOptions).
    """

    run_id: str
    store_id: str
    event_id: str  # the request's id
    sequence: int
    at: datetime
    person_id: str
    waited_minutes: float
    rush: float  # 0: nobody waited before them. 1: as many as there were people on the floor
    # Whether somebody spoke of another size or style, or of a second thing. If not, what else they
    # would have taken is in no row of theirs but, for a second thing, unspoken_wishes.
    offered: bool


@dataclass(frozen=True)
class Employee:
    """Somebody who worked in the shop, and how good they are at it. One row, on their first day.

    The shop knows who they are and when they began. What it does not know is the number.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # the opening of the first day of the run on which they are there
    person_id: str
    # It can be long before the run. None: the owner, or somebody who only helps out.
    began: date | None
    # What they can do once they know the shop: 1 is the usual seller. None without able_staff.
    ability: float | None


@dataclass(frozen=True)
class WaitingBox:
    """A delivery of one variant that was not on the shelf when it landed.

    Until on_shelf_at its units are in the building and nobody can buy them. They are not in the
    physical units. Only a run with boxes_wait on (WorldOptions) has these.
    """

    run_id: str
    store_id: str
    event_id: str  # the delivery's id
    sequence: int
    at: datetime  # when it landed
    variant_id: str
    units: int
    # Whether the record had them from the moment they landed. If not, from on_shelf_at.
    booked_at_the_door: bool
    on_shelf_at: datetime | None  # None: not while the run lasted


@dataclass(frozen=True)
class MarkdownCoin:
    """A shoe whose first markdown a coin decided. Only a run with markdown_coin on has these.

    Each shoe has at most one. cut says what the coin said, and not whether the shoe is ever cut:
    from free_on a shoe that kept its price may be cut as any other, and an owner who clears out to
    save the shop cuts it before. Compare by cut, and never by what became of the shoe.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    day: date  # the new price, if it gets one, holds from the next morning
    style_id: str
    color: str
    markdown_bps: int  # what the owner had in mind
    cut: bool
    free_on: date | None  # when one that kept its price may be cut. None: it was cut


@dataclass(frozen=True)
class OwnerEvening:
    """What an owner had time for, on one evening. Only a run with owner_evenings on has these."""

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    day: date
    away: str | None  # why the owner was not there. None: they were
    minutes: float  # that there were
    minutes_used: float
    shoes_due: int  # that the owner would have liked to look at
    shoes_seen: int  # that they did look at
    orders_left: int  # orders to a brand that they did not get to
    tags_left: int  # shoes whose price tag they did not get to change
    checks_left: int  # suppliers with a bill that nobody laid beside what came
    bills_left: int  # suppliers with a bill that was due and that nobody got to
    counts_left: int  # odd sizes that nobody was told to count


@dataclass(frozen=True)
class HiddenLog:
    outcomes: tuple[RequestOutcome, ...] = ()
    balances: tuple[PhysicalBalance, ...] = ()
    adjustment_causes: tuple[AdjustmentCause, ...] = ()
    traffic: tuple[TrafficDay, ...] = ()
    opening_balances: tuple[OpeningBalance, ...] = ()
    delivery_plans: tuple[DeliveryPlan, ...] = ()
    deferred_orders: tuple[DeferredOrder, ...] = ()
    return_reasons: tuple[ReturnReason, ...] = ()
    losses: tuple[StockLoss, ...] = ()
    receipt_errors: tuple[ReceiptError, ...] = ()
    late_entries: tuple[SaleEnteredLate, ...] = ()
    range_drops: tuple[RangeDrop, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    owner_cancellations: tuple[OwnerCancellation, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    clearances: tuple[Clearance, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    closings: tuple[StoreClosing, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    rescue_steps: tuple[RescueStep, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    shopper_kinds: tuple[ShopperKind, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    tried_on: tuple[TriedOn, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    stayed_home: tuple[StayedHome, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    won_back: tuple[WonBack, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    lasting_losses: tuple[LastingLossBegun, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    waiting_shoppers: tuple[WaitingShopper, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    unspoken_wishes: tuple[UnspokenWish, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    not_on_the_wall: tuple[NotOnTheWall, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    walked_out: tuple[WalkedOut, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    wrong_rings: tuple[WrongRing, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    wrong_boxes: tuple[WrongBox, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    orders_too_small: tuple[OrderTooSmall, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    hits_again: tuple[HitAgain, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    not_served: tuple[NotServed, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    helped: tuple[HelpedShopper, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    employees: tuple[Employee, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    waiting_boxes: tuple[WaitingBox, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    owner_evenings: tuple[OwnerEvening, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    supplier_endings: tuple[SupplierEnding, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    markdown_coins: tuple[MarkdownCoin, ...] = field(default=(), metadata=ONLY_WITH_ROWS)

    def for_store(self, store_id: str) -> "HiddenLog":
        # It goes over every table, so none is forgotten.
        return HiddenLog(
            **{
                table.name: tuple(
                    row for row in getattr(self, table.name) if row.store_id == store_id
                )
                for table in fields(self)
            }
        )


@dataclass(frozen=True)
class DemandTotals:
    # How many shoppers wanted each variant first, whether or not they got it.
    first_choice_demand: dict[str, int]
    # Shoppers who bought another variant. The store still made a sale.
    substitutions: int
    # Shoppers who bought nothing. These are the lost sales.
    walk_aways: int
    # Shoppers who did not get their first choice: the two above added together.
    unmet_first_choices: int


def demand_totals(outcomes: Iterable[RequestOutcome]) -> DemandTotals:
    """Add up what shoppers asked for and what became of it, each person once: the first time.

    So who asks for another size of what they bring back is not in it. With on_the_wall it is not
    all that people wanted. truth.py adds that up.
    """
    outcomes = [outcome for outcome in outcomes if outcome.first_ask]
    substitutions = sum(outcome.substituted for outcome in outcomes)
    walk_aways = sum(outcome.walked_away for outcome in outcomes)
    return DemandTotals(
        first_choice_demand=dict(Counter(outcome.first_choice for outcome in outcomes)),
        substitutions=substitutions,
        walk_aways=walk_aways,
        unmet_first_choices=substitutions + walk_aways,
    )
