"""What a run refuses: a scenario, a morning or an evening that could not happen.

Each check stops the run with a sentence that names the store and the thing that is wrong. A
mistake found here is cheap. The same mistake found in a million finished rows is not.
"""

from collections.abc import Mapping, Sequence, Set
from dataclasses import replace
from datetime import date, datetime, timedelta
from math import isfinite
from typing import get_args

from jambo_ml.simulate.core.clock import BusinessDay, is_utc, local_day
from jambo_ml.simulate.core.interfaces import (
    AgainDemand,
    DayDemand,
    Delivery,
    Evening,
    FloorDay,
    LateEntry,
    LateSpell,
    Loss,
    Morning,
    PatientDemand,
    PostingKind,
    Request,
    ReturnVisit,
    StoreScenario,
    TooSmall,
    TryOn,
    VariantInfo,
    WallDemand,
)
from jambo_ml.simulate.observations.hidden import is_asked_again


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

    if scenario.opening_record is not None:
        _check_opening_record(scenario, scenario.opening_record)

    if scenario.variants:
        _check_catalog(scenario)

    # A moment is never equal to a date, so the store would quietly stay open on it.
    if wrong := [day for day in scenario.closed_days if isinstance(day, datetime)]:
        raise ValueError(f"{store_id} has a closed day that is a moment and not a date: {wrong[0]}")
    open_days = [day for day in days if day.day not in scenario.closed_days]

    for request in scenario.requests:
        check_request(scenario, request, open_days)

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
        listed = scenario.listed_later.get(adjustment.variant_id)
        if listed is not None and not any(
            day.day == listed and day.opens_at <= adjustment.at for day in days
        ):
            raise ValueError(
                f"{name} names {adjustment.variant_id}, which {store_id} has not heard of by then"
            )

    for loss in scenario.losses:
        check_loss(scenario, loss, open_days)
    _check_return_visits(scenario)
    asked = {request.request_id for request in scenario.requests}
    if scenario.demand is None and (unknown := sorted(set(scenario.late_entries) - asked)):
        raise ValueError(f"There is a late entry for {unknown[0]!r}, and no such request")


def check_who_comes(scenario: StoreScenario, made: DayDemand, came: DayDemand) -> None:
    """Refuse a memory that brings somebody in. It may only keep people at home."""
    asked = {request.request_id for request in made.requests}
    tried = {visitor.visit_id for visitor in made.tried_on}
    if (
        came.visits > made.visits
        or any(r.request_id not in asked for r in came.requests)
        or any(v.visit_id not in tried for v in came.tried_on)
    ):
        raise ValueError(f"{scenario.store.store_id}: somebody came who was never made")


def _wishes(wants: Request) -> set[str]:
    """Every variant that somebody thought of, of both things they may want."""
    both = (wants,) if wants.second is None else (wants, wants.second)
    return {one for wish in both for one in (wish.first_choice, *wish.alternatives)}


def check_who_moves_on(
    scenario: StoreScenario, made: DayDemand, now: DayDemand, there: Set[str]
) -> None:
    """Refuse a day on which somebody forgets a shoe that is there, wants one instead that is not,
    or comes who was not among those the demand source made."""
    shoes = scenario.shoes
    on_the_wall = {shoes[variant_id] for variant_id in there}
    before = {request.request_id: request for request in made.requests}
    ids = [request.request_id for request in now.requests]
    right = replace(now, requests=made.requests) == made and len(ids) == len(set(ids))
    right &= ids == [name for name in before if name in set(ids)]

    def may_want(was: Request, is_now: Request) -> bool:
        if was.first_choice == is_now.first_choice:
            return was.alternatives == is_now.alternatives
        return (
            shoes[was.first_choice] not in on_the_wall
            and shoes.get(is_now.first_choice) in on_the_wall
        )

    now_by_id = {request.request_id: request for request in now.requests}
    for name, was in before.items():
        wishes = [was] if was.second is None else [was, was.second]
        is_now = now_by_id.get(name)
        if is_now is None:
            right &= shoes[was.first_choice] not in on_the_wall
            continue
        # Who forgot the first thing can have come for the second alone.
        right &= any(may_want(one, is_now) for one in wishes)
        if is_now.second is not None:
            right &= was.second is not None and may_want(was.second, is_now.second)
    if not right:
        raise ValueError(f"{scenario.store.store_id}: shoppers forgot what is there")


