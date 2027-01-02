"""The shapes the simulator's parts hand to each other.

Everything a run needs to know about one store is in a StoreScenario. The shoppers' requests
can be written out by hand and handed in ("injected"), or come from a DemandSource that makes
them one day at a time. The checkout does not know the difference.

The owner's side (buying, deliveries, prices, money) is one more part, the BackOffice. The
runtime asks it two questions a day and does not know how it decides.

What goes wrong in a store (an item is worn when it comes back, a pair is stolen, a delivery is
typed in wrong, a sale is keyed in a day late) can be written by hand too, or be drawn by the
Troubles part.
"""

from collections.abc import Iterable, Mapping, Sequence, Set
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta
from functools import cached_property
from typing import TYPE_CHECKING, Literal, Protocol

if TYPE_CHECKING:
    # Only for the type notes below. The clock imports this file, so a real import would go
    # round in a circle.
    from jambo_ml.simulate.core.clock import BusinessDay
    from jambo_ml.simulate.observations.observed import (
        ObservedAnswer,
        ObservedReceipt,
        ObservedReturn,
        ObservedSale,
        WorkedShift,
    )
    from jambo_ml.simulate.world.adviser import Advice
    from jambo_ml.simulate.world.brand_deals import Asked
    from jambo_ml.simulate.world.markdown_coin import Toss
    from jambo_ml.simulate.world.supplier_offers import Offered


class StoreLike(Protocol):
    """What the runtime reads from a store profile, and nothing more.

    The profiles made by simulate/world/business.py fit this as they are. A profile's hidden
    habits (visits per week, weekend weight, size weights) are left out on purpose: the
    runtime cannot leak what it never reads.
    """

    @property
    def store_id(self) -> str: ...
    @property
    def currency(self) -> str: ...
    @property
    def timezone(self) -> str: ...
    @property
    def open_hour(self) -> int: ...
    @property
    def close_hour(self) -> int: ...


@dataclass(frozen=True)
class Request:
    """One shopper asking for one unit.

    A variant is one style in one colour and one size. alternatives are the other variants
    this shopper would accept, best first. With none, the shopper leaves when the first choice
    is not on the shelf.
    """

    request_id: str
    at: datetime  # UTC
    first_choice: str
    alternatives: tuple[str, ...] = ()
    # The shopper's hidden plan to bring the item back this many days after buying it. None
    # means they keep it. It means nothing if they buy nothing. The day comes from here. How
    # the visit goes is a ReturnVisit.
    return_after_days: int | None = None
    # What kind of shopper this is, for the hidden output only. None: the store has no kinds.
    kind: str | None = None
    # What the same person also wants, at the same moment. They ask for it once they have the first
    # thing or something instead of it, or, with second_anyway, whatever happened to that.
    second: "Request | None" = None
    second_anyway: bool = False


@dataclass(frozen=True)
class Adjustment:
    """A change to the recorded units that moves nothing on the shelf.

    For example a recount, or a mistake typed into the stock system. cause is the true reason.
    It is written to the hidden output only.
    """

    adjustment_id: str
    at: datetime  # UTC
    variant_id: str
    delta_units: int
    cause: str


@dataclass(frozen=True)
class ReturnVisit:
    """How it goes when a shopper brings an item back. The day is in their request."""

    after_opening: timedelta  # how long after the store opens they walk in
    # Whether the item goes back on the shelf. If not, the store writes it off there and then.
    sellable: bool
    reason: str  # why it can or cannot be sold again. Hidden output only.


@dataclass(frozen=True)
class Loss:
    """Units that leave the shelf without anyone writing it down.

    If fewer are there by then, only those are lost, and with none left nothing happens. cause
    is the true reason. The whole event is written to the hidden output only. With written_off
    somebody saw it happen, takes the units off the stock record at once and types in why.
    """

    loss_id: str
    at: datetime  # UTC, while the store is open
    variant_id: str
    units: int
    cause: str
    # Not in the text of a loss, so that a run without the setting reads as it always did.
    written_off: bool = field(default=False, repr=False)


@dataclass(frozen=True)
class LateEntry:
    """How a sale that did not reach the records at once gets there in the end.

    The day is not in here: it is always the next one the store is open.
    """

    after_opening: timedelta  # how long after that day's opening the sale is keyed in
    cause: str  # why it was late. Hidden output only.


@dataclass(frozen=True)
class LateSpell:
    """The last part of a day, from some moment until the close, when every sale is late."""

    begins_at: datetime  # UTC, while the store is open
    entry: LateEntry


