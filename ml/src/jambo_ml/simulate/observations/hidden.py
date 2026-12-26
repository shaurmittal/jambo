"""The hidden layer: the truth only the simulator knows.

A real store never sees any of this. It is here to check the simulator, and later to score a
model's guess at the demand that empty shelves hid. None of it may reach a model's inputs.

sequence is an event's place in its store's run, counting every event.
"""

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class RequestOutcome:
    """What one shopper asked for and what happened. Every request has exactly one."""

    run_id: str
    store_id: str
    event_id: str  # the request's id
    sequence: int
    at: datetime  # UTC
    first_choice: str
    alternatives: tuple[str, ...]
    fulfilled_variant: str | None  # None: the shopper left with nothing
    # The only link from a request to its line on the till.
    sale_event_id: str | None
    # The shopper's plan to bring the item back. It can only happen if something was sold.
    return_after_days: int | None = None

    @property
    def substituted(self) -> bool:
        """The shopper bought something other than the first choice."""
        return self.fulfilled_variant is not None and self.fulfilled_variant != self.first_choice

    @property
    def walked_away(self) -> bool:
        """The shopper bought nothing: a sale the store lost."""
        return self.fulfilled_variant is None


@dataclass(frozen=True)
class PhysicalBalance:
    """What was really on the shelf at closing time."""

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    day: date
    variant_id: str
    physical_units: int


@dataclass(frozen=True)
class AdjustmentCause:
    """Why the recorded units were changed, linked to the observed row that shows the change."""

    run_id: str
    store_id: str
    event_id: str  # the adjustment's id
    sequence: int
    at: datetime
    variant_id: str
    observed_event_id: str
    cause: str


@dataclass(frozen=True)
class TrafficDay:
    """How many shoppers came in on one day, and how many of them asked for something.

    Only days with a demand source have one, and requests handed in by hand are not counted.
    Most stores have no door counter, so this is hidden.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    day: date
    visits: int
    requests: int


@dataclass(frozen=True)
class HiddenLog:
    outcomes: tuple[RequestOutcome, ...] = ()
    balances: tuple[PhysicalBalance, ...] = ()
    adjustment_causes: tuple[AdjustmentCause, ...] = ()
    traffic: tuple[TrafficDay, ...] = ()

    def for_store(self, store_id: str) -> "HiddenLog":
        return HiddenLog(
            outcomes=tuple(row for row in self.outcomes if row.store_id == store_id),
            balances=tuple(row for row in self.balances if row.store_id == store_id),
            adjustment_causes=tuple(
                row for row in self.adjustment_causes if row.store_id == store_id
            ),
            traffic=tuple(row for row in self.traffic if row.store_id == store_id),
        )


@dataclass(frozen=True)
class DemandTotals:
    # How many shoppers wanted each variant first, whether or not they got it.
    first_choice_demand: dict[str, int]
    # Shoppers who bought another variant. The store still made a sale.
    substitutions: int
    # Shoppers who bought nothing. These are the lost sales.
    walk_aways: int
    # Shoppers who did not get their first choice: the two above added together.
    unmet_first_choices: int


def demand_totals(outcomes: Iterable[RequestOutcome]) -> DemandTotals:
    """Add up what shoppers wanted and what became of it."""
    outcomes = list(outcomes)
    substitutions = sum(outcome.substituted for outcome in outcomes)
    walk_aways = sum(outcome.walked_away for outcome in outcomes)
    return DemandTotals(
        first_choice_demand=dict(Counter(outcome.first_choice for outcome in outcomes)),
        substitutions=substitutions,
        walk_aways=walk_aways,
        unmet_first_choices=substitutions + walk_aways,
    )