def check_who_asks(
    scenario: StoreScenario, made: DayDemand, said: WallDemand, there: Set[str]
) -> None:
    """Refuse a day that does not add up: somebody whose shoe is there asks for another or for
    nothing, somebody asks for a shoe that is not there instead, nobody says what they wanted, or
    somebody could go home with one pair twice who did not want two of it.

    there has the variants with a unit at the opening. A shoe that somebody overlooked is not there
    for them.
    """
    shoes = scenario.shoes
    on_the_wall = {shoes[variant_id] for variant_id in there}
    missed: set[tuple[str, ...]] = set()  # by the shopper who is looked at

    def is_there(variant_id: str) -> bool:
        shoe = shoes.get(variant_id)
        return shoe in on_the_wall and shoe not in missed

    def may_ask(wish: Request, ask: Request, taken: Sequence[str] = ()) -> bool:
        """Whether somebody with this wish may ask for this. A second wish is looked at apart.

        taken is all that they may go home with already, and nobody asks for that a second time.
        """
        rest = tuple(one for one in wish.alternatives if one not in taken)
        changes = {"first_choice": ask.first_choice, "alternatives": ask.alternatives}
        same = {"second": ask.second, "second_anyway": ask.second_anyway}
        if ask != replace(wish, **changes, **same) or ask.first_choice in taken:
            return False
        if ask.first_choice == wish.first_choice:
            return ask.alternatives == rest
        gone = not is_there(wish.first_choice) and is_there(ask.first_choice)
        return gone and set(ask.alternatives) <= set(rest)

    def adds_up(wants: Request, ask: Request | None, alone: Request | None) -> bool:
        """ask is what they ask for, or None. alone is a second wish asked without the first."""
        second = wants.second
        two_of_it = second is not None and second.first_choice == wants.first_choice
        if ask is None:
            if is_there(wants.first_choice):
                return False
            if second is None or two_of_it or not wants.second_anyway:
                return alone is None
            return may_ask(second, alone) if alone else not is_there(second.first_choice)
        if ask == wants or alone is not None or not may_ask(wants, ask):
            return False
        if second is None:
            return ask.second is None and not ask.second_anyway
        taken = (ask.first_choice, *ask.alternatives)
        if ask.second is None:
            why = second.first_choice in taken or not is_there(second.first_choice)
            return why and not two_of_it and not ask.second_anyway
        if two_of_it:
            answer = {"first_choice": ask.first_choice, "alternatives": ask.alternatives}
            right = ask.second == replace(second, **answer)
        else:
            right = may_ask(second, ask.second, taken)
        return right and ask.second_anyway == wants.second_anyway

    asks = {request.request_id: request for request in said.demand.requests}
    expected, right = [], True
    for wants in made.requests:
        unseen = said.overlooked.get(wants.request_id, frozenset())
        right &= unseen <= _wishes(wants)
        if wants.request_id not in said.wanted:
            expected.append(wants)
            continue
        ask = asks.get(wants.request_id)
        alone = None if wants.second is None else asks.get(wants.second.request_id)
        missed = {shoes[variant_id] for variant_id in unseen if variant_id in shoes}
        expected.extend(one for one in (ask, alone) if one is not None)
        right &= said.wanted[wants.request_id] == wants and adds_up(wants, ask, alone)
    if (
        not right
        or tuple(expected) != said.demand.requests
        or not said.wanted.keys() <= {request.request_id for request in made.requests}
        or not said.overlooked.keys() <= {request.request_id for request in made.requests}
        or said.demand.visits != made.visits
        or said.demand.tried_on != made.tried_on
    ):
        raise ValueError(
            f"{scenario.store.store_id}: what they ask for and what is on the wall do not add up"
        )