@dataclass(frozen=True)
class CrowdLoss:
    """From this day on fewer people come. The demand source has it in its crowds already."""

    begins: date
    share_lost: float
    sets_in_days: int
    ends: date | None


@dataclass(frozen=True)
class TryOn:
    """A visitor who tries something on and wants to buy nothing here.

    It is no request. No unit leaves the shelf, and nobody is let down when the item is not there.
    """

    visit_id: str
    at: datetime  # UTC
    variant_id: str


@dataclass(frozen=True)
class DayDemand:
    """What a demand source made for one day: who came in, and who of them asked for something.

    requests has one for each person who asked. What they also want is inside it.

    Most visitors only look. visits counts everyone, so it is never below the requests and those
    who only try something on.
    """

    visits: int
    requests: tuple[Request, ...] = ()
    tried_on: tuple[TryOn, ...] = ()

    def __post_init__(self) -> None:
        if self.visits < len(self.requests) + len(self.tried_on):
            raise ValueError(
                f"{self.visits} visits cannot make {len(self.requests)} requests and "
                f"{len(self.tried_on)} who only try something on"
            )


class DemandSource(Protocol):
    """Makes a store's shoppers, one business day at a time.

    It is never given the stock, and it must not look for it. What people want does not depend
    on what is on the shelf. That is what lets the same shoppers be replayed against another
    opening stock.
    """

    def requests_for(self, day: "BusinessDay", discount_bps: Mapping[str, int]) -> DayDemand:
        """Every request of this day.

        discount_bps is the published discount of each variant on sale, in hundredths of a
        percent (2500 is 25% off). A variant at its normal price is not in it.
        """
        ...

    def more_requests(
        self, day: "BusinessDay", discount_bps: Mapping[str, int], share: float
    ) -> DayDemand:
        """Only the people who come on top of those of requests_for, as this share of them.

        They come because the owner tried to win shoppers back (Morning.more_visits). The others
        must be the same people with and without them, so these have dice and visits of their own.
        It is only asked on a day on which the owner's effort brings somebody.
        """
        ...


class ShopperMemory(Protocol):
    """Which of the day's shoppers stay at home, because of how the days before went.

    It hears how many asked, left with nothing and stayed at home, and nothing else: not which
    item, and not what is on the shelf. So the demand source still makes the same shoppers
    whatever the owner does, and only this says who of them comes.
    """

    def fresh(self) -> "ShopperMemory":
        """The same shoppers on the first morning, when nothing has gone wrong yet."""
        ...

    def who_comes(self, day: "BusinessDay", demand: DayDemand) -> DayDemand:
        """The day's demand without those who stay at home, also of those who only look."""
        ...

    def after_close(self, *, asked: int, disappointed: int, stayed_away: int) -> None:
        """How the day went. It is told every day, also when the store was shut.

        asked: who came for something. disappointed: who of them left with nothing. stayed_away:
        who would have come for something.
        """
        ...


@dataclass(frozen=True)
class WallDemand:
    """One day, once those who came in saw which shoes are there.

    A shoe is a style in one colour (StoreScenario.shoes). It is there when any size of it is.
    """

    # Who asks for something, and for what. Whoever leaves without a word is still a visit. When
    # they also want a second thing whatever becomes of the first, that is the request they make,
    # with its own id, which ends in /2.
    demand: DayDemand
    # What everybody wanted whose request is not the one the demand source made: that request as it
    # was, by its id.
    wanted: Mapping[str, Request] = field(default_factory=dict)
    # Who did not see some of the shoes that are there, by the id of the request as it was made: the
    # variants of their own wishes that they missed. To them it is as if those were gone.
    overlooked: Mapping[str, frozenset[str]] = field(default_factory=dict)
    # The day's demand once those who forgot a shoe that left the shop want another one or nothing
    # (moves_on.py). All of the above is then said of this. None: everybody wants what the demand
    # source made.
    made: DayDemand | None = None


class WallPlaces(Protocol):
    """Which of the shoes that are there have no place on the wall. It keeps nothing."""

    def in_the_back(
        self, day: "BusinessDay", there: Set[str], visible: "Visible"
    ) -> frozenset[str]:
        """The variants nobody sees today: whole shoes, and all of them in there.

        there has the variants with a unit at the opening. visible is what the owner knows by then.
        """
        ...


