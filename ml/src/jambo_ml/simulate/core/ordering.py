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
    """

    RECEIPT = 0
    PRICE_CHANGE = 1
    REQUEST = 2
    COUNT = 3
    CLOSE = 4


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