def check_who_waits(
    scenario: StoreScenario, made: DayDemand, said: PatientDemand, waiting: Mapping[str, str]
) -> None:
    """Refuse a day that does not add up: somebody vanishes, or comes who never went home to wait.

    waiting has what those who are back went home for, by the visit they waited since.
    """
    waits = {request.request_id for request in said.waits}
    left = [request for request in made.requests if request.request_id not in waits]
    back = [request for request in said.demand.requests if request.request_id in said.comes]
    if (
        [request for request in made.requests if request.request_id in waits] != list(said.waits)
        or [r for r in said.demand.requests if r.request_id not in said.comes] != left
        or len(back) != len(said.comes)
        or len(set(said.comes.values())) != len(said.comes)
        or any(waiting.get(said.comes[r.request_id]) != r.first_choice for r in back)
        or any(request.alternatives or request.second for request in back)
        or said.demand.visits != made.visits - len(said.waits) + len(back)
        or said.demand.tried_on != made.tried_on
    ):
        raise ValueError(f"{scenario.store.store_id}: those who wait for a markdown do not add up")


def check_who_comes_again(
    scenario: StoreScenario, made: DayDemand, said: AgainDemand, let_down: Mapping[str, Request]
) -> None:
    """Refuse a day that does not add up: somebody comes again who did not leave with nothing.

    let_down has what each of those first asked for who have not got anything since, by its id. If
    they wanted two things, they come again for the first one only.
    """
    usual = len(made.requests)
    back = said.demand.requests[usual:]

    def as_before(request: Request) -> bool:
        first = let_down.get(said.again.get(request.request_id, ""))
        today = {"request_id": request.request_id, "at": request.at}
        return (
            first is not None
            and request.request_id.startswith(f"{first.request_id}/")
            and is_asked_again(request.request_id)
            and request == replace(first, **today, second=None, second_anyway=False)
        )

    if (
        said.demand.requests[:usual] != made.requests
        or not all(as_before(request) for request in back)
        or len(back) != len(said.again)
        or len(set(said.again.values())) != len(back)
        or said.demand.visits != made.visits + len(back)
        or said.demand.tried_on != made.tried_on
    ):
        raise ValueError(f"{scenario.store.store_id}: those who come again do not add up")


def check_exchange(
    scenario: StoreScenario, request: Request, bought: str, day: BusinessDay
) -> None:
    """Refuse an exchange for something that is not another size of what came back."""
    check_request(scenario, request, [day])
    asks = request.first_choice
    # Without a catalog nobody can tell what is a size of what.
    if asks == bought or (scenario.variants and scenario.shoes[asks] != scenario.shoes[bought]):
        raise ValueError(
            f"Request {request.request_id!r} asks for {asks} in exchange for {bought}, which is no "
            "other size of the same shoe"
        )


def check_rung_up(scenario: StoreScenario, request: Request, bought: str, rung_up: str) -> None:
    """Refuse a sale that goes into the books as something nobody could mistake it for."""
    style = {variant.variant_id: variant.style_id for variant in scenario.variants}
    if (
        rung_up not in scenario.opening_units
        or not offered_on(scenario, rung_up, local_day(request.at, scenario.store.timezone))
        # Without a catalog nobody can tell what is a size of what.
        or style.get(rung_up) != style.get(bought)
    ):
        raise ValueError(
            f"The sale to {request.request_id!r} of {bought} is rung up as {rung_up}, which is no "
            "other size or colour of the same shoe that is on sale"
        )