class WallShoppers(Protocol):
    """What the day's shoppers ask for when they see which shoes are there.

    This is the one part that goes by the shelf, and only by whether something is there at the
    opening. It keeps nothing from one day to the next.
    """

    def who_asks(
        self,
        day: "BusinessDay",
        demand: DayDemand,
        discount_bps: Mapping[str, int],
        last_there: Mapping[str, date],
    ) -> WallDemand:
        """One day. It is only asked on those the store is open.

        demand is everybody who comes in and does not know yet what is there. discount_bps is what
        the demand source was given. last_there has the last day on which each variant had a unit
        at the opening, the boxes of that morning included. For one that has a unit now that is
        today, and one that never had any since the run began is not in it.
        """
        ...


@dataclass(frozen=True)
class PatientDemand:
    """One day, once some went home to wait for a markdown and some of earlier days came for one."""

    # Who comes in today: the day's own shoppers without those who wait, and then who is back.
    demand: DayDemand
    waits: tuple[Request, ...] = ()  # what those who went home would have asked for
    # Of the requests in demand, those of people who are back: the visit they waited since, by the
    # id of the request they make today.
    comes: Mapping[str, str] = field(default_factory=dict)


class ShopperPatience(Protocol):
    """Which of the day's shoppers go home to wait for a markdown, and who of them is back.

    It hears the published prices and nothing else: not the shelf, and not what became of anybody.
    """

    def fresh(self) -> "ShopperPatience":
        """The same shoppers on the first morning, when nobody waits yet."""
        ...

    def who_waits(
        self, day: "BusinessDay", demand: DayDemand, discount_bps: Mapping[str, int]
    ) -> PatientDemand:
        """One day. It is asked in the order of the days, and only on those the store is open.

        demand is everybody who would come in today, without those who stay at home (ShopperMemory)
        and with what they ask for once they see what is there (WallShoppers).
        discount_bps is what the demand source was given.
        """
        ...


@dataclass(frozen=True)
class AgainDemand:
    """One day, once those came in who come again for what was gone when they first asked."""

    # Who comes in today: everybody who would have come anyway, and then those who come again.
    demand: DayDemand
    # Of the requests in demand, those of people who come again: the id of the request they first
    # made, by the id of the one they make today. is_first_ask tells the two kinds of id apart.
    again: Mapping[str, str] = field(default_factory=dict)


class ShopperHope(Protocol):
    """Who comes again for a size that was gone, and when.

    It hears who left with nothing and which variants came in. It never hears what is on the shelf.
    """

    def fresh(self) -> "ShopperHope":
        """The same shoppers on the first morning, when nobody has been let down yet."""
        ...

    def who_comes_again(self, day: "BusinessDay", demand: DayDemand) -> AgainDemand:
        """One day. It is asked in the order of the days, and only on those the store is open.

        demand is everybody who comes in today anyway. Whoever comes again asks for what they
        first asked for. If they wanted two things then, they ask for the first one only.
        """
        ...

    def after_close(
        self, day: "BusinessDay", *, let_down: Sequence[Request], came_in: Set[str]
    ) -> None:
        """How the same day went.

        let_down: today's requests of those who left with nothing at all, also of those who came
        again. Somebody who wanted two things and got one of them is not here.
        came_in: the variants of which a box brought a unit since the last time this was told. So
        a box that comes on a closed day counts on the next open one.
        """
        ...


class ShopperExchanges(Protocol):
    """Who brings an item back because of its size, and which size they want then.

    It never hears what is on the shelf. Whether the other size is there is for the checkout.
    """

    def asks_instead(self, request_id: str, came_for: str, bought: str) -> str | None:
        """The variant that somebody asks for right after the refund of bought. None: they only
        take their money.

        request_id: the request they bought it with. came_for: what they asked for first then. It
        is asked once for every item that comes back and can be sold again.
        """
        ...


@dataclass(frozen=True)
class OnShift:
    """Some hours of one day that one person was on the floor."""

    person_id: str
    starts_at: datetime  # UTC
    ends_at: datetime  # UTC


@dataclass(frozen=True)
class NewFace:
    """Somebody who is there for the first time since the run began."""

    person_id: str
    began: date | None  # None: the owner, or somebody who only helps out
    ability: float | None


@dataclass(frozen=True)
class Service:
    """How somebody was helped who asks for something today."""

    person_id: str
    waited_minutes: float
    rush: float
    offered: bool
    mistakes: float = 1.0  # how much likelier than usual one is now


@dataclass(frozen=True)
class Unserved:
    """Somebody who came for something and left without asking."""

    request: Request
    nobody_free: bool  # if not, somebody helped them and they did not want it after all
    waited_minutes: float
    person_id: str | None = None


