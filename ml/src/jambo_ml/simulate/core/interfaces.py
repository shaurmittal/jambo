"""The shapes the simulator's parts hand to each other.

Everything a run needs to know about one store is in a StoreScenario. In this first version
the shoppers' requests are written out by hand and handed in ("injected"). Later the demand
engine will make them from a store's profile, and the checkout will not know the difference.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime
from typing import Protocol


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
