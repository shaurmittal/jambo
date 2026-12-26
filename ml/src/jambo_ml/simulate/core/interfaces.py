"""The shapes the simulator's parts hand to each other.

Everything a run needs to know about one store is in a StoreScenario. The shoppers' requests
can be written out by hand and handed in ("injected"), or come from a DemandSource that makes
them one day at a time. The checkout does not know the difference.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    # Only for the type notes below. The clock imports this file, so a real import would go
    # round in a circle.
    from jambo_ml.simulate.core.clock import BusinessDay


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
    # means they keep it. It means nothing if they buy nothing.
    return_after_days: int | None = None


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
class DayDemand:
    """What a demand source made for one day: who came in, and who of them asked for something.

    Most visitors only look. visits counts everyone, so it is never below the requests.
    """

    visits: int
    requests: tuple[Request, ...] = ()

    def __post_init__(self) -> None:
        if self.visits < len(self.requests):
            raise ValueError(f"{self.visits} visits cannot make {len(self.requests)} requests")


class DemandSource(Protocol):
    """Makes a store's shoppers, one business day at a time.

    It is never given the stock, and it must not look for it. What people want does not depend
    on what is on the shelf. That is what lets the same shoppers be replayed against another
    opening stock.
    """

    def requests_for(self, day: "BusinessDay", discount_bps: Mapping[str, int]) -> DayDemand:
        """Every request of this day.

        discount_bps is the published discount of each variant on sale, in hundredths of a
        percent (2500 is 25% off). Nothing is discounted yet, so for now it is always empty.
        """
        ...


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
    # The first local day each variant is offered. One that is not listed is offered from the
    # start. Before its launch day a variant has no stock rows and nobody can ask for it.
    launch_day: Mapping[str, date] = field(default_factory=dict)
    # How a generated scenario was made, for the run manifest. Empty for one made by hand.
    source: Mapping[str, object] = field(default_factory=dict)
    # The store's catalog. When given, it has to list exactly the variants in opening_units,
    # with the same prices and launch days, and it is written to the observed layer.
    variants: tuple[VariantInfo, ...] = ()