@dataclass(frozen=True)
class FloorDay:
    """One day on the floor: who was there, whom they helped, and what they unpacked."""

    shifts: tuple[OnShift, ...]
    # Who asks for something, and for what. Whoever left unserved is still a visit. The others can
    # have less in their request than they came with: nobody spoke of the rest.
    demand: DayDemand
    # How each of these requests was served, by its id. Empty when nobody is ever kept waiting.
    served: Mapping[str, Service] = field(default_factory=dict)
    left: tuple[Unserved, ...] = ()
    # When each box is on the shelf that gets there today, by the delivery's id, also of boxes that
    # landed days ago. Empty when no box ever waits (Staff.books_boxes).
    on_the_shelf: Mapping[str, datetime] = field(default_factory=dict)
    new_faces: tuple[NewFace, ...] = ()
    mistakes: float = 1.0  # how much likelier than usual one is today, over the whole day


class Staff(Protocol):
    """The people of a store, and what depends on whether there are enough of them.

    It hears who comes in and what they want, and which boxes landed, and never what is on the
    shelf. So the same people come in whoever is there to help them.
    """

    # Whether a box waits until somebody unpacks it, and when it is on the record then: from the
    # moment it lands, or only once it is on the shelf. None: every box is there when it lands.
    books_boxes: Literal["at the door", "when unpacked"] | None

    def fresh(self) -> "Staff":
        """The same people on the first morning, with nothing unpacked yet to do."""
        ...

    def day(
        self,
        day: "BusinessDay",
        demand: DayDemand,
        landed: "Sequence[Delivery]",
        *,
        hours_bps: int,
        is_open: bool,
    ) -> FloorDay:
        """One day. It is asked every day, in order, also on those the store is shut.

        demand is everybody who comes in and asks, once all else that has a say in it has had it.
        landed: what a supplier brought this morning, without news of what never comes. hours_bps:
        how much of the usual hours the owner pays for (Morning.hours_bps).
        """
        ...


class Till(Protocol):
    """What the till is told when an item is sold. Now and then that is another size or colour."""

    def rung_up_as(self, request_id: str, bought: str, likelier: float = 1.0) -> str:
        """The variant that goes in the books when bought is sold: nearly always bought itself.

        likelier: how much likelier a mistake is than usual, by how busy it is (Staff).

        It is asked once for every sale, at the moment the item leaves the shelf, and never hears
        what is on the shelf or on the record. request_id: the request it was bought with.
        """
        ...


class Floor(Protocol):
    """What happens to the pairs that a shopper leaves lying about. Hidden: nobody sees it."""

    def put_back_as(
        self, request_id: str, asked_for: str, shelf: Mapping[str, int], likelier: float = 1.0
    ) -> tuple[str, str] | None:
        """The size a pair is of and the size of the box it is in now. None: all is where it was.

        likelier: how much likelier a mistake is than usual, by how busy it is (Staff).

        It is asked once for every wish, right after it was answered, whether they got it or not.
        shelf is what is really there by then, to look at only. Both sizes are of one shoe, and
        there is at least one of the first.
        """
        ...


@dataclass(frozen=True)
class NewPrice:
    """What a variant costs and its full price from one day on: a line of a brand's new price list.

    Nothing in the store may act on it before that day. The owner may leave the tag of a shoe that
    is sold at less as it is, and give it the new price when it is back at the full one.
    """

    day: date
    cost_cents: int
    list_price_cents: int


@dataclass(frozen=True)
class VariantInfo:
    """One line of a store's catalog: what a variant is, as the store itself knows it.

    None of this is hidden. A store knows its own products, what they cost it and when it
    plans to launch them.
    """

    variant_id: str
    style_id: str
    color: str
    size: str  # the label on the box, for example "8" or "M"
    size_index: int  # the size's place in the size run, smallest first. Labels do not sort.
    supplier_id: str
    launch_day: date  # the first local day it is offered
    cost_cents: int  # what the store pays for one unit
    list_price_cents: int  # the price before any discount
    # The day the store hears of it, when that is during the run. None: it knew before. The
    # variant is listed in the store's records from then on, and until then nothing in the store
    # may act on it. It is not a column of the records: the time of the row says it.
    announced_day: date | None = None
    # Every new price that comes during the run, the first one first. The two amounts above are as
    # of the first day. Like the day above it is not a column of the records.
    new_prices: tuple[NewPrice, ...] = ()

    def on_day(self, day: date) -> "VariantInfo":
        """The same line with the cost and the list price of this day."""
        for new in reversed(self.new_prices):
            if new.day <= day:
                return replace(
                    self, cost_cents=new.cost_cents, list_price_cents=new.list_price_cents
                )
        return self


