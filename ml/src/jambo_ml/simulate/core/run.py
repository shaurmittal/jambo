"""Running a batch of stores through time.

Each store is run by itself, from its own scenario, so nothing one store does can reach
another. For one store, every event is put in one fixed order (see ordering.py) and processed
once. A request goes to the checkout. An adjustment changes the record. At each close the
recorded units go to the observed layer and the true shelf count to the hidden layer.
"""

import platform
from collections.abc import Sequence
from dataclasses import dataclass, field

from jambo_ml.leaderboard import current_commit
from jambo_ml.simulate.core.clock import BusinessDay, business_days, is_utc, local_day
from jambo_ml.simulate.core.interfaces import Adjustment, Request, StoreScenario
from jambo_ml.simulate.core.manifest import RunManifest
from jambo_ml.simulate.core.ordering import EventKind, Scheduled, in_processing_order
from jambo_ml.simulate.inventory.checkout import checkout
from jambo_ml.simulate.inventory.ledger import Inventory
from jambo_ml.simulate.observations.hidden import (
    AdjustmentCause,
    HiddenLog,
    PhysicalBalance,
    RequestOutcome,
)
from jambo_ml.simulate.observations.observed import (
    ObservedAdjustment,
    ObservedLog,
    ObservedSale,
    StockSnapshot,
)


@dataclass(frozen=True)
class RunResult:
    manifest: RunManifest
    observed: ObservedLog
    hidden: HiddenLog


def run_batch(
    *,
    run_id: str,
    seed: int,
    scenarios: Sequence[StoreScenario],
    code_revision: str | None = None,
) -> RunResult:
    """Run every store in the batch and return both output layers, stores in id order.

    code_revision is read from git when it is not given.
    """
    by_store: dict[str, StoreScenario] = {}
    for scenario in scenarios:
        store_id = scenario.store.store_id
        if store_id in by_store:
            raise ValueError(f"{store_id} is in the batch twice")
        by_store[store_id] = scenario

    rows = _Rows()
    for store_id in sorted(by_store):
        _run_store(run_id, by_store[store_id], rows)

    manifest = RunManifest(
        run_id=run_id,
        seed=seed,
        python_version=platform.python_version(),
        code_revision=current_commit() if code_revision is None else code_revision,
        scenario={"stores": [_settings(by_store[store_id]) for store_id in sorted(by_store)]},
    )
    return RunResult(
        manifest=manifest,
        observed=ObservedLog(
            sales=tuple(rows.sales),
            snapshots=tuple(rows.snapshots),
            adjustments=tuple(rows.adjustments),
        ),
        hidden=HiddenLog(
            outcomes=tuple(rows.outcomes),
            balances=tuple(rows.balances),
            adjustment_causes=tuple(rows.causes),
        ),
    )


@dataclass
class _Rows:
    """Everything a run has written so far."""

    sales: list[ObservedSale] = field(default_factory=list)
    snapshots: list[StockSnapshot] = field(default_factory=list)
    adjustments: list[ObservedAdjustment] = field(default_factory=list)
    outcomes: list[RequestOutcome] = field(default_factory=list)
    balances: list[PhysicalBalance] = field(default_factory=list)
    causes: list[AdjustmentCause] = field(default_factory=list)


