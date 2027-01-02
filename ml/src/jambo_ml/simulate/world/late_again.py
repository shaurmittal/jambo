"""What a large brand does when a shop pays it a month late, and what it does the second time.

Off by default. Without it a large brand wants cash three to twenty days after a bill was due, is as
before some months later, and the sixth time is like the first. So paying the largest brand late
cost a shop nothing (docs/world/PAYING-LATE.md).

With it, by the answer of a shop owner's side (Ishnoor, 2 January 2027), as middles of ranges:

- The first time nothing happens for about a month. Then boxes that are ready stay with the brand
  and new orders are cash on delivery, until the bill is paid. After that all is as before.
- The second time the shop loses its days to pay, and gets them back after three to six months and
  more without a late bill. Shoes that every shop wants go to others first. A season's order that
  is ready is held, and cancelled when the old bill still is not paid.
- Some brands add 1 to 1.5 of 100 for every month that a bill is late.

It is about large brands. A small one is as before (pays_first.py). How many brands charge the fee,
how long they remember, how much is scarce and every other width are OUR ASSUMPTION. Nothing was
measured in a store or taken from a dataset. docs/world/LATE-AGAIN.md says why each is what it is.
"""

from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import date
from random import Random
from typing import Final

from .supplier_credit import Standing, SupplierCredit

HOLDS_AFTER: Final = (20, 40)  # days past due until boxes stay there
STOPS_AFTER_MORE: Final = (15, 60)  # days on top of that, until it takes no order
CLEAN_DAYS: Final = (90, 210)  # without a late bill, until the shop has days to pay again
REMEMBERS_DAYS: Final = (365, 730)  # after a slip: another one within them is a second time
CHARGES: Final = 0.5  # of large brands add a fee
FEE_BPS: Final = (100, 150)  # of what is late, for every month
A_MONTH: Final = 30  # days late, until a bill costs a fee
CANCELS_AFTER: Final = (20, 60)  # days that a season's order lies ready and the bill is not paid
SCARCE: Final = 0.15  # of a brand's styles are ones that it has too few of
OTHERS_FIRST: Final = (0.4, 0.8)  # of the orders for those, from a shop that was late twice


@dataclass(frozen=True, slots=True)
class LateRule:
    """How one large brand treats whoever pays late. Hidden: a shop learns it by paying late."""

    holds_after: int
    stops_after: int
    clean_days: int
    remembers_days: int
    fee_bps: int  # a month. 0: it charges nothing
    cancels_after: int
    others_first: float

    def __post_init__(self) -> None:
        days = (self.holds_after, self.clean_days, self.remembers_days, self.cancels_after)
        if (
            any(type(n) is not int or n < 1 for n in days)
            or not self.holds_after < self.stops_after
            or not 0 <= self.fee_bps <= 10_000
            or not 0 <= self.others_first <= 1
        ):
            raise ValueError(f"impossible rule for a late bill: {self!r}")


@dataclass(frozen=True, slots=True)
class Slips:
    """What one brand remembers of one shop."""

    began: tuple[date, ...] = ()  # the evenings on which it began to hold boxes back
    last_late: date | None = None  # the last evening on which it did
    twice: bool = False  # the last slip came while it remembered another


def late_rule(seed: int, supplier_id: str) -> LateRule:
    """One brand's rule, the same for every shop it sells to. Each part has a stream of its own."""
    if not isinstance(supplier_id, str) or not supplier_id.strip():
        raise ValueError("missing supplier")

    def draw(name: str) -> Random:
        return Random(f"late-again-v1/{seed}/{supplier_id}/{name}")

    holds = draw("holds").randint(*HOLDS_AFTER)
    fee = draw("fee")
    return LateRule(
        holds_after=holds,
        stops_after=holds + draw("stops").randint(*STOPS_AFTER_MORE),
        clean_days=draw("clean").randint(*CLEAN_DAYS),
        remembers_days=draw("remembers").randint(*REMEMBERS_DAYS),
        fee_bps=fee.randint(*FEE_BPS) if fee.random() < CHARGES else 0,
        cancels_after=draw("cancels").randint(*CANCELS_AFTER),
        others_first=draw("others").uniform(*OTHERS_FIRST),
    )


def patience_of(rule: LateRule, credit: SupplierCredit) -> SupplierCredit:
    """The brand's credit (supplier_credit.py) with the days of this rule in it."""
    return replace(
        credit,
        cash_after=rule.holds_after,
        stop_after=rule.stops_after,
        trust_days=rule.clean_days,
    )


def seen_tonight(rule: LateRule, was: Slips, today: date, oldest_due: date | None) -> Slips:
    """What the brand remembers after tonight. Asked every evening, once the bills are paid.

    oldest_due is when the oldest of its bills that is still not paid fell due. A slip goes on until
    an evening without a bill that late. The next one is a slip of its own.
    """
    if oldest_due is None or (today - oldest_due).days < rule.holds_after:
        return was
    goes_on = was.last_late is not None and (today - was.last_late).days <= 1
    if goes_on:
        return replace(was, last_late=today)
    again = was.last_late is not None and (today - was.last_late).days <= rule.remembers_days
    return Slips((*was.began, today), today, twice=again)


def standing_with(rule: LateRule, slips: Slips, today: date, oldest_due: date | None) -> Standing:
    """How the brand treats the shop tonight. slips are those after seen_tonight."""
    if oldest_due is not None and (days := (today - oldest_due).days) >= rule.holds_after:
        return "stopped" if days >= rule.stops_after else "cash"
    return "cash" if is_last_in_line(rule, slips, today) else "credit"


def is_last_in_line(rule: LateRule, slips: Slips, today: date) -> bool:
    """Whether the shop was late twice and has not been clean for long enough since."""
    if not slips.twice or slips.last_late is None:
        return False
    return (today - slips.last_late).days < rule.clean_days


def fee_cents(rule: LateRule, today: date, late: Iterable[tuple[date, int]]) -> int:
    """What is added tonight, for bills by the day they were due and what is still to pay of them.

    It stands on the statement of the first of the month, for what is a month late or more.
    """
    owed = 0
    for due, cents in late:
        if cents < 0:
            raise ValueError("nobody owes less than nothing")
        if today.day == 1 and (today - due).days >= A_MONTH:
            owed += cents
    return round(owed * rule.fee_bps / 10_000)


def cancels_it(rule: LateRule, slips: Slips, today: date, ready: date) -> bool:
    """Whether an order for a season that lies ready since that day goes to other shops now.

    Asked while the brand keeps boxes back. Nobody loses a season's order the first time.
    """
    return slips.twice and slips.last_late == today and (today - ready).days >= rule.cancels_after


def is_scarce(seed: int, supplier_id: str, style_id: str) -> bool:
    """Whether the brand has too few of this style for everybody who wants it."""
    return Random(f"late-again-v1/{seed}/{supplier_id}/scarce/{style_id}").random() < SCARCE


def goes_to_others(
    seed: int, rule: LateRule, slips: Slips, today: date, *, store_id: str, style_id: str,
    supplier_id: str,
) -> bool:  # fmt: skip
    """Whether the brand tells this shop that a scarce style is gone. The same for a whole day."""
    if not is_last_in_line(rule, slips, today) or not is_scarce(seed, supplier_id, style_id):
        return False
    key = f"late-again-v1/{seed}/{supplier_id}/others/{store_id}/{style_id}/{today.isoformat()}"
    return Random(key).random() < rule.others_first