def listed_later(
    variants: Iterable[VariantInfo], first_day: date, closed_days: Set[date]
) -> dict[str, date]:
    """The variants a store first hears of during the run, with the day its records list them.

    That is the day it hears of them, or the next one it is open. The runtime and the owner both
    ask here, so neither can know of an item before the other.
    """
    listed = {}
    for variant in variants:
        day = variant.announced_day
        if day is not None and day > first_day:
            listed[variant.variant_id] = first_open_day(day, closed_days)
    return listed


def first_open_day(day: date, closed_days: Set[date]) -> date:
    """This day if the store is open on it, or else the next one it is."""
    while day in closed_days:
        day += timedelta(days=1)
    return day


@dataclass(frozen=True)
class NoneToSend:
    """What a supplier says with an order that it calls off because it has none left."""

    # The first day on which there is more. None: it is not made any more, in no size.
    more_from: date | None


@dataclass(frozen=True)
class Delivery:
    """What a supplier brings this morning for one order. An order can come in parts."""

    event_id: str  # its own id, so that it cannot be put on the shelf twice
    order_id: str
    variant_id: str
    received: int  # units that arrive
    cancelled: int = 0  # units of the order the supplier now says it will never send
    # Why, when it says so. It goes into the store's records with the delivery, and the owner acts
    # on what is written there. None: nobody says why.
    answer: NoneToSend | None = None


@dataclass(frozen=True)
class Morning:
    """What the owner's side has settled before the store opens."""

    # Today's price at the till for every variant that has launched, and for no other.
    price_cents: Mapping[str, int]
    # Today's published discount, in hundredths of a percent (2500 is 25% off). A variant at
    # its normal price is left out. It is already in price_cents: it is not taken off again.
    discount_bps: Mapping[str, int] = field(default_factory=dict)
    deliveries: tuple[Delivery, ...] = ()
    # Variants the owner counts this morning. The back office only names them. What the count
    # finds is on the shelf, which it cannot see.
    recounts: tuple[str, ...] = ()
    # By how many pairs a count of this morning is written down wrong, by variant. A shelf with
    # nothing on it is counted right, and nobody writes down less than nothing.
    miscounts: Mapping[str, int] = field(default_factory=dict)
    # Variants of which everything that is left leaves the store this morning, and not to a
    # shopper. The back office only names them here too.
    clearings: tuple[str, ...] = ()
    # How many more people come today because the owner tried to win shoppers back, as a share of
    # the usual visits. 0: nobody. The owner does not know it.
    more_visits: float = 0.0
    # How much of the usual hours the owner pays the staff for today, in hundredths of a percent.
    hours_bps: int = 10_000


@dataclass(frozen=True)
class Cleared:
    """How many units of a variant left the store in one go, as whoever fetched them counted."""

    variant_id: str
    units: int


@dataclass(frozen=True)
class PlacedOrder:
    """One line the owner ordered from a supplier."""

    order_id: str
    variant_id: str
    supplier_id: str
    units: int
    unit_cost_cents: int
    placed_day: date
    promised_day: date  # when the supplier says it will come, which may not be when it does


# "clearing" is money for leftovers that somebody bought in bulk, and "loan" is money that a bank
# lends. Neither is a sale to a shopper. "owner" is money that the owner takes out of the shop to
# live on. It is no bill and no payment, so whoever adds up what a shop costs never has it in there.
type PostingKind = Literal[
    "sale", "invoice", "payment", "credit", "refund", "clearing", "loan", "owner"
]


@dataclass(frozen=True)
class BookPosting:
    """One line in the store's books."""

    kind: PostingKind
    reference: str  # the sale, the invoice, the clearing or the loan it is about
    cents: int
    due_day: date | None = None  # for an invoice: the last day to pay it


@dataclass(frozen=True, slots=True)
class SupplierEnds:
    """A supplier that has had enough of a shop that does not pay, and what it does about it."""

    supplier_id: str
    does: str  # as in world/ends_it.py, for example "court"
    late_cents: int
    court_day: date | None  # only for one who sues


@dataclass(frozen=True, slots=True)
class OwnerCancels:
    """An owner will wait for the rest of an order until a day, and cancel it then.

    It follows from the supplier's plan, so on the evening of the order nobody in the store knows
    it. The owner finds out by waiting.
    """

    order_id: str
    event_id: str  # the delivery without units that ends the order
    day: date
    units: int
    # What the supplier would have done with them: how many would still have come, and the day of
    # its last word.
    supplier_units: int
    supplier_day: date