def _run_store(run_id: str, scenario: StoreScenario, rows: _Rows) -> None:
    store = scenario.store
    days = business_days(store, scenario.first_day, scenario.days)
    _check(scenario, days)

    # The stock is set up once, here. After this only events change it.
    inventory = Inventory(scenario.opening_units)
    timeline = in_processing_order(
        [
            *(Scheduled(r.at, EventKind.REQUEST, r.request_id, r) for r in scenario.requests),
            *(Scheduled(a.at, EventKind.COUNT, a.adjustment_id, a) for a in scenario.adjustments),
            *(Scheduled(d.closes_at, EventKind.CLOSE, f"close/{d.day}", d) for d in days),
        ]
    )

    observed_count = 0

    def next_observed() -> tuple[str, int]:
        """The id and number of the next observed row. Hidden events never use one up."""
        nonlocal observed_count
        observed_count += 1
        return f"obs-{observed_count:06d}", observed_count

    for sequence, event in enumerate(timeline, start=1):
        # What every row written for this event has in common.
        common = {"run_id": run_id, "store_id": store.store_id, "at": event.at}
        hidden = {**common, "event_id": event.key, "sequence": sequence}
        seen = {**common, "available_at": event.at}

        match event.payload:
            case Request() as request:
                sold = checkout(request, inventory)
                sale_event_id = None
                if sold is not None:
                    sale_event_id, number = next_observed()
                    rows.sales.append(
                        ObservedSale(
                            **seen,
                            event_id=sale_event_id,
                            sequence=number,
                            day=local_day(event.at, store.timezone),
                            variant_id=sold,
                            units=1,
                            paid_cents=scenario.price_cents[sold],
                            currency=store.currency,
                        )
                    )
                rows.outcomes.append(
                    RequestOutcome(
                        **hidden,
                        first_choice=request.first_choice,
                        alternatives=request.alternatives,
                        fulfilled_variant=sold,
                        sale_event_id=sale_event_id,
                    )
                )
            case Adjustment() as adjustment:
                inventory.adjust_record(
                    adjustment.adjustment_id, adjustment.variant_id, adjustment.delta_units
                )
                observed_event_id, number = next_observed()
                rows.adjustments.append(
                    ObservedAdjustment(
                        **seen,
                        event_id=observed_event_id,
                        sequence=number,
                        day=local_day(event.at, store.timezone),
                        variant_id=adjustment.variant_id,
                        delta_units=adjustment.delta_units,
                    )
                )
                rows.causes.append(
                    AdjustmentCause(
                        **hidden,
                        variant_id=adjustment.variant_id,
                        observed_event_id=observed_event_id,
                        cause=adjustment.cause,
                    )
                )
            case BusinessDay() as day:
                for variant_id in inventory.variants:
                    snapshot_event_id, number = next_observed()
                    rows.snapshots.append(
                        StockSnapshot(
                            **seen,
                            event_id=snapshot_event_id,
                            sequence=number,
                            day=day.day,
                            variant_id=variant_id,
                            recorded_units=inventory.recorded(variant_id),
                        )
                    )
                    rows.balances.append(
                        PhysicalBalance(
                            **hidden,
                            day=day.day,
                            variant_id=variant_id,
                            physical_units=inventory.physical(variant_id),
                        )
                    )


def _check(scenario: StoreScenario, days: Sequence[BusinessDay]) -> None:
    """Refuse a scenario that could not happen, before anything is run."""
    store_id = scenario.store.store_id
    offered = set(scenario.opening_units)

    priced = {v for v, cents in scenario.price_cents.items() if type(cents) is int and cents > 0}
    if priced != offered or len(priced) != len(scenario.price_cents):
        raise ValueError(
            f"{store_id} needs a price above zero, in whole cents, for exactly the variants "
            f"it offers. Check: {sorted(offered ^ set(scenario.price_cents)) or 'the amounts'}"
        )

    for request in scenario.requests:
        name = f"Request {request.request_id!r}"
        if not is_utc(request.at):
            raise ValueError(f"{name} needs a UTC time, not {request.at!r}")
        if not any(day.opens_at <= request.at < day.closes_at for day in days):
            raise ValueError(f"{name} at {request.at} arrives while {store_id} is closed")
        for variant_id in (request.first_choice, *request.alternatives):
            if variant_id not in offered:
                raise ValueError(f"{name} names {variant_id}, which {store_id} does not offer")

    for adjustment in scenario.adjustments:
        name = f"Adjustment {adjustment.adjustment_id!r}"
        if not is_utc(adjustment.at):
            raise ValueError(f"{name} needs a UTC time, not {adjustment.at!r}")
        if adjustment.at < days[0].opens_at:
            raise ValueError(f"{name} at {adjustment.at} is before the store first opens")
        if adjustment.variant_id not in offered:
            raise ValueError(
                f"{name} names {adjustment.variant_id}, which {store_id} does not offer"
            )


def _settings(scenario: StoreScenario) -> dict[str, object]:
    store = scenario.store
    return {
        "store_id": store.store_id,
        "currency": store.currency,
        "timezone": store.timezone,
        "open_hour": store.open_hour,
        "close_hour": store.close_hour,
        "first_day": scenario.first_day.isoformat(),
        "days": scenario.days,
        "opening_units": dict(sorted(scenario.opening_units.items())),
        "price_cents": dict(sorted(scenario.price_cents.items())),
        "requests": len(scenario.requests),
        "adjustments": len(scenario.adjustments),
    }
