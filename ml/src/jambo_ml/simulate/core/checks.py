"""What a run refuses: a scenario, a morning or an evening that could not happen.

Each check stops the run with a sentence that names the store and the thing that is wrong. A
mistake found here is cheap. The same mistake found in a million finished rows is not.
"""

from collections.abc import Sequence
from datetime import date
from typing import get_args

from jambo_ml.simulate.core.clock import BusinessDay, is_utc
from jambo_ml.simulate.core.interfaces import (
    Evening,
    Morning,
    PostingKind,
    Request,
    StoreScenario,
)


def check_scenario(scenario: StoreScenario, days: Sequence[BusinessDay]) -> None:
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
        check_request(scenario, request, days)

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


def check_request(scenario: StoreScenario, request: Request, days: Sequence[BusinessDay]) -> None:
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
        if not offered_on(scenario, variant_id, day):
            raise ValueError(
                f"{name} names {variant_id} on {day}, which {store_id} does not offer "
                f"before {scenario.launch_day[variant_id]}"
            )


def check_morning(scenario: StoreScenario, day: date, morning: Morning) -> None:
    """Refuse prices, deliveries or counts that make no sense for this store on this day."""
    store = f"{scenario.store.store_id} on {day}"
    launched = {v for v in scenario.opening_units if offered_on(scenario, v, day)}

    priced = {v for v, cents in morning.price_cents.items() if type(cents) is int and cents > 0}
    if wrong := sorted((launched ^ set(morning.price_cents)) | (launched - priced)):
        raise ValueError(
            f"{store} needs a price above zero, in whole cents, for exactly the variants that "
            f"have launched. Check: {wrong}"
        )
    for variant_id, bps in morning.discount_bps.items():
        if variant_id not in launched or type(bps) is not int or not 0 < bps < 10_000:
            raise ValueError(
                f"{store} has an impossible discount on {variant_id}: {bps}. It has to be on a "
                f"launched variant, above 0 and below 10000 (100%)"
            )

    for delivery in morning.deliveries:
        name = f"{store}: the delivery {delivery.event_id!r}"
        if delivery.variant_id not in scenario.opening_units:
            raise ValueError(f"{name} brings {delivery.variant_id}, which it does not carry")
        units = (delivery.received, delivery.cancelled)
        if any(type(count) is not int or count < 0 for count in units) or sum(units) == 0:
            raise ValueError(
                f"{name} needs whole units, 0 or more, and at least one received or cancelled"
            )

    if unknown := sorted(set(morning.recounts) - set(scenario.opening_units)):
        raise ValueError(f"{store} cannot count {unknown}, which it does not carry")


def check_evening(scenario: StoreScenario, day: date, evening: Evening) -> None:
    """Refuse orders, postings or supplier plans that make no sense."""
    store = f"{scenario.store.store_id} on {day}"
    ordered = set()
    for order in evening.orders:
        name = f"{store}: the order {order.order_id!r}"
        if order.order_id in ordered:
            raise ValueError(f"{name} is placed twice")
        ordered.add(order.order_id)
        if order.variant_id not in scenario.opening_units:
            raise ValueError(f"{name} is for {order.variant_id}, which it does not carry")
        if type(order.units) is not int or order.units < 1:
            raise ValueError(f"{name} needs at least one whole unit, not {order.units}")
        if order.placed_day != day:
            raise ValueError(f"{name} is dated {order.placed_day}")
    for planned in evening.planned:
        if planned.order_id not in ordered:
            raise ValueError(
                f"{store}: a supplier plans to deliver {planned.order_id!r}, which was not "
                f"ordered this evening"
            )
    for posting in evening.postings:
        if posting.kind not in get_args(PostingKind.__value__):
            raise ValueError(f"{store}: the books have no lines of the kind {posting.kind!r}")


def offered_on(scenario: StoreScenario, variant_id: str, day: date) -> bool:
    """Whether a variant has launched by this day. One with no launch day always has."""
    launch = scenario.launch_day.get(variant_id)
    return launch is None or launch <= day