@dataclass(frozen=True)
class PlannedDelivery:
    """When a delivery will really come. Only the supplier knows. The owner must never see it."""

    order_id: str
    event_id: str
    due_day: date
    received: int
    cancelled: int


# What was less than a brand wants: the sum of the whole order to it, or the pairs of a new style.
type TooSmall = Literal["sum", "pairs"]


@dataclass(frozen=True)
class WantsMore:
    """A seasonal item that the owner decided tonight to order again in the season that is on."""

    style_id: str
    color: str
    pace: float  # how fast it sells against the owner's plan. 1 is by plan
    sold: int  # the pairs behind that pace, tonight's too
    season_began: date


@dataclass(frozen=True)
class TimeSpent:
    """What an owner had time for this evening. See OwnerEvening in observations/hidden.py."""

    away: str | None
    minutes: float
    minutes_used: float
    shoes_due: int
    shoes_seen: int
    orders_left: int
    tags_left: int
    checks_left: int
    bills_left: int
    counts_left: int


@dataclass(frozen=True)
class Evening:
    """What the owner did after closing time."""

    cash_cents: int  # in the bank at the end of the day
    payable_cents: int  # all unpaid bills together
    orders: tuple[PlacedOrder, ...] = ()
    postings: tuple[BookPosting, ...] = ()
    # Not the owner's: the suppliers' private plans for today's orders. Hidden layer only.
    planned: tuple[PlannedDelivery, ...] = ()
    # Of those plans, the ones the owner cuts short. planned is what will happen, after the cut.
    cancels: tuple[OwnerCancels, ...] = ()
    # The variants the owner wanted to order tonight and could not pay for with the money that
    # is free. No order was placed, so the store's records do not show it. An owner who may
    # order a part of a refill is here too, for what was ordered in part. Hidden layer only.
    deferred: tuple[str, ...] = ()
    # The variants there was money for and no order all the same, because the brand sends nothing so
    # small, each with what was too small. None of them is in orders or in deferred. The store's
    # records do not show it. Hidden layer only.
    too_small: tuple[tuple[str, TooSmall], ...] = ()
    # The items the owner dropped from the range tonight, each a style and a colour. The store's
    # records only show that they are not ordered any more. Hidden layer only.
    dropped: tuple[tuple[str, str], ...] = ()
    # What the owner began tonight to save the shop, and what they stopped: each the name of the
    # effort, and "begins" or "ends". The store's records only show what comes of it. Hidden layer
    # only.
    rescue_steps: tuple[tuple[str, str], ...] = ()
    # The seasonal items the owner decided tonight to order again in their season. The store's
    # records only show what is ordered then, if anything. Hidden layer only.
    wants_more: tuple[WantsMore, ...] = ()
    # What an adviser suggested tonight and what the owner did with it.
    advice: "tuple[Advice, ...]" = ()
    # What brands offered cheaply tonight, and what the owner took of it (closeouts).
    offers: "tuple[Offered, ...]" = ()
    # What the owner asked brands tonight to take back, and what they said (brand_swaps).
    brand_deals: "tuple[Asked, ...]" = ()
    # What the owner had time for. None: for everything, as always. Hidden layer only.
    time_spent: TimeSpent | None = None
    # The shoes whose first markdown a coin decided tonight (markdown_coin). Hidden layer only.
    coins: "tuple[Toss, ...]" = ()
    # Whether the store closes for good tonight. The run then ends here for this store: tomorrow
    # has no shoppers, no owner and no rows.
    closes_for_good: bool = False
    # Suppliers that end it tonight with a shop that does not pay.
    ended_by: tuple[SupplierEnds, ...] = ()


