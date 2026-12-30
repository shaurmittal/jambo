"""A landlord who takes less rent for a time, so as not to lose the shop.

Off by default: nothing uses it until the runtime calls it. Without it a rent never changes, and
whoever planned too large a shop pays for that until the end.

A landlord would much rather wait for their money (asks_for_time.py). They lower the rent when an
empty shop would cost them more, so they only do it for a shop that has paid them late, and more
often the longer that goes on. Mostly the old rent comes back on a day that is agreed at once.
Sometimes it stays lower, and the shop signs for more years.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset. A founder who
knows shoe shops said how landlords go about it. docs/world/LOWER-RENT.md says why each is what it
is.
"""

from collections.abc import Collection
from dataclasses import dataclass
from datetime import date, timedelta
from random import Random
from typing import Final

from .asks_for_time import REMEMBERS_DAYS

# How often a landlord says yes for each rent of the last year that came late, and at most.
YES_PER_LATE: Final = (0.0, 0.12)
MOST_YES: Final = 0.5
LOWER_BY: Final = (0.1, 0.5)  # of the rent
FOR_DAYS: Final = (60, 270)
FOR_GOOD: Final = 0.2  # of the times the rent stays lower
AGAIN_DAYS: Final = 365  # after the old rent is back, or after a no


@dataclass(frozen=True, slots=True)
class LowerRent:
    """What a landlord agreed to. The owner knows all of it."""

    begins: date  # the first day whose rent is lower
    ends: date | None  # the first day of the old rent. None: it stays lower
    keeps: float  # of the rent

    def __post_init__(self) -> None:
        if (
            (self.ends is not None and self.ends <= self.begins)
            or type(self.keeps) not in (int, float)
            or not 0 < self.keeps < 1
        ):
            raise ValueError(f"impossible rent: {self!r}")


def yes_per_late(seed: int, store_id: str) -> float:
    """How soon this store's landlord gives way. Hidden: the owner learns it by asking."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    return Random(f"lower-rent-v1/{seed}/{store_id}").uniform(*YES_PER_LATE)


def lower_rent(
    seed: int,
    store_id: str,
    day: date,
    *,
    late: Collection[date],
    last_asked: date | None,
    was: LowerRent | None,
) -> LowerRent | None:
    """What the landlord says to an owner who asks tonight for a lower rent. None: no.

    late is when each rent fell due that was not paid on that day, as for more_days. last_asked is
    the last day before today on which this was asked, and was the last yes. Whoever asks the same
    twice hears the same.
    """
    if any(due > day for due in late):
        raise ValueError("a late bill from the future")
    if last_asked is not None and last_asked >= day:
        raise ValueError("last_asked has to be before today")
    share = yes_per_late(seed, store_id)
    if last_asked is not None and (day - last_asked).days < AGAIN_DAYS:
        return None
    if was is not None and (was.ends is None or (day - was.ends).days < AGAIN_DAYS):
        return None

    def luck(name: str) -> Random:
        return Random(f"lower-rent-{name}-v1/{seed}/{store_id}/{day}")

    waited = sum((day - due).days <= REMEMBERS_DAYS for due in late)
    if luck("answer").random() >= min(MOST_YES, share * waited):
        return None
    begins = day + timedelta(days=1)
    for_good = luck("for-good").random() < FOR_GOOD
    ends = None if for_good else begins + timedelta(days=luck("days").randint(*FOR_DAYS))
    return LowerRent(begins, ends, 1 - luck("less").uniform(*LOWER_BY))


def asks_for_less(
    day: date, *, late: Collection[date], last_asked: date | None, was: LowerRent | None
) -> bool:
    """Whether an owner in trouble asks for a lower rent tonight. All of it is known to them.

    Nobody asks for less who has paid every rent on its day, and that is no question that was turned
    down either: they can ask on the evening after the first late one. The rest is as in lower_rent.
    """
    if not any(0 <= (day - due).days <= REMEMBERS_DAYS for due in late):
        return False
    if last_asked is not None and (day - last_asked).days < AGAIN_DAYS:
        return False
    return was is None or (was.ends is not None and (day - was.ends).days >= AGAIN_DAYS)


def rent_due(rent_cents: int, day: date, agreed: LowerRent | None) -> int:
    """The rent of a bill that falls due on this day. What was owed before is not made smaller."""
    if agreed is None or day < agreed.begins or (agreed.ends is not None and day >= agreed.ends):
        return rent_cents
    # In whole tens, as rents are. A rent of ten or less stays as it is, or no bill would come.
    return max(min(rent_cents, 1000), round(rent_cents * agreed.keeps / 1000) * 1000)
