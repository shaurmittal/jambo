"""What a shop that exists already still owes for goods on the first day.

Off by default. Without it every shop begins with full shelves and no open bill at any supplier. So
an older shop sells for weeks what it never pays for, and a shop that loses money from its first day
looks healthy for most of a year.

A shop that was there last month bought goods last month, and has the brand's days to pay for them.
What it owes is what it usually buys in those days, in a few boxes on days of their own. A new
opening owes nothing here: its first stock is another matter.

Only how often a supplier's box came is OUR ASSUMPTION. All else is what the shop already has: what
it buys in a usual week, from whom, and how long each of them waits. More in
docs/world/OPENING-BILLS.md.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from math import isfinite
from random import Random
from typing import Final

DAYS_BETWEEN: Final = (7, 35)  # from one box of a supplier to its next


@dataclass(frozen=True, slots=True)
class OldBill:
    """One bill for goods that came before the first day, and is not due yet."""

    supplier_id: str
    came: date
    due: date
    cents: int


def opening_bills(
    seed: int,
    store_id: str,
    first_day: date,
    *,
    buys: Mapping[str, float],
    net_days: Mapping[str, int],
) -> tuple[OldBill, ...]:
    """Every bill that falls due on the first day or later, the earliest first.

    buys is what the shop buys of each supplier in a usual week, in cents. Each box brings what was
    sold since the one before. Whoever wants the money with the goods has no open bill. Each
    supplier has dice of its own, so one more changes nothing for the others.
    """
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    if any(not isfinite(cents) or cents < 0 for cents in buys.values()):
        raise ValueError("what is bought in a week is a number of cents from 0")
    if set(buys) - set(net_days) or any(days < 0 for days in net_days.values()):
        raise ValueError("every supplier waits a number of days from 0")
    found = []
    for name, a_week in buys.items():
        luck = Random(f"opening-bills-v1/{seed}/{store_id}/{name}")
        # The first day falls into a long wait more often than into a short one.
        waits = range(DAYS_BETWEEN[0], DAYS_BETWEEN[1] + 1)
        wait = luck.choices(waits, weights=waits)[0]
        came = first_day - timedelta(days=luck.randint(1, wait))
        while came + timedelta(days=net_days[name]) >= first_day:
            before = luck.randint(*DAYS_BETWEEN)
            cents = round(a_week * before / 7)
            if cents:
                found.append(OldBill(name, came, came + timedelta(days=net_days[name]), cents))
            came -= timedelta(days=before)
    return tuple(sorted(found, key=lambda bill: (bill.due, bill.supplier_id)))