class Visible(Protocol):
    """All an owner can look up in the store's own systems.

    The shelf, the shoppers who left with nothing and the suppliers' plans are not here. Two
    questions are about what somebody of the shop saw with their own eyes: cleared_on and
    found_empty_on.
    """

    def recorded_units(self, variant_id: str) -> int:
        """What the stock system says now. The shelf may hold something else."""
        ...

    def units_sold(self, variant_id: str, first_day: date, last_day: date) -> int:
        """Units sold on these days of the store's calendar, both ends included.

        Items that came back later still count: see OwnerView.units_sold for why.
        """
        ...

    def last_sale_day(self, variant_id: str) -> date | None:
        """The day it last sold, or None if it has not sold since the run began."""
        ...

    def sales_on(self, day: date) -> "tuple[ObservedSale, ...]":
        """The sales made that day, as far as they are in the records by now."""
        ...

    def sales_entered_since(self, moment: datetime) -> "tuple[ObservedSale, ...]":
        """The sales that reached the records at this moment or later, whenever they were made.

        Someone who asks every evening, each time from the evening before, gets every sale
        exactly once. Asking for the day's sales would miss the ones keyed in a day late.
        """
        ...

    def returns_on(self, day: date) -> "tuple[ObservedReturn, ...]":
        """The items brought back that day."""
        ...

    def receipts_on(self, day: date) -> "tuple[ObservedReceipt, ...]":
        """The deliveries booked in that day, with the units someone typed in for each."""
        ...

    def answers_on(self, day: date) -> "tuple[ObservedAnswer, ...]":
        """What suppliers said that day about orders they called off because they had none."""
        ...

    def cleared_on(self, day: date) -> tuple[Cleared, ...]:
        """What left the store that day because the owner cleared it out."""
        ...

    def heard_on(self, day: date) -> tuple[str, ...]:
        """What the owner was told that day that somebody had wanted and not got. Not all of it."""

    def shifts_on(self, day: date) -> "tuple[WorkedShift, ...]":
        """Who was on the floor that day, by the shop's own schedule. Empty without a roster."""
        ...

    def found_empty_on(self, day: date) -> frozenset[str]:
        """What somebody asked for that day and the shelf had none of, though the record had some.

        In the order they would take them, a shopper asks for the first choice and then for others
        until they get one. What nobody asked for is not here, and neither is who asked.
        """
        ...


class BackOffice(Protocol):
    """The owner's side of one store: buying, deliveries, prices and money.

    It is given the day and what the owner can see, and nothing else.
    """

    def fresh(self) -> "BackOffice":
        """The same back office on its first day, with nothing remembered.

        A run asks for one when it starts, because a back office remembers its open orders and
        its cash. Without this, running one scenario twice would carry the first run's books
        into the second.
        """
        ...

    def morning(self, day: "BusinessDay", visible: Visible) -> Morning:
        """Asked before the store opens."""
        ...

    def evening(self, day: "BusinessDay", visible: Visible) -> Evening:
        """Asked right after closing time, when the day's stock snapshots are taken."""
        ...

    def tell_the_adviser(self, day: date, variant_id: str) -> None:
        """Somebody did not get this first choice, whether or not they told anybody.

        That is hidden truth. It is only called for a scenario with adviser_knows_all, which is a
        diagnosis. It is for the adviser, and nothing the owner decides alone may go by it.
        """
        ...


class Troubles(Protocol):
    """What goes wrong in one store, apart from what shoppers want and what the owner decides.

    It is part of the simulated truth, so it may see the shelf. Its answers must not depend on
    the batch, on how long the run is or on what was asked before.
    """

    def return_visit(self, request_id: str, day: "BusinessDay") -> ReturnVisit | None:
        """How the buyer behind this request brings the item back on this day.

        It is asked once for each sale to a shopper who plans to return the item, if the day
        they come back is in the run or is the first open day after the sale. None means they
        keep it after all.
        """
        ...

    def losses_on(self, day: "BusinessDay", shelf: Mapping[str, int]) -> tuple[Loss, ...]:
        """What is lost during this day, given what is on the shelf before the store opens.

        It is only asked about days the store is open, and so is late_spell.
        """
        ...

    def typed_units(self, delivery: Delivery, likelier: float = 1.0) -> int:
        """The units someone types into the stock system for this delivery.

        likelier, here and below: how much likelier a mistake is than usual, by how busy the day is
        (Staff).
        """
        ...

    def late_spell(self, day: "BusinessDay", likelier: float = 1.0) -> LateSpell | None:
        """From when on this day's sales are late, or None on an ordinary day."""
        ...


class StoreRoom(Protocol):
    """How well things are found in the building."""

    def not_found(self, units: int, asks: Sequence[str]) -> frozenset[str]:
        """The requests, by id, for a unit that is there and that nobody finds."""


class ShopEars(Protocol):
    """What the owner hears of those who did not get what they asked for."""

    @property
    def notebook(self) -> bool:
        """Whether what they hear is also written down."""

    def heard_as(self, request_id: str, wanted: str, asks_today: int) -> str | None: ...


