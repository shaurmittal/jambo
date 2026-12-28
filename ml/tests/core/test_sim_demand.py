"""Demand made day by day: what the runtime asks for, what it refuses and what it writes.

The demand here is written by hand. The real one, made from a store's profile, is tested in
tests/integration/.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, fields, replace
from datetime import date, datetime, timedelta

import pytest
from sim_fixture import (
    DAY_ONE,
    DAY_THREE,
    DAY_TWO,
    SIZE_8,
    SIZE_9,
    FixtureStore,
    at,
    three_shoppers_want_size_8,
    two_size_store,
)

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import (
    Adjustment,
    DayDemand,
    LateEntry,
    Request,
    ReturnVisit,
    StoreScenario,
    TryOn,
)
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import TrafficDay
from jambo_ml.simulate.observations.observed import (
    ObservedAdjustment,
    ObservedLog,
    ObservedSale,
    StockSnapshot,
)
from jambo_ml.simulate.reconcile import reconcile


@dataclass
class WrittenDemand:
    """A demand source that reads its answers from a table, and remembers what it was asked."""

    by_day: Mapping[date, DayDemand]
    asked: list[tuple[date, dict[str, int]]] = field(default_factory=list)

    def requests_for(self, day: BusinessDay, discount_bps: Mapping[str, int]) -> DayDemand:
        self.asked.append((day.day, dict(discount_bps)))
        return self.by_day.get(day.day, DayDemand(visits=0))


def run(*scenarios: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=1, scenarios=scenarios, code_revision="test")


def store_with(
    generated: Sequence[Request] = (),
    *,
    day: date = DAY_ONE,
    visits: int = 9,
    injected: Sequence[Request] = (),
    days: int = 1,
    launch_day: Mapping[str, date] | None = None,
) -> StoreScenario:
    """The two-size store, with these requests coming from its demand source on one day."""
    demand = WrittenDemand({day: DayDemand(visits, tuple(generated))})
    scenario = two_size_store(requests=injected, days=days, size_8_units=2, size_9_units=2)
    return replace(scenario, demand=demand, launch_day=launch_day or {})


# --- What a demand source does to a run ---


def test_generated_requests_are_served_like_injected_ones() -> None:
    shoppers = three_shoppers_want_size_8()
    injected = run(two_size_store(requests=shoppers))
    demand = WrittenDemand({DAY_ONE: DayDemand(3, shoppers)})
    generated = run(replace(two_size_store(requests=()), demand=demand))

    assert generated.observed == injected.observed
    assert generated.hidden.outcomes == injected.hidden.outcomes
    assert generated.hidden.balances == injected.hidden.balances


def test_the_source_is_asked_once_for_every_day_in_order_with_no_discounts_yet() -> None:
    demand = WrittenDemand({})
    run(replace(two_size_store(requests=(), days=3), demand=demand))
    assert demand.asked == [(DAY_ONE, {}), (DAY_TWO, {}), (DAY_THREE, {})]


def test_generated_and_injected_requests_on_one_day_are_served_in_time_order() -> None:
    generated = (Request("g1", at(DAY_ONE, 11), SIZE_8), Request("g2", at(DAY_ONE, 13), SIZE_8))
    injected = (Request("a1", at(DAY_ONE, 12), SIZE_8), Request("a2", at(DAY_ONE, 10), SIZE_9))
    outcomes = run(store_with(generated, injected=injected)).hidden.outcomes
    assert [(o.event_id, o.sequence, o.fulfilled_variant) for o in outcomes] == [
        ("a2", 1, SIZE_9),
        ("g1", 2, SIZE_8),
        ("a1", 3, SIZE_8),
        ("g2", 4, None),
    ]


def test_the_numbering_carries_on_from_one_day_to_the_next() -> None:
    late = Request("g1", at(DAY_TWO, 11), SIZE_8)
    early = Request("a1", at(DAY_ONE, 11), SIZE_8)
    result = run(store_with([late], day=DAY_TWO, injected=[early], days=2))
    # Each day here has one request, one close and one line of traffic.
    assert [(o.event_id, o.sequence) for o in result.hidden.outcomes] == [("a1", 1), ("g1", 4)]
    assert [s.sequence for s in result.observed.sales] == [1, 4]
    assert [s.sequence for s in result.observed.snapshots] == [2, 3, 5, 6]


# --- The hidden count of shoppers ---


def test_every_day_with_a_demand_source_gets_a_line_of_traffic() -> None:
    generated = (Request("g1", at(DAY_TWO, 11), SIZE_8), Request("g2", at(DAY_TWO, 12), SIZE_8))
    # The injected request is not one of the source's visits, so it is not counted here.
    injected = (Request("a1", at(DAY_TWO, 13), SIZE_9),)
    result = run(store_with(generated, day=DAY_TWO, visits=9, injected=injected, days=2))
    assert result.hidden.traffic == (
        TrafficDay(
            run_id="run-1",
            store_id="store-0",
            event_id=f"traffic/{DAY_ONE}",
            sequence=2,
            at=at(DAY_ONE, 18),
            day=DAY_ONE,
            visits=0,
            requests=0,
        ),
        TrafficDay(
            run_id="run-1",
            store_id="store-0",
            event_id=f"traffic/{DAY_TWO}",
            sequence=7,
            at=at(DAY_TWO, 18),
            day=DAY_TWO,
            visits=9,
            requests=2,
        ),
    )


def test_a_store_without_a_demand_source_has_no_traffic() -> None:
    with_source = store_with(day=DAY_ONE)
    without = two_size_store(store=FixtureStore(store_id="store-1"))
    result = run(with_source, without)
    assert {row.store_id for row in result.hidden.traffic} == {"store-0"}
    assert result.hidden.for_store("store-0").traffic == result.hidden.traffic
    assert result.hidden.for_store("store-1").traffic == ()


def test_fewer_visits_than_requests_is_refused() -> None:
    one = Request("g1", at(DAY_ONE, 11), SIZE_8)
    with pytest.raises(ValueError, match="0 visits cannot make 1 requests"):
        DayDemand(visits=0, requests=(one,))


# --- Kinds of shoppers, and visitors who only try something on ---


def test_the_kind_of_a_shopper_is_in_the_hidden_layer_only() -> None:
    plain = (Request("g1", at(DAY_ONE, 11), SIZE_8), Request("g2", at(DAY_ONE, 12), SIZE_9))
    kinds = [replace(request, kind=k) for request, k in zip(plain, ("easy", "exact"), strict=True)]
    without, result = run(store_with(plain)), run(store_with(kinds))
    assert [(row.event_id, row.kind) for row in result.hidden.shopper_kinds] == [
        ("g1", "easy"),
        ("g2", "exact"),
    ]
    assert result.observed == without.observed
    assert replace(result.hidden, shopper_kinds=()) == without.hidden
    assert without.hidden.shopper_kinds == ()


def test_who_only_tries_something_on_takes_nothing_and_asks_for_nothing() -> None:
    tries = TryOn("g3", at(DAY_ONE, 11), SIZE_8)
    asks = Request("g1", at(DAY_ONE, 12), SIZE_8)
    without = run(store_with([asks]))
    result = run(
        replace(
            store_with(), demand=WrittenDemand({DAY_ONE: DayDemand(9, (asks,), (tries, tries))})
        )
    )
    assert result.observed == without.observed
    assert replace(result.hidden, tried_on=()) == without.hidden
    (row, _) = result.hidden.tried_on
    assert (row.visit_id, row.tried_at, row.variant_id) == ("g3", tries.at, SIZE_8)
    assert (row.day, row.at, row.event_id) == (DAY_ONE, at(DAY_ONE, 18), f"traffic/{DAY_ONE}")


@pytest.mark.parametrize(
    ("wrong", "why"),
    [
        (TryOn("g3", at(DAY_ONE, 20), SIZE_8), "while the store is closed"),
        (TryOn("g3", at(DAY_ONE, 11), "boot/black/8"), "not on offer"),
        (TryOn("g3", at(DAY_ONE, 11), SIZE_9), "not on offer"),
    ],
    ids=["in the night", "what the store never had", "before it comes in"],
)
def test_who_tries_on_what_nobody_can_try_on_is_refused(wrong: TryOn, why: str) -> None:
    scenario = store_with(launch_day={SIZE_9: DAY_TWO})
    with pytest.raises(ValueError, match=why):
        run(replace(scenario, demand=WrittenDemand({DAY_ONE: DayDemand(3, (), (wrong,))})))


def test_who_tries_on_is_one_of_the_visits() -> None:
    tries = TryOn("g3", at(DAY_ONE, 11), SIZE_8)
    with pytest.raises(ValueError, match="1 visits cannot make 0 requests and 2 who"):
        DayDemand(1, (), (tries, tries))


def test_the_wish_to_return_reaches_the_hidden_outcome_and_nothing_a_store_sees() -> None:
    keeps = Request("g1", at(DAY_ONE, 11), SIZE_8)
    returns = replace(keeps, return_after_days=12)
    kept, returned = run(store_with([keeps])), run(store_with([returns]))

    assert [o.return_after_days for o in kept.hidden.outcomes] == [None]
    assert [o.return_after_days for o in returned.hidden.outcomes] == [12]
    assert returned.observed == kept.observed


def test_nothing_about_shoppers_is_a_name_a_store_or_a_model_can_see() -> None:
    kinds = (ObservedSale, StockSnapshot, ObservedAdjustment)
    seen = {f.name for kind in kinds for f in fields(kind)} | set(FEATURE_ALLOWLIST)
    hidden = {"visits", "requests", "return_after_days", "first_choice", "alternatives"}
    hidden |= {"visit_id", "tried_at"}
    assert not seen & hidden


# --- What a run refuses ---


def refused(scenario: StoreScenario, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        run(scenario)


@pytest.mark.parametrize(
    "when",
    [at(DAY_ONE, 9, 59), at(DAY_ONE, 18), at(DAY_TWO, 11)],
    ids=["before opening", "at closing time", "during another day of the run"],
)
def test_a_generated_request_outside_its_own_days_hours_is_refused(when: datetime) -> None:
    refused(store_with([Request("g1", when, SIZE_8)], days=2), "g1.*closed")


def test_a_generated_request_needs_a_utc_time() -> None:
    refused(store_with([Request("g1", datetime(2026, 3, 2, 11), SIZE_8)]), "g1.*UTC")


def test_a_generated_request_for_an_unknown_variant_is_refused() -> None:
    noon = at(DAY_ONE, 12)
    refused(store_with([Request("g1", noon, "boot-black-13")]), "g1.*boot-black-13")
    refused(store_with([Request("g1", noon, SIZE_8, ("boot-black-13",))]), "g1.*boot-black-13")


def test_an_id_used_twice_is_refused_even_on_different_days() -> None:
    twice = [Request("g1", at(DAY_ONE, 11), SIZE_8), Request("g1", at(DAY_ONE, 12), SIZE_9)]
    refused(store_with(twice), "'g1' is used twice")

    # With empty shelves there is no sale either, so the checkout could not catch the clash.
    monday, tuesday = (Request("g1", at(day, 11), SIZE_9) for day in (DAY_ONE, DAY_TWO))
    empty = store_with([tuesday], day=DAY_TWO, injected=[monday], days=2)
    refused(replace(empty, opening_units={SIZE_8: 0, SIZE_9: 0}), "'g1' is used twice")


# --- Launch days ---


def test_a_variant_has_no_stock_rows_before_its_launch_day_and_one_a_day_after() -> None:
    result = run(store_with(days=3, launch_day={SIZE_9: DAY_TWO}))
    expected = [
        (DAY_ONE, SIZE_8),
        (DAY_TWO, SIZE_8),
        (DAY_TWO, SIZE_9),
        (DAY_THREE, SIZE_8),
        (DAY_THREE, SIZE_9),
    ]
    assert [(s.day, s.variant_id) for s in result.observed.snapshots] == expected
    assert [(b.day, b.variant_id) for b in result.hidden.balances] == expected
    # A missing row uses up no number, so the numbers do not give the launch away early.
    assert [s.sequence for s in result.observed.snapshots] == [1, 2, 3, 4, 5]


def test_a_launched_variant_with_nothing_on_the_shelf_still_has_rows() -> None:
    scenario = replace(
        store_with(days=2, launch_day={SIZE_9: DAY_TWO}), opening_units={SIZE_8: 2, SIZE_9: 0}
    )
    snapshots = run(scenario).observed.snapshots
    assert [(s.day, s.recorded_units) for s in snapshots if s.variant_id == SIZE_9] == [
        (DAY_TWO, 0)
    ]


def test_a_request_before_the_launch_day_is_refused_however_it_came_in() -> None:
    launches = {SIZE_9: DAY_TWO}
    early = Request("r1", at(DAY_ONE, 12), SIZE_9)
    as_alternative = Request("r1", at(DAY_ONE, 12), SIZE_8, alternatives=(SIZE_9,))
    for request in (early, as_alternative):
        refused(store_with([request], days=2, launch_day=launches), f"r1.*{DAY_TWO}")
        refused(store_with(injected=[request], days=2, launch_day=launches), f"r1.*{DAY_TWO}")


def test_a_request_on_the_launch_day_is_served() -> None:
    on_time = Request("r1", at(DAY_TWO, 10), SIZE_9)
    result = run(store_with([on_time], day=DAY_TWO, days=2, launch_day={SIZE_9: DAY_TWO}))
    assert [s.variant_id for s in result.observed.sales] == [SIZE_9]


def test_a_launch_day_for_a_variant_the_store_does_not_offer_is_refused() -> None:
    refused(store_with(launch_day={"boot-black-13": DAY_TWO}), "launch day.*boot-black-13")


# --- Days with nothing but the clock ---


def test_a_recount_between_two_days_is_in_the_second_days_snapshot() -> None:
    overnight = Adjustment("c1", at(DAY_ONE, 23), SIZE_8, 1, "recount")
    at_close = Adjustment("c2", at(DAY_ONE, 18), SIZE_9, 1, "recount")
    after_the_end = Adjustment("c3", at(DAY_THREE, 9), SIZE_9, 5, "recount")
    scenario = replace(store_with(days=2), adjustments=(after_the_end, overnight, at_close))
    observed = run(scenario).observed
    assert [(s.day, s.variant_id, s.recorded_units) for s in observed.snapshots] == [
        (DAY_ONE, SIZE_8, 2),
        (DAY_ONE, SIZE_9, 3),
        (DAY_TWO, SIZE_8, 3),
        (DAY_TWO, SIZE_9, 3),
    ]
    # The last one comes after the final close: it is recorded, but no snapshot shows it.
    assert [a.delta_units for a in observed.adjustments] == [1, 1, 5]


# --- Shoppers who want two things ---


def two_wishes(first: str, second: str, *, anyway: bool = False, **more: object) -> Request:
    """A shopper at eleven who wants both. more is about the second."""
    also = Request("g1/2", at(DAY_ONE, 11), second, **more)
    return Request("g1", also.at, first, second=also, second_anyway=anyway)


def units(size_8: int, size_9: int, *shoppers: Request, **changes: object) -> StoreScenario:
    scenario = two_size_store(requests=shoppers, size_8_units=size_8, size_9_units=size_9)
    return replace(scenario, **changes)


def got(result: RunResult) -> list[tuple[str, str | None]]:
    return [(row.event_id, row.fulfilled_variant) for row in result.hidden.outcomes]


def test_who_gets_the_first_thing_asks_for_the_second() -> None:
    result = run(units(1, 1, two_wishes(SIZE_8, SIZE_9)))
    assert got(result) == [("g1", SIZE_8), ("g1/2", SIZE_9)]
    first, second = result.observed.sales
    assert (first.variant_id, second.variant_id) == (SIZE_8, SIZE_9)
    # One receipt: nothing else has the same store and the same moment.
    assert first.at == second.at == at(DAY_ONE, 11)
    assert [row.sale_event_id for row in result.hidden.outcomes] == [
        first.event_id,
        second.event_id,
    ]
    assert result.hidden.unspoken_wishes == ()


def test_who_gets_something_instead_of_the_first_thing_asks_for_the_second_too() -> None:
    wants = replace(two_wishes(SIZE_8, SIZE_9), alternatives=(SIZE_9,))
    assert got(run(units(0, 2, wants))) == [("g1", SIZE_9), ("g1/2", SIZE_9)]
    # The substitute was the last one, so the second wish is asked and missed.
    assert got(run(units(0, 1, wants))) == [("g1", SIZE_9), ("g1/2", None)]


def test_who_does_not_get_the_first_thing_never_speaks_of_the_second() -> None:
    result = run(units(0, 1, two_wishes(SIZE_8, SIZE_9)))
    assert got(result) == [("g1", None)]
    assert result.observed.sales == ()
    (wish,) = result.hidden.unspoken_wishes
    assert (wish.event_id, wish.at) == ("g1/2", at(DAY_ONE, 11))
    assert (wish.first_choice, wish.alternatives) == (SIZE_9, ())


def test_a_second_wish_that_stands_by_itself_is_asked_anyway() -> None:
    result = run(units(0, 1, two_wishes(SIZE_8, SIZE_9, anyway=True)))
    assert got(result) == [("g1", None), ("g1/2", SIZE_9)]
    assert result.hidden.unspoken_wishes == ()


def test_two_of_the_same_take_two_units() -> None:
    assert got(run(units(2, 0, two_wishes(SIZE_8, SIZE_8)))) == [("g1", SIZE_8), ("g1/2", SIZE_8)]
    assert got(run(units(1, 0, two_wishes(SIZE_8, SIZE_8)))) == [("g1", SIZE_8), ("g1/2", None)]


def test_a_store_sees_no_difference_between_a_wish_missed_and_one_never_spoken() -> None:
    nobody = run(units(0, 0, Request("g1", at(DAY_ONE, 11), SIZE_8)))
    unspoken = run(units(0, 0, two_wishes(SIZE_8, SIZE_9)))
    missed = run(units(0, 0, two_wishes(SIZE_8, SIZE_9, anyway=True)))
    assert nobody.observed == unspoken.observed == missed.observed


@pytest.mark.parametrize("late", [False, True], ids=["in time", "keyed in late"])
def test_a_second_wish_met_alone_looks_like_any_other_sale(late: bool) -> None:
    """Or it would say that this shopper had asked for something else and did not get it."""

    def seen(shopper: Request, name: str) -> ObservedLog:
        back = {name: ReturnVisit(timedelta(hours=1), True, "unworn")}
        slow = {shopper.request_id: LateEntry(timedelta(minutes=30), "connection down")}
        entries = slow if late else {}
        scenario = units(0, 1, shopper, days=3, return_visits=back, late_entries=entries)
        return run(scenario).observed

    both = two_wishes(SIZE_8, SIZE_9, anyway=True, return_after_days=1)
    alone = seen(Request("g1", both.at, SIZE_9, return_after_days=1), "g1")
    assert len(alone.sales) == len(alone.returns) == 1
    assert seen(both, "g1/2") == alone


def test_one_of_the_two_can_be_brought_back() -> None:
    shopper = two_wishes(SIZE_8, SIZE_9, return_after_days=1)
    back = {"g1/2": ReturnVisit(timedelta(hours=1), True, "unworn")}
    result = run(units(1, 1, shopper, days=2, return_visits=back))
    (returned,) = result.observed.returns
    assert returned.variant_id == SIZE_9
    assert returned.sale_id == result.observed.sales[1].event_id
    assert reconcile(result.observed, result.hidden, opening_units={SIZE_8: 1, SIZE_9: 1}) == ()


def test_a_receipt_reaches_the_records_late_as_a_whole() -> None:
    late = {"g1": LateEntry(timedelta(minutes=30), "connection down")}
    result = run(units(1, 1, two_wishes(SIZE_8, SIZE_9), days=2, late_entries=late))
    assert [(row.at, row.available_at) for row in result.observed.sales] == [
        (at(DAY_ONE, 11), at(DAY_TWO, 10, 30))
    ] * 2
    assert reconcile(result.observed, result.hidden, opening_units={SIZE_8: 1, SIZE_9: 1}) == ()


def test_who_brings_one_thing_back_early_has_the_whole_receipt_keyed_in() -> None:
    late = {"g1": LateEntry(timedelta(minutes=30), "connection down")}
    back = {"g1/2": ReturnVisit(timedelta(minutes=5), True, "unworn")}
    shopper = two_wishes(SIZE_8, SIZE_9, return_after_days=1)
    result = run(units(1, 1, shopper, days=2, late_entries=late, return_visits=back))
    assert [row.available_at for row in result.observed.sales] == [at(DAY_TWO, 10, 5)] * 2
    assert len(result.observed.returns) == 1
    assert reconcile(result.observed, result.hidden, opening_units={SIZE_8: 1, SIZE_9: 1}) == ()


@dataclass
class Listener:
    """A memory that keeps nobody at home and writes down what it is told."""

    told: list[dict[str, int]] = field(default_factory=list)

    def fresh(self) -> "Listener":
        return self

    def who_comes(self, day: BusinessDay, demand: DayDemand) -> DayDemand:
        return demand

    def after_close(self, **counts: int) -> None:
        self.told.append(counts)


@pytest.mark.parametrize(
    ("size_8", "size_9", "anyway", "disappointed"),
    [(1, 1, False, 0), (1, 0, False, 0), (0, 1, False, 1), (0, 1, True, 0), (0, 0, True, 1)],
    ids=["both", "the first", "nothing", "only the second", "neither"],
)
def test_the_memory_counts_people_and_not_wishes(
    size_8: int, size_9: int, anyway: bool, disappointed: int
) -> None:
    listener = Listener()
    shopper = two_wishes(SIZE_8, SIZE_9, anyway=anyway)
    scenario = units(size_8, size_9, demand=WrittenDemand({DAY_ONE: DayDemand(5, (shopper,))}))
    result = run(replace(scenario, memory=listener))
    assert listener.told == [{"asked": 1, "disappointed": disappointed, "stayed_away": 0}]
    (traffic,) = result.hidden.traffic
    assert (traffic.visits, traffic.requests) == (5, 1)


def test_a_second_wish_that_could_not_be_is_refused() -> None:
    good = two_wishes(SIZE_8, SIZE_9)
    refused(units(1, 1, two_wishes(SIZE_8, "boot-black-13")), "g1/2.*boot-black-13")
    later = replace(good.second, at=at(DAY_ONE, 12))
    refused(units(1, 1, replace(good, second=later)), "g1.*another moment")
    third = replace(good.second, second=Request("g1/3", good.at, SIZE_8))
    refused(units(1, 1, replace(good, second=third)), "g1.*with a third")
    alone = replace(good, second=None, second_anyway=True)
    refused(units(1, 1, alone), "g1.*no second wish")
    refused(units(1, 1, good, replace(good.second, request_id="g1/2")), "g1/2.*twice")