def check_put_back(scenario: StoreScenario, request: Request, pair: str, box: str) -> None:
    """Refuse a mix-up of two things that nobody could put into each other's box."""
    day = local_day(request.at, scenario.store.timezone)
    if (
        pair == box
        or not {pair, box} <= set(scenario.opening_units)
        or not all(offered_on(scenario, name, day) for name in (pair, box))
        # Without a catalog nobody can tell what is a size of what.
        or (scenario.variants and scenario.shoes[pair] != scenario.shoes[box])
    ):
        raise ValueError(
            f"After {request.request_id!r} a pair of {pair} is in the box of {box}, which is no "
            "other size of the same shoe that is on sale"
        )


def _check_return_visits(scenario: StoreScenario) -> None:
    """Refuse a hand-written return that no hand-written shopper plans to make."""
    wishes = [w for r in scenario.requests for w in (r, r.second) if w is not None]
    planned = {wish.request_id: wish.return_after_days for wish in wishes}
    for request_id in scenario.return_visits:
        # A demand source makes its shoppers later, so their ids are not known yet.
        if request_id not in planned and scenario.demand is None:
            raise ValueError(f"There is a return visit for {request_id!r}, and no such request")
        if planned.get(request_id, 1) is None:
            raise ValueError(
                f"There is a return visit for {request_id!r}, whose request has no plan to return"
            )


def _check_opening_record(scenario: StoreScenario, record: Mapping[str, int]) -> None:
    """Refuse a first record that no stock system could have."""
    store_id, there = scenario.store.store_id, scenario.opening_units
    if record.keys() != there.keys():
        raise ValueError(
            f"{store_id} needs a first record of exactly the variants it offers. Check: "
            f"{sorted(record.keys() ^ there.keys())}"
        )
    if wrong := sorted(v for v, units in record.items() if type(units) is not int or units < 0):
        raise ValueError(f"{store_id} needs a first record in whole units, 0 or more: {wrong}")
    apart = (v for v, units in record.items() if units != there[v])
    if early := sorted(v for v in apart if not offered_on(scenario, v, scenario.first_day)):
        raise ValueError(f"{store_id} has a wrong first record of {early}, not on sale yet")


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
        _check_new_prices(scenario, variant, name)
        listed = scenario.listed_later.get(variant.variant_id)
        if listed is None:
            continue
        if units := scenario.opening_units[variant.variant_id]:
            raise ValueError(f"{name} opens with {units} units, and the store hears of it later")
        if listed > variant.launch_day:
            raise ValueError(
                f"{name} has its launch day on {variant.launch_day}, before the store lists it "
                f"on {listed}"
            )


def _check_new_prices(scenario: StoreScenario, variant: VariantInfo, name: str) -> None:
    """Refuse new prices that are out of order or no amounts, or that nobody puts on a tag."""
    if variant.new_prices and scenario.back_office is None:
        raise ValueError(f"{name} gets a new price, and there is nobody to put it on the tag")
    before = scenario.first_day
    for new in variant.new_prices:
        if new.day <= before:
            raise ValueError(
                f"{name} needs its new prices after the first day and in the order of their days, "
                f"and one is on {new.day}"
            )
        amounts = (new.cost_cents, new.list_price_cents)
        if any(type(cents) is not int for cents in amounts) or amounts[0] < 0 or amounts[1] < 1:
            raise ValueError(f"{name} needs a new cost and a new price in whole cents: {new}")
        before = new.day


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
    if request.return_after_days is not None and request.return_after_days < 1:
        raise ValueError(
            f"{name} plans to return the item after {request.return_after_days} days. It has to "
            f"be at least a day"
        )
    if request.second is not None:
        if request.second.at != request.at or request.second.second is not None:
            raise ValueError(f"{name} has a second wish of another moment, or with a third")
        check_request(scenario, request.second, days)
    elif request.second_anyway:
        raise ValueError(f"{name} has no second wish to ask for anyway")