@dataclass(frozen=True)
class StoreScenario:
    """One store over some days in a row: its opening stock, its prices and what happens."""

    store: StoreLike
    first_day: date  # on the store's own calendar
    days: int
    # Every variant the store offers, with its units on the first morning. A variant listed
    # with 0 is offered but out of stock, which is not the same as a variant never offered.
    opening_units: Mapping[str, int]
    price_cents: Mapping[str, int]
    requests: tuple[Request, ...] = ()
    adjustments: tuple[Adjustment, ...] = ()
    # Makes more requests as the run goes along, on top of the injected ones.
    demand: DemandSource | None = None
    # Leaves some of those out who lately left with nothing. None: everybody comes, always.
    memory: ShopperMemory | None = None
    # Has some of the others ask for something else when a shoe is not there, or for nothing. None:
    # everybody asks for what they came for.
    wall: WallShoppers | None = None
    # Leaves some of what is there in the back, where only those see it who ask for it by name.
    # It needs wall. None: everything that is there is shown.
    wall_places: WallPlaces | None = None
    # Sends some of the others home to wait for a markdown, and brings some back. None: nobody
    # waits.
    patience: ShopperPatience | None = None
    # Brings some of those back who left with nothing. None: they are lost for good.
    hope: ShopperHope | None = None
    # Has some of those who bring an item back ask for another size of it. None: everybody only
    # takes their money.
    exchanges: ShopperExchanges | None = None
    # Who is there to help them, and to unpack what comes. None: there is always somebody.
    crew: Staff | None = None
    # Has a sale go into the books as another size or colour now and then. None: never.
    till: Till | None = None
    # Has a pair end up in the box of another size now and then. None: never.
    floor: Floor | None = None
    # Has a unit that is there not be found now and then. None: it always is.
    room: StoreRoom | None = None
    # Tells the owner of some who did not get what they asked for. None: they hear of nobody.
    ears: ShopEars | None = None
    # A diagnosis and no shop: the adviser in the back office is told of everybody who does not get
    # their first choice. What the owner hears stays what ears makes of it.
    adviser_knows_all: bool = False
    # What the stock system says on the first morning, for exactly the variants in opening_units,
    # when that is not what is really there. None: the record starts right.
    opening_record: Mapping[str, int] | None = None
    # What the demand source does to the store's crowds, for the hidden layer. The runtime only
    # writes down the day it begins. None: nothing.
    crowd_loss: CrowdLoss | None = None
    # The first local day each variant is offered. One that is not listed is offered from the
    # start. Before its launch day a variant has no stock rows and nobody can ask for it.
    launch_day: Mapping[str, date] = field(default_factory=dict)
    # How a generated scenario was made, for the run manifest. Empty for one made by hand.
    source: Mapping[str, object] = field(default_factory=dict)
    # The store's catalog. When given, it has to list exactly the variants in opening_units,
    # with the same prices and launch days, and it is written to the observed layer.
    variants: tuple[VariantInfo, ...] = ()
    # What brands showed for the seasons to come and the owner did not take, each with the style
    # that was taken for its place. None of it is in the catalog, and nobody asks for it.
    passed_over: tuple[tuple[VariantInfo, str], ...] = ()
    # The owner's side. Without one nothing is ever delivered or counted, and every sale is at
    # the price in price_cents.
    back_office: BackOffice | None = None
    # The days on the store's calendar when it stays shut. Nobody comes in on those, so there is
    # no request, no return and no loss. List the days after the run too, up to the first open
    # one: a sale of the last day that is keyed in late waits for that opening, and only then
    # does it get the time of entry it has in a longer run.
    closed_days: frozenset[date] = frozenset()
    # What goes wrong, written by hand. return_visits is by request id: a shopper who planned
    # to return the item and is not listed keeps it. typed_units is by delivery id: a delivery
    # that is not listed is typed in as it came. late_entries is by request id: if that request
    # ends in a sale, the sale reaches the records late.
    return_visits: Mapping[str, ReturnVisit] = field(default_factory=dict)
    losses: tuple[Loss, ...] = ()
    typed_units: Mapping[str, int] = field(default_factory=dict)
    late_entries: Mapping[str, LateEntry] = field(default_factory=dict)
    # Draws more of the four, on top of the ones written by hand.
    troubles: Troubles | None = None

    @cached_property
    def shoes(self) -> Mapping[str, tuple[str, ...]]:
        """Of each variant the shoe it is a size of. Without a catalog each is a shoe of its own."""
        known = {v.variant_id: (v.style_id, v.color) for v in self.variants}
        return {name: known.get(name, (name,)) for name in self.opening_units}

    @cached_property
    def listed_later(self) -> Mapping[str, date]:
        """The variants that are not on the store's first list, with the day they are listed."""
        return listed_later(self.variants, self.first_day, self.closed_days)
