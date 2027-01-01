"""What a brand offers its shops: closeouts, a price for booking early, swaps and returns.

Off by default, and not wired: nothing calls it yet. Without it a brand has a list price and a box
size, and an owner who bought wrong has no way out but a sale.

- A closeout is what a brand wants to be rid of: cheap, with a deadline and a broken run of sizes.
- Booking a season before the brand's deadline earns a discount and more days to pay, by the size
  of the booking. Changing it late and by much loses the discount.
- A swap is asked for and mostly refused. A yes means a larger order than what goes back.
- Most brands take nothing back. Some do, for a while and for a fee.
- An offer is for a shop that has paid its bills.

The ladder of the discount, the days of a late change and the two fees are each from ONE dealer's
terms (docs/rebuild/evidence/suppliers.md: EV-002, EV-003, EV-006). Everything else is an estimate
there or OUR ASSUMPTION here. docs/world/SUPPLIER-OFFERS.md says which is which.

Offers do not know the future: a function is asked about today, and answers with what is on the
table today. What an owner makes of an offer comes from what they believe, which the caller passes.
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from functools import lru_cache
from math import floor
from random import Random
from typing import Final

from .merchant import Terms
from .supplier_credit import Standing

# Closeouts. How deep they are is an estimate, and how often they come is our assumption.
NO_CLOSEOUTS: Final = 0.3  # of brands never offer one to a small shop
CLOSEOUTS_A_YEAR: Final = (1, 6)  # of the others
CLOSEOUT_OFF: Final = (20, 40, 60)  # percent off the usual price for shops: least, usual, most
OPEN_DAYS: Final = (3, 14)  # until the deadline
CLOSEOUT_LEAD_DAYS: Final = (4, 14)  # the goods are there, so it is quick
MIDDLE_LEFT: Final = 0.25  # the chance that the size in the middle is left. The last ones all are
MOST_OF_A_SIZE: Final = 6  # pairs for one shop

# Swaps. Success is an estimate, and that more has to be bought is from one old source (EV-016).
SWAP_YES: Final = (0.10, 0.25, 0.50)
SWAP_PERCENT: Final = (100, 150)  # what has to be ordered, of the value that goes back
SWAP_MOST_PERCENT: Final = (5, 30)  # of what the shop bought in a year, at cost

# Returns. The two fees are found (EV-003, EV-006). The rest is our assumption.
RETURNS: Final = 0.2  # of brands take goods back at all
RETURN_DAYS: Final = (30, 90)  # after they came
RETURN_FEES: Final = ((15, 0), (0, 400))  # percent of the price, or cents for a pair

# A booking that is changed by more than this share, so few days before it ships, loses its
# discount (EV-003).
LATE_CHANGE_DAYS: Final = 45
LATE_CHANGE_PERCENT: Final = 10

LADDERS: Final = 0.5  # of brands give a discount for booking early. Our assumption
LADDER_SCALE: Final = (50, 150)  # percent of the found sums, by brand. Our assumption

# Owners. ALL OUR ASSUMPTION: nothing was found on when a shop refuses.
TAKES_CLOSEOUTS: Final = 0.7
WEEKS_OF_CLOSEOUT: Final = (6, 26)
STRETCH_PERCENT: Final = (0, 25)
SWAP_AFTER_WEEKS: Final = (13, 52)


@dataclass(frozen=True, slots=True)
class Step:
    """One step of the discount for booking early."""

    from_cents: int  # of the whole booking
    percent_off: int
    net_days: int | None  # days to pay the bill. None: as always

    def __post_init__(self) -> None:
        if (
            any(type(value) is not int for value in (self.from_cents, self.percent_off))
            or self.from_cents < 0
            or not 0 <= self.percent_off < 100
            or (self.net_days is not None and (type(self.net_days) is not int or self.net_days < 0))
        ):
            raise ValueError(f"impossible step: {self!r}")


NOTHING_OFF: Final = Step(0, 0, None)
# One dealer programme of an outdoor brand (EV-002).
LADDER: Final = (
    Step(350_000, 2, 30),
    Step(1_000_000, 4, 30),
    Step(1_500_000, 6, 45),
    Step(3_000_000, 8, 60),
)


@dataclass(frozen=True, slots=True)
class OfferHabits:
    """What one brand offers, the same for all its shops."""

    closeouts_a_year: int  # at most one a month
    closeout_off: tuple[int, int]  # percent, the least and the most
    ladder: tuple[Step, ...]  # empty: booking early earns nothing
    swap_yes: float  # the chance that it agrees when it is asked
    swap_percent: int  # the new order, of the value that goes back
    swap_most_percent: int  # of what the shop bought in a year
    return_days: int | None  # None: it takes nothing back
    return_fee_percent: int
    return_fee_cents: int  # for each pair

    def __post_init__(self) -> None:
        low, high = self.closeout_off
        sums = [step.from_cents for step in self.ladder]
        if (
            not 0 <= self.closeouts_a_year <= 12
            or not 0 < low <= high < 100
            or any(a >= b for a, b in zip(sums, sums[1:], strict=False))
            or not 0 <= self.swap_yes <= 1
            or self.swap_percent < 100
            or not 0 <= self.swap_most_percent <= 100
            or (self.return_days is not None and self.return_days < 1)
            or not 0 <= self.return_fee_percent <= 100
            or self.return_fee_cents < 0
        ):
            raise ValueError(f"impossible offers: {self!r}")


@dataclass(frozen=True, slots=True)
class DealHabits:
    """What one owner makes of offers."""

    takes_closeouts: bool
    weeks_of_closeout: int  # buys at most what they think they sell in so many weeks
    stretch_percent: int  # adds at most so much to a booking to reach the next step
    swap_after: int  # weeks without a sale until they ask the brand to swap a shoe

    def __post_init__(self) -> None:
        if self.weeks_of_closeout < 1 or self.stretch_percent < 0 or self.swap_after < 1:
            raise ValueError(f"impossible habits: {self!r}")


@dataclass(frozen=True, slots=True)
class Closeout:
    """One offer of a brand. Shops see it from the day it is shown, and the deadline with it."""

    offer_id: str
    supplier_id: str
    shown: date
    until: date  # the last evening on which it can be taken
    percent_off: int
    lead_days: int


@dataclass(frozen=True, slots=True)
class Offered:
    """One size of a closeout as a shop saw it, and how many pairs the owner took."""

    offer_id: str
    supplier_id: str
    variant_id: str
    units_left: int
    unit_cost_cents: int
    until: date
    ordered: int


@dataclass(frozen=True, slots=True)
class BookingOffer:
    until: date  # the last evening
    ladder: tuple[Step, ...]


@dataclass(frozen=True, slots=True)
class Deal:
    units: int
    terms: Terms


@dataclass(frozen=True, slots=True)
class SwapDeal:
    units: tuple[int, ...]  # that go back, for each line that was asked for
    credit_cents: int  # off the bill of the new order. No money comes back
    must_order_cents: int  # the least that the new order costs


@lru_cache(maxsize=4096)
def offer_habits(seed: int, supplier_id: str) -> OfferHabits:
    """One brand's draw, for good. Each part has a stream of its own."""
    draw = _streams("supplier-offers-v1", seed, supplier_id)
    closeouts, ladder, returns = draw("closeouts"), draw("ladder"), draw("returns")
    never = closeouts.random() < NO_CLOSEOUTS
    scale = draw("ladder-scale").randint(*LADDER_SCALE)
    fee = draw("return-fee").choice(RETURN_FEES)
    steps = tuple(
        Step(step.from_cents * scale // 100, step.percent_off, step.net_days) for step in LADDER
    )
    low, high, usual = SWAP_YES[0], SWAP_YES[2], SWAP_YES[1]
    return OfferHabits(
        closeouts_a_year=0 if never else closeouts.randint(*CLOSEOUTS_A_YEAR),
        closeout_off=(CLOSEOUT_OFF[0], CLOSEOUT_OFF[2]),
        ladder=steps if ladder.random() < LADDERS else (),
        swap_yes=draw("swap-yes").triangular(low, high, usual),
        swap_percent=draw("swap-percent").randint(*SWAP_PERCENT),
        swap_most_percent=draw("swap-most").randint(*SWAP_MOST_PERCENT),
        return_days=returns.randint(*RETURN_DAYS) if returns.random() < RETURNS else None,
        return_fee_percent=fee[0],
        return_fee_cents=fee[1],
    )


def deal_habits(seed: int, store_id: str) -> DealHabits:
    """One owner's draw, the same for the whole run."""
    draw = _streams("deal-habits-v1", seed, store_id)
    return DealHabits(
        takes_closeouts=draw("closeouts").random() < TAKES_CLOSEOUTS,
        weeks_of_closeout=draw("weeks").randint(*WEEKS_OF_CLOSEOUT),
        stretch_percent=draw("stretch").randint(*STRETCH_PERCENT),
        swap_after=draw("swap-after").randint(*SWAP_AFTER_WEEKS),
    )


# --- Closeouts ---


def closeouts_open(
    seed: int, supplier_id: str, habits: OfferHabits, today: date
) -> tuple[Closeout, ...]:
    """The closeouts of a brand that a shop can take this evening."""
    last_month = today.replace(day=1) - timedelta(days=1)
    months = ((last_month.year, last_month.month), (today.year, today.month))
    found = (_closeout(seed, supplier_id, habits, *month) for month in months)
    return tuple(offer for offer in found if offer and offer.shown <= today <= offer.until)


def _closeout(
    seed: int, supplier_id: str, habits: OfferHabits, year: int, month: int
) -> Closeout | None:
    offer_id = f"{supplier_id}/{year}-{month:02}"
    draw = _streams("closeout-v1", seed, offer_id)
    if draw("is-one").random() >= habits.closeouts_a_year / 12:
        return None
    low, high = habits.closeout_off
    usual = min(max(CLOSEOUT_OFF[1], low), high)
    shown = date(year, month, draw("shown").randint(1, 28))
    return Closeout(
        offer_id=offer_id,
        supplier_id=supplier_id,
        shown=shown,
        until=shown + timedelta(days=draw("open").randint(*OPEN_DAYS)),
        percent_off=round(draw("off").triangular(low, high, usual)),
        lead_days=draw("lead").randint(*CLOSEOUT_LEAD_DAYS),
    )


def closeout_style(seed: int, offer: Closeout, styles: Sequence[str]) -> str | None:
    """Which of these shoes the brand wants to be rid of. The caller says which can be.

    Every shoe has a number of its own, and the lowest is it. So one more on the list changes
    nothing unless it is the one.
    """
    if not styles:
        return None
    return min(
        styles, key=lambda s: Random(f"closeout-style-v1/{seed}/{offer.offer_id}/{s}").random()
    )


def closeout_sizes(
    seed: int, store_id: str, offer: Closeout, sizes: Sequence[str]
) -> dict[str, int]:
    """How many pairs of each size are left for this shop. sizes go from the smallest up.

    The middle ones have sold, and the ends are over.
    """
    middle = (len(sizes) - 1) / 2
    left = {}
    for place, size in enumerate(sizes):
        draw = Random(f"closeout-size-v1/{seed}/{store_id}/{offer.offer_id}/{size}")
        away = abs(place - middle) / middle if middle else 0.0
        if draw.random() < MIDDLE_LEFT + (1 - MIDDLE_LEFT) * away:
            left[size] = draw.randint(1, MOST_OF_A_SIZE)
    return left


def closeout_orders(
    owner: DealHabits,
    offer: Closeout,
    today: date,
    left: Mapping[str, int],
    believed_a_week: Mapping[str, float],
    on_hand_and_on_order: Mapping[str, int],
    list_cost_cents: Mapping[str, int],
    money_cents: int,
    *,
    standing: Standing = "credit",
) -> dict[str, Deal]:
    """What the owner takes of a closeout, for each size.

    believed_a_week is what the OWNER thinks a size sells, never what it will sell. The size that
    they think sells most goes first when the money is short.
    """
    if not owner.takes_closeouts or standing != "credit" or not offer.shown <= today <= offer.until:
        return {}
    orders = {}
    for size in sorted(left, key=lambda size: (-believed_a_week.get(size, 0.0), size)):
        # A hair more, so that 0.3 a week for 10 weeks is 3 and not 2.
        hope = floor(believed_a_week.get(size, 0.0) * owner.weeks_of_closeout + 1e-9)
        cents = with_percent_off(list_cost_cents[size], offer.percent_off)
        units = min(left[size], hope - on_hand_and_on_order.get(size, 0), money_cents // cents)
        if units > 0:
            orders[size] = Deal(units, Terms(cents, lead_days=offer.lead_days))
            money_cents -= units * cents
    return orders


# --- Booking early ---


def booking_offer(
    habits: OfferHabits, starts: date, closes_days: int | None
) -> BookingOffer | None:
    """The offer for the season that begins on this day.

    closes_days is when the brand's book closes: season_orders.book_of has it, so that there is one
    deadline and not two. None: this brand sends from stock and has no book.
    """
    if closes_days is None or not habits.ladder:
        return None
    return BookingOffer(until=starts - timedelta(days=closes_days), ladder=habits.ladder)


def booked_step(
    offer: BookingOffer | None, booked_cents: int, placed: date, *, standing: Standing = "credit"
) -> Step:
    """The step that a booking earns. booked_cents is all of it, at the usual price."""
    if booked_cents < 0:
        raise ValueError("impossible booking")
    if offer is None or placed > offer.until or standing != "credit":
        return NOTHING_OFF
    earned = [step for step in offer.ladder if step.from_cents <= booked_cents]
    return earned[-1] if earned else NOTHING_OFF


def fill_up_to(owner: DealHabits, ladder: Sequence[Step], wanted_cents: int) -> int:
    """How much the owner books in the end: a little more, if that reaches the next step."""
    for step in ladder:
        more = step.from_cents - wanted_cents
        if more > 0:
            near = more * 100 <= owner.stretch_percent * wanted_cents
            return step.from_cents if near else wanted_cents
    return wanted_cents


def still_discounted(*, booked: int, changed: int, days_to_ship: int) -> bool:
    """Whether a booking keeps its step. changed counts the units added and those taken away."""
    if booked < 1 or changed < 0:
        raise ValueError("impossible change of a booking")
    late = days_to_ship <= LATE_CHANGE_DAYS
    return not (late and changed * 100 > LATE_CHANGE_PERCENT * booked)


def with_percent_off(cents: int, percent: int) -> int:
    """A price in whole cents, rounded for the brand."""
    if cents < 1 or not 0 <= percent < 100:
        raise ValueError("impossible price")
    return cents - cents * percent // 100


# --- Swaps and returns ---


def swap_answer(
    seed: int,
    supplier_id: str,
    store_id: str,
    habits: OfferHabits,
    asked: date,
    *,
    standing: Standing = "credit",
) -> bool:
    """Whether the brand agrees to a swap. It has one answer for a shop in each half of a year."""
    if standing != "credit":
        return False
    half = f"{asked.year}-{1 if asked.month <= 6 else 2}"
    draw = Random(f"swap-answer-v1/{seed}/{supplier_id}/{store_id}/{half}")
    return draw.random() < habits.swap_yes


def swap_deal(
    habits: OfferHabits, wanted: Sequence[tuple[int, int]], bought_a_year_cents: int
) -> SwapDeal:
    """What a brand that said yes takes back, and what the shop has to order for it.

    wanted has units and what one cost the shop, the ones it wants to be rid of most first.
    """
    if bought_a_year_cents < 0 or any(units < 0 or cents < 1 for units, cents in wanted):
        raise ValueError("impossible swap")
    room = bought_a_year_cents * habits.swap_most_percent // 100
    back, credit = [], 0
    for units, cents in wanted:
        taken = min(units, (room - credit) // cents)
        back.append(taken)
        credit += taken * cents
    return SwapDeal(tuple(back), credit, -(-credit * habits.swap_percent // 100))


def return_credit(
    habits: OfferHabits,
    paid_cents: int,
    came: date,
    today: date,
    *,
    standing: Standing = "credit",
) -> int | None:
    """What a brand gives for one unsold pair that is sent back. None: it does not take it."""
    if paid_cents < 1 or came > today:
        raise ValueError("impossible return")
    if habits.return_days is None or standing != "credit":
        return None
    if (today - came).days > habits.return_days:
        return None
    fee = -(-paid_cents * habits.return_fee_percent // 100) + habits.return_fee_cents
    return max(0, paid_cents - fee)


def _streams(what: str, seed: int, name: str) -> Callable[[str], Random]:
    if not isinstance(name, str) or not name.strip():
        raise ValueError("missing identity")

    def draw(part: str) -> Random:
        return Random(f"{what}/{seed}/{name}/{part}")

    return draw