def check_try_on(scenario: StoreScenario, visitor: TryOn, day: BusinessDay) -> None:
    """Refuse somebody who tries on what is not on offer, or while the store is closed."""
    name = f"{scenario.store.store_id}'s visitor {visitor.visit_id!r}"
    if not is_utc(visitor.at) or not day.opens_at <= visitor.at < day.closes_at:
        raise ValueError(f"{name} at {visitor.at!r} comes while the store is closed")
    known = visitor.variant_id in scenario.opening_units
    if not known or not offered_on(scenario, visitor.variant_id, day.day):
        raise ValueError(f"{name} tries on {visitor.variant_id}, which is not on offer")


def check_return_visit(
    scenario: StoreScenario, request_id: str, visit: ReturnVisit, day: BusinessDay
) -> None:
    """Refuse a return that is not made during opening hours."""
    if not timedelta(0) <= visit.after_opening < day.closes_at - day.opens_at:
        raise ValueError(
            f"The return of {request_id!r}, {visit.after_opening} after opening, comes while "
            f"{scenario.store.store_id} is closed"
        )


def check_late_entry(
    scenario: StoreScenario, request_id: str, late: LateEntry, day: BusinessDay
) -> None:
    """Refuse a late sale that would be keyed in outside the opening hours of that day.

    The owner's evening has to find it in the records, and so has that day's closing stock.
    """
    if not timedelta(0) <= late.after_opening < day.closes_at - day.opens_at:
        raise ValueError(
            f"The sale to {request_id!r} is keyed in {late.after_opening} after opening, while "
            f"{scenario.store.store_id} is closed"
        )


def check_late_spell(scenario: StoreScenario, spell: LateSpell, day: BusinessDay) -> None:
    """Refuse a late spell that does not begin while the store is open."""
    if not day.opens_at <= spell.begins_at < day.closes_at:
        raise ValueError(
            f"The late spell of {day.day} begins at {spell.begins_at}, while "
            f"{scenario.store.store_id} is closed"
        )


def check_closed_day(scenario: StoreScenario, demand: DayDemand, day: BusinessDay) -> None:
    """Refuse shoppers in a store that is shut, also the ones who only look."""
    if demand.visits:
        raise ValueError(
            f"{demand.visits} shoppers come in on {day.day}, when {scenario.store.store_id} is "
            f"closed"
        )


def check_loss(scenario: StoreScenario, loss: Loss, days: Sequence[BusinessDay]) -> None:
    """Refuse a loss that is not made during one of these days, of something the store has."""
    store_id = scenario.store.store_id
    name = f"The loss {loss.loss_id!r}"
    if not is_utc(loss.at):
        raise ValueError(f"{name} needs a UTC time, not {loss.at!r}")
    if not any(day.opens_at <= loss.at < day.closes_at for day in days):
        raise ValueError(f"{name} at {loss.at} happens while {store_id} is closed")
    if loss.variant_id not in scenario.opening_units:
        raise ValueError(f"{name} names {loss.variant_id}, which {store_id} does not offer")
    if type(loss.units) is not int or loss.units < 1:
        raise ValueError(f"{name} needs at least one whole unit, not {loss.units}")


def check_typed_units(scenario: StoreScenario, delivery: Delivery, typed: int) -> None:
    """Refuse a number nobody could type in for a delivery."""
    if type(typed) is not int or typed < 0:
        raise ValueError(
            f"{scenario.store.store_id}: the delivery {delivery.event_id!r} cannot be typed in "
            f"as {typed} units"
        )


