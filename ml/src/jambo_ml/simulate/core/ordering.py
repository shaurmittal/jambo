"""The order events are processed in.

The same events must give the same run whatever order they were handed over in. So the order
depends only on the events themselves: the instant first, then the kind, then the id.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from enum import IntEnum


class EventKind(IntEnum):
    """What happens first when two events share an instant: the lower number.

    A delivery is on the shelf before a shopper who arrives at that moment asks for it, and
    the day's closing snapshot comes after everything else.

    A late sale is keyed in before anything else that happens at that moment. So a buyer who
    brings the item back right then gets a refund of a sale the records have. Whatever happened
    earlier that day, a count for example, was done on a record without it.

    A return goes before a request for the same reason as a delivery: the item is back on the
    shelf for a shopper who asks at that moment. A loss goes after a request, so an honest
    shopper gets to the last pair before a thief does. And it goes before a count, so someone
    who counts at that moment finds the unit gone.
    """

    LATE_ENTRY = 0
    RECEIPT = 1
    PRICE_CHANGE = 2
    RETURN = 3
    REQUEST = 4
    LOSS = 5
    COUNT = 6
    CLOSE = 7


@dataclass(frozen=True)
class Scheduled:
    """Something that happens at an instant. key is its id, unique within one store's run."""

    at: datetime
    kind: EventKind
    key: str
    payload: object = None


def in_processing_order(items: Iterable[Scheduled]) -> list[Scheduled]:
    """Sort events by instant, then kind, then id. The same id twice is an error."""
    ordered = sorted(items, key=lambda item: (item.at, item.kind, item.key))
    seen: set[str] = set()
    for item in ordered:
        if item.key in seen:
            raise ValueError(f"The event id {item.key!r} is used twice")
        seen.add(item.key)
    return ordered
