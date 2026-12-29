"""What a landlord or a supplier answers to an owner who asks for more time to pay.

Off by default: nothing uses it until the runtime calls it. Without it every bill is due on its day,
and a store that cannot pay is late.

A yes puts a bill off and takes nothing off it. Whoever has waited for this store's money before
says no more often. When an owner asks is not decided here: it belongs to the rescues
(docs/world/RESCUES.md).

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/ASKS-FOR-TIME.md says why each is what it is.
"""

from collections.abc import Collection
from dataclasses import dataclass
from datetime import date, timedelta
from random import Random
from typing import Final

from .fixed_costs import COMES_FIRST

LANDLORD: Final = "landlord"  # who is asked. A supplier goes by its id
# How often a party says no to a store that never paid it late.
LANDLORD_NO: Final = (0.3, 0.9)
SUPPLIER_NO: Final = (0.1, 0.7)
MORE_NO: Final = (0.02, 0.2)  # on top of that, for each bill that it had to wait for
REMEMBERS_DAYS: Final = 365  # after that nobody holds a late bill against the store
# A yes is for some days, from the least to the most that this store is given.
LEAST_DAYS: Final = 7
LANDLORD_MOST_DAYS: Final = (14, 60)
SUPPLIER_MOST_DAYS: Final = (14, 45)
# Whoever was asked says no for so many days, whatever they answered. All of this range is longer
# than any time that is given, so nobody puts a bill off again when that time is over.
AGAIN_DAYS: Final = (120, 365)


@dataclass(frozen=True, slots=True)
class AsksForTime:
    """How those whom one store owes money answer. Hidden: the owner learns it by asking."""

    landlord_no: float  # of the times, to a store that never paid late
    supplier_no: float
    more_no: float
    landlord_most_days: int
    supplier_most_days: int
    again_days: int

    def __post_init__(self) -> None:
        shares = (self.landlord_no, self.supplier_no, self.more_no)
        days = (self.landlord_most_days, self.supplier_most_days)
        if (
            not all(type(n) in (int, float) and 0 <= n <= 1 for n in shares)
            or any(type(n) is not int or n < LEAST_DAYS for n in days)
            or type(self.again_days) is not int
            or self.again_days <= max(days)
        ):
            raise ValueError(f"impossible way to ask for time: {self!r}")


def asks_for_time(seed: int, store_id: str) -> AsksForTime:
    """One store's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"asks-for-time-v1/{seed}/{store_id}/{name}")

    return AsksForTime(
        landlord_no=draw("landlord-no").uniform(*LANDLORD_NO),
        supplier_no=draw("supplier-no").uniform(*SUPPLIER_NO),
        more_no=draw("more-no").uniform(*MORE_NO),
        landlord_most_days=draw("landlord-days").randint(*LANDLORD_MOST_DAYS),
        supplier_most_days=draw("supplier-days").randint(*SUPPLIER_MOST_DAYS),
        again_days=draw("again").randint(*AGAIN_DAYS),
    )


def more_days(
    seed: int,
    store_id: str,
    rule: AsksForTime,
    who: str,
    day: date,
    *,
    late: Collection[date],
    last_asked: date | None,
) -> int | None:
    """How many more days the landlord or one supplier gives an owner who asks today. None: no.

    late is when each bill of theirs fell due that was not paid on that day, whether it is paid by
    now or not. Nobody knows of bills of others. last_asked is the last day before today on which
    this owner asked them, and None if they never did.

    The answer goes by nothing else, so whoever asks the same twice hears the same.
    """
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    # The staff, the bank and the carrier are never asked: their bills cannot wait.
    if not who.strip() or (who != LANDLORD and f"{who}/".startswith(COMES_FIRST)):
        raise ValueError(f"nobody to ask for time: {who!r}")
    if any(due > day for due in late):
        raise ValueError("a late bill from the future")
    if last_asked is not None and last_asked >= day:
        raise ValueError("last_asked has to be before today")
    if last_asked is not None and (day - last_asked).days < rule.again_days:
        return None

    def luck(name: str) -> Random:
        return Random(f"asks-for-time-{name}-v1/{seed}/{store_id}/{who}/{day}")

    landlord = who == LANDLORD
    waited = sum((day - due).days <= REMEMBERS_DAYS for due in late)
    no = (rule.landlord_no if landlord else rule.supplier_no) + rule.more_no * waited
    # The same throw whatever the store did before, so one more late bill never makes a yes.
    if luck("answer").random() < no:
        return None
    most = rule.landlord_most_days if landlord else rule.supplier_most_days
    return luck("days").randint(LEAST_DAYS, most)


def due_now(due: date, asked: date, days: int | None) -> date:
    """The day on which a bill is due after this answer. What it is for stays the same.

    due is the day it was due until now, and days the answer of more_days on the day asked. The
    time of a bill that is late already begins on the day of asking. From its own day it could be
    over before it was given.
    """
    if days is None:
        return due
    if type(days) is not int or days < 1:
        raise ValueError(f"impossible time to pay: {days!r}")
    return max(due, asked) + timedelta(days=days)