def check_floor_day(
    scenario: StoreScenario,
    day: BusinessDay,
    made: DayDemand,
    said: FloorDay,
    is_open: bool,
) -> None:
    """Refuse a day on which the staff did what they cannot do.

    They can keep somebody waiting, or not speak of all there is. They make nobody and nothing up.
    """

    def is_less(ask: Request, whole: Request) -> bool:
        """Whether this is the same wish, or the same with something left out."""
        second = ask.second
        if second is not None and (whole.second is None or not is_less(second, whole.second)):
            return False
        alike = replace(ask, alternatives=whole.alternatives, second=whole.second)
        return alike == whole and ask.alternatives in ((), whole.alternatives)

    store = f"{scenario.store.store_id} on {day.day}"
    if not is_open and (said.shifts or said.on_the_shelf):
        raise ValueError(f"{store} is shut, and somebody works")
    for one in said.shifts:
        if not day.opens_at <= one.starts_at < one.ends_at <= day.closes_at:
            raise ValueError(f"{store}: {one.person_id} works while the store is closed")
    came = {request.request_id: request for request in made.requests}
    asks = [request.request_id for request in said.demand.requests]
    left = [one.request.request_id for one in said.left]
    if said.demand.visits != made.visits or sorted(asks + left) != sorted(came):
        raise ValueError(f"{store}: everybody who came is served or leaves, and nobody else")
    for request in said.demand.requests:
        if not is_less(request, came[request.request_id]):
            raise ValueError(f"{store}: {request.request_id} asks for what they did not want")
    if any(one.request != came[one.request.request_id] for one in said.left):
        raise ValueError(f"{store}: somebody leaves with another wish than they came with")
    if not set(said.demand.tried_on) <= set(made.tried_on):
        raise ValueError(f"{store}: somebody tries something on who did not mean to")
    there = {one.person_id for one in said.shifts}
    if not set(said.served) <= set(asks) or any(
        one.person_id not in there or not isfinite(one.mistakes) or one.mistakes < 0
        for one in said.served.values()
    ):
        raise ValueError(f"{store}: somebody is served who does not ask, or by nobody who is there")
    for delivery_id, at in said.on_the_shelf.items():
        if not day.opens_at <= at < day.closes_at:
            raise ValueError(f"{store}: the box {delivery_id!r} is unpacked while it is closed")


