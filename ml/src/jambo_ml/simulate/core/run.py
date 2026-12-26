"""Running a batch of stores through time.

Each store is run by itself, from its own scenario, so nothing one store does can reach
another. A store is run one business day at a time. The day's events are collected, put in one
fixed order (see ordering.py) and processed once. A request goes to the checkout. An adjustment
changes the record. At each close the recorded units go to the observed layer and the true
shelf count to the hidden layer.

Going day by day matters once shoppers are generated: a day's demand is only made when the
days before it are over, so it can later react to a price the store set the evening before.
"""

import platform
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import asdict, dataclass, field, fields
from datetime import date

from jambo_ml.leaderboard import current_commit
from jambo_ml.simulate.core.clock import BusinessDay, business_days, is_utc, local_day
from jambo_ml.simulate.core.interfaces import Adjustment, DayDemand, Request, StoreScenario
from jambo_ml.simulate.core.manifest import RunManifest
from jambo_ml.simulate.core.ordering import EventKind, Scheduled, in_processing_order
from jambo_ml.simulate.inventory.checkout import checkout
from jambo_ml.simulate.inventory.ledger import Inventory
from jambo_ml.simulate.observations.hidden import (
    AdjustmentCause,
    HiddenLog,
    PhysicalBalance,
    RequestOutcome,
    TrafficDay,
)
from jambo_ml.simulate.observations.observed import (
    CatalogRow,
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

    Everything is held in memory, which suits tests and small runs. For a large run use
    run_stores, or run_to_disk in simulate/storage/, which keep one store at a time.

    code_revision is read from git when it is not given.
    """
    observed: dict[str, list] = {table.name: [] for table in fields(ObservedLog)}
    hidden: dict[str, list] = {table.name: [] for table in fields(HiddenLog)}
    for store_observed, store_hidden in run_stores(run_id=run_id, scenarios=scenarios):
        for name, rows in observed.items():
            rows.extend(getattr(store_observed, name))
        for name, rows in hidden.items():
            rows.extend(getattr(store_hidden, name))
    return RunResult(
        manifest=run_manifest(
            run_id=run_id, seed=seed, scenarios=scenarios, code_revision=code_revision
        ),
        observed=ObservedLog(**{name: tuple(rows) for name, rows in observed.items()}),
        hidden=HiddenLog(**{name: tuple(rows) for name, rows in hidden.items()}),
    )


def run_stores(
    *, run_id: str, scenarios: Sequence[StoreScenario]
) -> Iterator[tuple[ObservedLog, HiddenLog]]:
    """Run the stores one at a time, in id order, handing over each store's rows as it ends.

    Nothing is kept from one store to the next, so the memory needed is that of the largest
    store, however many stores there are.
    """
    by_store = _by_store(scenarios)
    for store_id in sorted(by_store):
        rows = _Rows()
        _StoreRun(run_id, by_store[store_id], rows).run()
        yield (
            ObservedLog(
                sales=tuple(rows.sales),
                snapshots=tuple(rows.snapshots),
                adjustments=tuple(rows.adjustments),
                catalog=tuple(rows.catalog),
            ),
            HiddenLog(
                outcomes=tuple(rows.outcomes),
                balances=tuple(rows.balances),
                adjustment_causes=tuple(rows.causes),
                traffic=tuple(rows.traffic),
            ),
        )


def run_manifest(
    *,
    run_id: str,
    seed: int,
    scenarios: Sequence[StoreScenario],
    code_revision: str | None = None,
) -> RunManifest:
    """What is needed to make the run again. It can be written before or after the run."""
    by_store = _by_store(scenarios)
    return RunManifest(
        run_id=run_id,
        seed=seed,
        python_version=platform.python_version(),
        code_revision=current_commit() if code_revision is None else code_revision,
        scenario={"stores": [_settings(by_store[store_id]) for store_id in sorted(by_store)]},
    )


def _by_store(scenarios: Sequence[StoreScenario]) -> dict[str, StoreScenario]:
    by_store: dict[str, StoreScenario] = {}
    for scenario in scenarios:
        store_id = scenario.store.store_id
        if store_id in by_store:
            raise ValueError(f"{store_id} is in the batch twice")
        by_store[store_id] = scenario
    return by_store


@dataclass
class _Rows:
    """Everything a run has written so far."""

    sales: list[ObservedSale] = field(default_factory=list)
    snapshots: list[StockSnapshot] = field(default_factory=list)
    adjustments: list[ObservedAdjustment] = field(default_factory=list)
    catalog: list[CatalogRow] = field(default_factory=list)
    outcomes: list[RequestOutcome] = field(default_factory=list)
    balances: list[PhysicalBalance] = field(default_factory=list)
    causes: list[AdjustmentCause] = field(default_factory=list)
    traffic: list[TrafficDay] = field(default_factory=list)


class _StoreRun:
    """One store's run: its stock, and the numbers that carry on from one day to the next."""

    def __init__(self, run_id: str, scenario: StoreScenario, rows: _Rows) -> None:
        self.run_id = run_id
        self.scenario = scenario
        self.rows = rows
        self.days = business_days(scenario.store, scenario.first_day, scenario.days)
        _check(scenario, self.days)
        # The stock is set up once, here. After this only events change it.
        self.inventory = Inventory(scenario.opening_units)
        self.sequence = 0
        self.observed_count = 0
        self.used_ids: set[str] = set()

    def run(self) -> None:
        self._write_catalog()
        adjustments = [
            Scheduled(a.at, EventKind.COUNT, a.adjustment_id, a) for a in self.scenario.adjustments
        ]
        for day in self.days:
            # An adjustment made after closing time belongs to the next day's events.
            due = [event for event in adjustments if event.at <= day.closes_at]
            adjustments = [event for event in adjustments if event.at > day.closes_at]
            self._process([*due, *self._events_of(day)])
        self._process(adjustments)

    def _write_catalog(self) -> None:
        """List the store's products in the observed layer, as of the first opening."""
        opens_at = self.days[0].opens_at
        for variant in sorted(self.scenario.variants, key=lambda variant: variant.variant_id):
            event_id, number = self._next_observed()
            self.rows.catalog.append(
                CatalogRow(
                    run_id=self.run_id,
                    store_id=self.scenario.store.store_id,
                    event_id=event_id,
                    sequence=number,
                    at=opens_at,
                    available_at=opens_at,
                    **asdict(variant),
                )
            )

    def _events_of(self, day: BusinessDay) -> list[Scheduled]:
        """The day's requests, its close and, with a demand source, its line of traffic."""
        requests = [r for r in self.scenario.requests if day.opens_at <= r.at < day.closes_at]
        events = [Scheduled(day.closes_at, EventKind.CLOSE, f"close/{day.day}", day)]
        if self.scenario.demand is not None:
            demand = self.scenario.demand.requests_for(day, {})
            for request in demand.requests:
                _check_request(self.scenario, request, [day])
            requests.extend(demand.requests)
            events.append(Scheduled(day.closes_at, EventKind.CLOSE, f"traffic/{day.day}", demand))
        events.extend(Scheduled(r.at, EventKind.REQUEST, r.request_id, r) for r in requests)
        return events

    def _process(self, events: Iterable[Scheduled]) -> None:
        for event in in_processing_order(events):
            # The ordering refuses an id used twice in one day. This covers the whole run.
            if event.key in self.used_ids:
                raise ValueError(f"The event id {event.key!r} is used twice")
            self.used_ids.add(event.key)
            self.sequence += 1
            self._process_one(event)

    def _next_observed(self) -> tuple[str, int]:
        """The id and number of the next observed row. Hidden events never use one up."""
        self.observed_count += 1
        return f"obs-{self.observed_count:06d}", self.observed_count

    def _process_one(self, event: Scheduled) -> None:
        store, inventory, rows = self.scenario.store, self.inventory, self.rows
        # What every row written for this event has in common.
        common = {"run_id": self.run_id, "store_id": store.store_id, "at": event.at}
        hidden = {**common, "event_id": event.key, "sequence": self.sequence}
        seen = {**common, "available_at": event.at}

        match event.payload:
            case Request() as request:
                sold = checkout(request, inventory)
                sale_event_id = None
                if sold is not None:
                    sale_event_id, number = self._next_observed()
                    rows.sales.append(
                        ObservedSale(
                            **seen,
                            event_id=sale_event_id,
                            sequence=number,
                            day=local_day(event.at, store.timezone),
                            variant_id=sold,
                            units=1,
                            paid_cents=self.scenario.price_cents[sold],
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
                        return_after_days=request.return_after_days,
                    )
                )
            case Adjustment() as adjustment:
                inventory.adjust_record(
                    adjustment.adjustment_id, adjustment.variant_id, adjustment.delta_units
                )
                observed_event_id, number = self._next_observed()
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
                    if not _offered_on(self.scenario, variant_id, day.day):
                        continue
                    snapshot_event_id, number = self._next_observed()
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
            case DayDemand() as demand:
                rows.traffic.append(
                    TrafficDay(
                        **hidden,
                        day=local_day(event.at, store.timezone),
                        visits=demand.visits,
                        requests=len(demand.requests),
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

    unknown = sorted(set(scenario.launch_day) - offered)
    if unknown:
        raise ValueError(f"{store_id} has a launch day for {unknown}, which it does not offer")

    if scenario.variants:
        _check_catalog(scenario)

    for request in scenario.requests:
        _check_request(scenario, request, days)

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


def _check_catalog(scenario: StoreScenario) -> None:
    """Refuse a catalog that says something else than the rest of the scenario."""
    store_id = scenario.store.store_id
    listed = [variant.variant_id for variant in scenario.variants]
    if sorted(listed) != sorted(scenario.opening_units):
        raise ValueError(
            f"{store_id}'s catalog has to list each variant it offers exactly once. Check: "
            f"{sorted(set(listed) ^ set(scenario.opening_units)) or 'a variant listed twice'}"
        )
    for variant in scenario.variants:
        name = f"{store_id}'s catalog entry {variant.variant_id}"
        if variant.list_price_cents != scenario.price_cents[variant.variant_id]:
            raise ValueError(f"{name} has another price than the scenario's price list")
        # A variant with no launch day in the scenario is offered from the first day.
        launch = scenario.launch_day.get(variant.variant_id)
        if variant.launch_day != launch and (
            launch is not None or variant.launch_day > scenario.first_day
        ):
            raise ValueError(f"{name} has another launch day than the scenario")
        if type(variant.cost_cents) is not int or variant.cost_cents < 0:
            raise ValueError(f"{name} needs a cost in whole cents, 0 or more")


def _check_request(scenario: StoreScenario, request: Request, days: Sequence[BusinessDay]) -> None:
    """Refuse a request that is not made during one of these days, for something on offer."""
    store_id = scenario.store.store_id
    name = f"Request {request.request_id!r}"
    if not is_utc(request.at):
        raise ValueError(f"{name} needs a UTC time, not {request.at!r}")
    day = next((day.day for day in days if day.opens_at <= request.at < day.closes_at), None)
    if day is None:
        raise ValueError(f"{name} at {request.at} arrives while {store_id} is closed")
    for variant_id in (request.first_choice, *request.alternatives):
        if variant_id not in scenario.opening_units:
            raise ValueError(f"{name} names {variant_id}, which {store_id} does not offer")
        if not _offered_on(scenario, variant_id, day):
            raise ValueError(
                f"{name} names {variant_id} on {day}, which {store_id} does not offer "
                f"before {scenario.launch_day[variant_id]}"
            )


def _offered_on(scenario: StoreScenario, variant_id: str, day: date) -> bool:
    """Whether a variant has launched by this day. One with no launch day always has."""
    launch = scenario.launch_day.get(variant_id)
    return launch is None or launch <= day


def _settings(scenario: StoreScenario) -> dict[str, object]:
    store = scenario.store
    # A generated store has hundreds of variants. Its source is enough to make them again, so
    # only the counts are written next to it.
    stock: dict[str, object] = (
        {
            "source": dict(scenario.source),
            "variants": len(scenario.opening_units),
            "opening_units": sum(scenario.opening_units.values()),
        }
        if scenario.source
        else {
            "opening_units": dict(sorted(scenario.opening_units.items())),
            "price_cents": dict(sorted(scenario.price_cents.items())),
        }
    )
    return {
        "store_id": store.store_id,
        "currency": store.currency,
        "timezone": store.timezone,
        "open_hour": store.open_hour,
        "close_hour": store.close_hour,
        "first_day": scenario.first_day.isoformat(),
        "days": scenario.days,
        **stock,
        "requests": len(scenario.requests),
        "adjustments": len(scenario.adjustments),
    }