def check_morning(
    scenario: StoreScenario,
    day: date,
    morning: Morning,
    dropped: Set[tuple[str, ...]] = frozenset(),
) -> None:
    """Refuse prices, deliveries, counts or clearings that make no sense on this day.

    dropped has the shoes that the owner dropped from the range on an evening before.
    """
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
    for variant in scenario.variants:
        # Only for what gets a new price: without one no tag can be out of date. Whoever sells a
        # shoe at less may leave its tag as it was when a new list came, so only a shoe at its full
        # price has to have the one of today. One that was dropped may keep any it has had.
        name = variant.variant_id
        if not variant.new_prices or name not in launched or name in morning.discount_bps:
            continue
        cents = variant.on_day(day).list_price_cents
        right = {cents}
        if (variant.style_id, variant.color) in dropped:
            before = (new.list_price_cents for new in variant.new_prices if new.day <= day)
            right |= {variant.list_price_cents, *before}
        if morning.price_cents[name] not in right:
            raise ValueError(
                f"{store} sells {name} for {morning.price_cents[name]} cents and names no "
                f"discount. Its list price is {cents}"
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
        if delivery.answer is not None and delivery.received:
            raise ValueError(f"{name} brings units, and the supplier says that it has none")

    share = morning.more_visits
    if type(share) not in (int, float) or not isfinite(share) or share < 0:
        raise ValueError(f"{store} cannot have {share!r} more visits. It is a share, 0 or above")

    if type(morning.hours_bps) is not int or not 0 <= morning.hours_bps <= 10_000:
        raise ValueError(f"{store} cannot pay for {morning.hours_bps!r} of its usual hours")

    if unknown := sorted(set(morning.recounts) - set(scenario.opening_units)):
        raise ValueError(f"{store} cannot count {unknown}, which it does not carry")
    if unasked := sorted(set(morning.miscounts) - set(morning.recounts)):
        raise ValueError(f"{store} counts {unasked} wrong, and nobody counts them")
    if any(type(pairs) is not int for pairs in morning.miscounts.values()):
        raise ValueError(f"{store} counts wrong by what is no whole number of pairs")
    for variant_id in morning.recounts:
        _check_heard_of(scenario, variant_id, day, f"{store}: the count of {variant_id}")
    for number, variant_id in enumerate(morning.clearings):
        name = f"{store}: {variant_id} is cleared out"
        if variant_id not in launched:
            raise ValueError(f"{name}, and it is not on sale")
        if variant_id in morning.clearings[:number]:
            raise ValueError(f"{name} twice")
    if both := sorted(set(morning.clearings) & set(morning.recounts)):
        raise ValueError(f"{store} cannot count what it clears out that morning: {both}")


def check_evening(scenario: StoreScenario, day: date, evening: Evening) -> None:
    """Refuse orders, postings, supplier plans, put-off orders or drops that make no sense."""
    store = f"{scenario.store.store_id} on {day}"
    ordered = set()
    for order in evening.orders:
        name = f"{store}: the order {order.order_id!r}"
        if order.order_id in ordered:
            raise ValueError(f"{name} is placed twice")
        ordered.add(order.order_id)
        if order.variant_id not in scenario.opening_units:
            raise ValueError(f"{name} is for {order.variant_id}, which it does not carry")
        _check_heard_of(scenario, order.variant_id, day, name)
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
    plans = {(p.order_id, p.event_id): p for p in evening.planned}
    for cut in evening.cancels:
        plan = plans.get((cut.order_id, cut.event_id))
        if plan is None or (plan.due_day, plan.received, plan.cancelled) != (cut.day, 0, cut.units):
            raise ValueError(f"{store}: the owner cancels {cut.order_id!r}, and no plan says so")
    for posting in evening.postings:
        if posting.kind not in get_args(PostingKind.__value__):
            raise ValueError(f"{store}: the books have no lines of the kind {posting.kind!r}")
    put_off = set()
    for variant_id in (*evening.deferred, *(variant_id for variant_id, _ in evening.too_small)):
        name = f"{store}: the order put off for {variant_id!r}"
        if variant_id not in scenario.opening_units:
            raise ValueError(f"{name} is for a variant it does not carry")
        _check_heard_of(scenario, variant_id, day, name)
        if variant_id in put_off:
            raise ValueError(f"{name} is put off twice")
        put_off.add(variant_id)
    in_orders = {order.variant_id for order in evening.orders}
    for variant_id, too_small in evening.too_small:
        name = f"{store}: the order put off for {variant_id!r}"
        if variant_id in in_orders:
            raise ValueError(f"{name} is too small, and it is ordered")
        if too_small not in get_args(TooSmall.__value__):
            raise ValueError(f"{name} is too small in an unknown way, {too_small!r}")
    if evening.dropped:
        _check_dropped(scenario, day, evening.dropped)


def _check_dropped(scenario: StoreScenario, day: date, dropped: Sequence[tuple[str, str]]) -> None:
    """Refuse to drop an item twice in an evening, or one that is not on sale."""
    on_sale = {
        (variant.style_id, variant.color)
        for variant in scenario.variants
        if offered_on(scenario, variant.variant_id, day)
    }
    for number, item in enumerate(dropped):
        name = f"{scenario.store.store_id} on {day}: the item {' in '.join(item)}"
        if item not in on_sale:
            raise ValueError(f"{name} is dropped, and it is not on sale")
        if item in dropped[:number]:
            raise ValueError(f"{name} is dropped twice")


def _check_heard_of(scenario: StoreScenario, variant_id: str, day: date, name: str) -> None:
    """Refuse something the owner does about an item before the store's records list it."""
    listed = scenario.listed_later.get(variant_id)
    if listed is not None and day < listed:
        raise ValueError(
            f"{name} is about {variant_id}, which the store has not heard of before {listed}"
        )


def offered_on(scenario: StoreScenario, variant_id: str, day: date) -> bool:
    """Whether a variant has launched by this day. One with no launch day always has."""
    launch = scenario.launch_day.get(variant_id)
    return launch is None or launch <= day
