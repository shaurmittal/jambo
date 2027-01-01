"""The owner's side of a run: what a back office can see, and what the runtime does with it.

The back offices here are written by hand, so each test shows one rule by itself. The real one,
made from simulate/world/, is tested in tests/integration/.
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, fields, replace
from datetime import date, timedelta

import pytest
from sim_fixture import (
    DAY_ONE,
    DAY_THREE,
    DAY_TWO,
    SIZE_8,
    SIZE_9,
    FixtureStore,
    at,
    two_size_store,
)

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import (
    Adjustment,
    BookPosting,
    Cleared,
    CrowdLoss,
    DayDemand,
    Delivery,
    Evening,
    FloorDay,
    LateEntry,
    Loss,
    Morning,
    NewFace,
    NewPrice,
    NoneToSend,
    OnShift,
    OwnerCancels,
    PatientDemand,
    PlacedOrder,
    PlannedDelivery,
    Request,
    ReturnVisit,
    Service,
    StoreScenario,
    SupplierEnds,
    TimeSpent,
    TryOn,
    Unserved,
    VariantInfo,
    Visible,
    WallDemand,
    WantsMore,
)
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.observations.hidden import (
    AdjustmentCause,
    Clearance,
    DeferredOrder,
    DeliveryPlan,
    HiddenLog,
    OpeningBalance,
    OrderTooSmall,
    OwnerCancellation,
    RangeDrop,
)
from jambo_ml.simulate.observations.observed import (
    CashBalance,
    ObservedAdjustment,
    ObservedAnswer,
    ObservedLog,
    ObservedOrder,
    ObservedPosting,
    ObservedReceipt,
    OpeningStock,
    PriceChange,
)
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world.adviser import Advice
from jambo_ml.simulate.world.brand_deals import Asked
from jambo_ml.simulate.world.markdown_coin import Toss
from jambo_ml.simulate.world.supplier_offers import Offered

LIST_PRICE = 12000
LIST_PRICES = {SIZE_8: LIST_PRICE, SIZE_9: LIST_PRICE}
NEW_OBSERVED = {"receipts", "purchase_orders", "price_changes", "postings", "cash", "opening_stock"}
NEW_HIDDEN = {"delivery_plans", "deferred_orders", "opening_balances"}
# Tables only filled when something goes wrong. See test_sim_troubles.py.
TROUBLES = {"returns", "return_reasons", "losses", "receipt_errors", "late_entries"}


def normal_morning(**changes: object) -> Morning:
    """Nothing arrives, nothing is counted and everything is at its list price."""
    return replace(Morning(price_cents=LIST_PRICES), **changes)


QUIET_EVENING = Evening(cash_cents=0, payable_cents=0)


@dataclass
class WrittenOffice:
    """A back office that reads its answers from a table.

    look is called with every view it is given, for tests about what an owner can see.
    """

    mornings: Mapping[date, Morning] = field(default_factory=dict)
    evenings: Mapping[date, Evening] = field(default_factory=dict)
    look: Callable[[str, BusinessDay, Visible], None] | None = None
    calls: list[tuple[str, date]] = field(default_factory=list)

    def fresh(self) -> "WrittenOffice":
        return self

    def morning(self, day: BusinessDay, visible: Visible) -> Morning:
        self._note("morning", day, visible)
        return self.mornings.get(day.day, normal_morning())

    def evening(self, day: BusinessDay, visible: Visible) -> Evening:
        self._note("evening", day, visible)
        return self.evenings.get(day.day, QUIET_EVENING)

    def _note(self, name: str, day: BusinessDay, visible: Visible) -> None:
        self.calls.append((name, day.day))
        if self.look is not None:
            self.look(name, day, visible)


def run(*scenarios: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=1, scenarios=scenarios, code_revision="test")


def store_with(
    office: WrittenOffice,
    *,
    size_8_units: int = 1,
    size_9_units: int = 1,
    days: int = 1,
    requests: Sequence[Request] = (),
    adjustments: Sequence[Adjustment] = (),
) -> StoreScenario:
    scenario = two_size_store(
        size_8_units=size_8_units,
        size_9_units=size_9_units,
        days=days,
        requests=requests,
        adjustments=adjustments,
    )
    return replace(scenario, back_office=office)


def boxes_of_8(received: int, cancelled: int = 0, number: int = 1) -> Delivery:
    return Delivery(
        event_id=f"po-{number}/final",
        order_id=f"po-{number}",
        variant_id=SIZE_8,
        received=received,
        cancelled=cancelled,
    )


def recorded(result: RunResult) -> dict[tuple[date, str], int]:
    return {(s.day, s.variant_id): s.recorded_units for s in result.observed.snapshots}


def on_the_shelf(result: RunResult) -> dict[tuple[date, str], int]:
    return {(b.day, b.variant_id): b.physical_units for b in result.hidden.balances}


# --- Deliveries ---


def test_a_delivery_raises_the_shelf_and_the_record_by_what_arrived() -> None:
    office = WrittenOffice({DAY_TWO: normal_morning(deliveries=(boxes_of_8(5, cancelled=2),))})
    result = run(store_with(office, days=3))
    expected = {
        (DAY_ONE, SIZE_8): 1,
        (DAY_TWO, SIZE_8): 6,
        (DAY_THREE, SIZE_8): 6,
        (DAY_ONE, SIZE_9): 1,
        (DAY_TWO, SIZE_9): 1,
        (DAY_THREE, SIZE_9): 1,
    }
    assert on_the_shelf(result) == expected
    assert recorded(result) == expected


def test_a_delivery_is_one_observed_row_at_the_opening_instant() -> None:
    office = WrittenOffice({DAY_TWO: normal_morning(deliveries=(boxes_of_8(5, cancelled=2),))})
    result = run(store_with(office, days=2))
    opening = at(DAY_TWO, 10)
    assert result.observed.receipts == (
        ObservedReceipt(
            run_id="run-1",
            store_id="store-0",
            event_id="obs-000004",  # after two snapshots and one line of cash
            sequence=4,
            at=opening,
            available_at=opening,
            day=DAY_TWO,
            delivery_id="po-1/final",
            order_id="po-1",
            variant_id=SIZE_8,
            received_units=5,
            cancelled_units=2,
        ),
    )


def test_a_delivery_is_on_the_shelf_for_the_first_shopper_of_the_day() -> None:
    office = WrittenOffice({DAY_ONE: normal_morning(deliveries=(boxes_of_8(1),))})
    first = Request("r1", at(DAY_ONE, 10), SIZE_8)
    result = run(store_with(office, size_8_units=0, requests=[first]))
    assert [o.fulfilled_variant for o in result.hidden.outcomes] == [SIZE_8]


def test_the_same_delivery_twice_is_refused_on_one_day_and_on_two() -> None:
    same_day = {DAY_ONE: normal_morning(deliveries=(boxes_of_8(5), boxes_of_8(5)))}
    next_day = {day: normal_morning(deliveries=(boxes_of_8(5),)) for day in (DAY_ONE, DAY_TWO)}
    for mornings in (same_day, next_day):
        with pytest.raises(ValueError, match="'po-1/final' is used twice"):
            run(store_with(WrittenOffice(mornings), days=2))


@pytest.mark.parametrize(
    ("delivery", "message"),
    [
        (replace(boxes_of_8(5), variant_id="boot-black-13"), "boot-black-13"),
        (boxes_of_8(-1, cancelled=3), "po-1/final"),
        (boxes_of_8(3, cancelled=-1), "po-1/final"),
        (boxes_of_8(0), "po-1/final"),
    ],
    ids=["a variant not carried", "below zero arrived", "below zero cancelled", "nothing at all"],
)
def test_an_impossible_delivery_is_refused(delivery: Delivery, message: str) -> None:
    office = WrittenOffice({DAY_ONE: normal_morning(deliveries=(delivery,))})
    with pytest.raises(ValueError, match=message):
        run(store_with(office))


# --- A supplier that says it has none ---


def called_off(more_from: date | None) -> Delivery:
    return Delivery(
        "po-2/final", "po-2", SIZE_9, received=0, cancelled=6, answer=NoneToSend(more_from)
    )


@pytest.mark.parametrize("more_from", [DAY_THREE, None], ids=["for a while", "for good"])
def test_what_a_supplier_says_is_one_observed_row_with_the_number_of_the_cancellation(
    more_from: date | None,
) -> None:
    office = WrittenOffice({DAY_TWO: normal_morning(deliveries=(called_off(more_from),))})
    result = run(store_with(office, days=3))
    opening = at(DAY_TWO, 10)
    common = {
        **{"run_id": "run-1", "store_id": "store-0", "event_id": "obs-000004", "sequence": 4},
        **{"at": opening, "available_at": opening, "day": DAY_TWO},
        **{"order_id": "po-2", "variant_id": SIZE_9},
    }
    assert result.observed.supplier_answers == (ObservedAnswer(**common, more_from_day=more_from),)
    assert result.observed.receipts == (
        ObservedReceipt(**common, delivery_id="po-2/final", received_units=0, cancelled_units=6),
    )
    # Without that row every table is what it is for an order that is cancelled and nobody says why.
    silent = replace(called_off(more_from), answer=None)
    other = run(store_with(WrittenOffice({DAY_TWO: normal_morning(deliveries=(silent,))}), days=3))
    assert replace(result.observed, supplier_answers=()) == other.observed
    assert result.hidden == other.hidden


def test_the_owner_reads_the_answer_on_the_evening_of_that_day_and_not_before() -> None:
    heard = {}

    def look(name: str, day: BusinessDay, visible: Visible) -> None:
        heard[name, day.day] = [row.more_from_day for row in visible.answers_on(DAY_TWO)]

    mornings = {DAY_TWO: normal_morning(deliveries=(called_off(DAY_THREE),))}
    run(store_with(WrittenOffice(mornings, look=look), days=2))
    assert heard == {
        ("morning", DAY_ONE): [],
        ("evening", DAY_ONE): [],
        ("morning", DAY_TWO): [],
        ("evening", DAY_TWO): [DAY_THREE],
    }


def test_a_supplier_that_has_none_cannot_send_some() -> None:
    wrong = replace(called_off(None), received=1)
    office = WrittenOffice({DAY_ONE: normal_morning(deliveries=(wrong,))})
    with pytest.raises(ValueError, match="'po-2/final'.*says that it has none"):
        run(store_with(office))


# --- Leftovers that leave the store ---


def cleared(*variants: str) -> Morning:
    return normal_morning(clearings=variants)


def test_leftovers_leave_the_shelf_and_the_record_before_the_first_shopper() -> None:
    first = Request("r1", at(DAY_TWO, 11), SIZE_8)
    office = WrittenOffice({DAY_TWO: cleared(SIZE_8)})
    result = run(store_with(office, size_8_units=3, days=3, requests=[first]))
    left = {DAY_ONE: 3, DAY_TWO: 0, DAY_THREE: 0}
    assert on_the_shelf(result) == recorded(result)
    assert {day: recorded(result)[day, SIZE_8] for day in left} == left
    assert {day: recorded(result)[day, SIZE_9] for day in left} == dict.fromkeys(left, 1)
    assert [o.fulfilled_variant for o in result.hidden.outcomes] == [None]
    assert result.observed.sales == ()
    assert reconcile(result.observed, result.hidden, opening_units={SIZE_8: 3, SIZE_9: 1}) == ()


def test_the_records_show_a_change_and_the_hidden_layer_says_what_it_was() -> None:
    office = WrittenOffice({DAY_TWO: cleared(SIZE_8)})
    # The record says 3 and one was stolen, so two leave. The record goes to 0 all the same.
    scenario = store_with(office, size_8_units=3, days=2)
    result = run(replace(scenario, losses=(Loss("loss-1", at(DAY_ONE, 12), SIZE_8, 1, "theft"),)))
    opening = at(DAY_TWO, 10)
    (seen,) = result.observed.adjustments
    assert seen == ObservedAdjustment(
        run_id="run-1",
        store_id="store-0",
        event_id=seen.event_id,
        sequence=seen.sequence,
        at=opening,
        available_at=opening,
        day=DAY_TWO,
        variant_id=SIZE_8,
        delta_units=-3,
    )
    key = f"clearing/{DAY_TWO}/{SIZE_8}"
    (cause,) = result.hidden.adjustment_causes
    (row,) = result.hidden.clearances
    common = {
        **{"run_id": "run-1", "store_id": "store-0", "event_id": key, "sequence": row.sequence},
        **{"at": opening, "variant_id": SIZE_8, "observed_event_id": seen.event_id},
    }
    assert cause == AdjustmentCause(**common, cause="cleared")
    assert row == Clearance(**common, day=DAY_TWO, units=2)
    assert reconcile(result.observed, result.hidden, opening_units={SIZE_8: 3, SIZE_9: 1}) == ()


def test_the_owner_hears_how_many_left_and_nothing_of_an_empty_shelf() -> None:
    heard = {}

    def look(name: str, day: BusinessDay, visible: Visible) -> None:
        heard[name, day.day] = visible.cleared_on(DAY_TWO)

    office = WrittenOffice({DAY_TWO: cleared(SIZE_8, SIZE_9)}, look=look)
    result = run(store_with(office, size_8_units=2, size_9_units=0, days=2))
    assert heard == {
        ("morning", DAY_ONE): (),
        ("evening", DAY_ONE): (),
        ("morning", DAY_TWO): (),
        ("evening", DAY_TWO): (Cleared(SIZE_8, 2),),
    }
    # Of a size that was not there and not on the record nothing is written at all.
    assert [row.variant_id for row in result.hidden.clearances] == [SIZE_8]
    assert [row.variant_id for row in result.observed.adjustments] == [SIZE_8]


def test_a_box_of_the_same_morning_leaves_with_the_rest() -> None:
    morning = normal_morning(deliveries=(boxes_of_8(5),), clearings=(SIZE_8,))
    result = run(store_with(WrittenOffice({DAY_TWO: morning}), size_8_units=2, days=2))
    assert [row.units for row in result.hidden.clearances] == [7]


@pytest.mark.parametrize(
    ("morning", "message"),
    [
        (cleared("boot-black-13"), "boot-black-13"),
        (cleared(SIZE_8, SIZE_8), "twice"),
        (normal_morning(clearings=(SIZE_8,), recounts=(SIZE_8,)), "count.*boot-black-8"),
    ],
    ids=["a variant not carried", "twice", "cleared and counted"],
)
def test_an_impossible_clearing_is_refused(morning: Morning, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        run(store_with(WrittenOffice({DAY_ONE: morning})))


def test_what_is_not_on_sale_yet_cannot_be_cleared() -> None:
    morning = Morning(price_cents={SIZE_8: LIST_PRICE}, clearings=(SIZE_9,))
    scenario = store_with(WrittenOffice({DAY_ONE: morning}))
    with pytest.raises(ValueError, match="boot-black-9.*not on sale"):
        run(replace(scenario, launch_day={SIZE_9: DAY_TWO}))


# --- Prices ---


def test_the_till_charges_the_days_price_and_notes_the_discount() -> None:
    sale_day = normal_morning(
        price_cents={SIZE_8: 9000, SIZE_9: LIST_PRICE}, discount_bps={SIZE_8: 2500}
    )
    requests = [
        Request("r1", at(DAY_ONE, 11), SIZE_8),
        Request("r2", at(DAY_TWO, 11), SIZE_8),
        Request("r3", at(DAY_TWO, 12), SIZE_9),
        Request("r4", at(DAY_THREE, 11), SIZE_8),
    ]
    office = WrittenOffice({DAY_TWO: sale_day})
    result = run(store_with(office, size_8_units=5, days=3, requests=requests))
    assert [(s.variant_id, s.paid_cents, s.discount_bps) for s in result.observed.sales] == [
        (SIZE_8, 12000, 0),
        (SIZE_8, 9000, 2500),
        (SIZE_9, 12000, 0),
        (SIZE_8, 12000, 0),
    ]


def test_a_shopper_who_takes_another_size_pays_that_sizes_price() -> None:
    sale_day = normal_morning(
        price_cents={SIZE_8: 9000, SIZE_9: 10800}, discount_bps={SIZE_8: 2500, SIZE_9: 1000}
    )
    request = Request("r1", at(DAY_ONE, 11), SIZE_8, alternatives=(SIZE_9,))
    office = WrittenOffice({DAY_ONE: sale_day})
    (sale,) = run(store_with(office, size_8_units=0, requests=[request])).observed.sales
    assert (sale.variant_id, sale.paid_cents, sale.discount_bps) == (SIZE_9, 10800, 1000)


@dataclass
class AskedDemand:
    """A demand source that only remembers which discounts it was told about."""

    asked: list[tuple[date, dict[str, int]]] = field(default_factory=list)

    def requests_for(self, day: BusinessDay, discount_bps: Mapping[str, int]) -> DayDemand:
        self.asked.append((day.day, dict(discount_bps)))
        return DayDemand(visits=0)


def test_the_demand_source_is_handed_the_discounts_of_that_day() -> None:
    sale_day = normal_morning(
        price_cents={SIZE_8: 9000, SIZE_9: LIST_PRICE}, discount_bps={SIZE_8: 2500}
    )
    demand = AskedDemand()
    run(replace(store_with(WrittenOffice({DAY_TWO: sale_day}), days=3), demand=demand))
    assert demand.asked == [(DAY_ONE, {}), (DAY_TWO, {SIZE_8: 2500}), (DAY_THREE, {})]


def test_a_price_change_is_written_only_on_a_day_the_price_moves() -> None:
    cheap = normal_morning(
        price_cents={SIZE_8: 9000, SIZE_9: LIST_PRICE}, discount_bps={SIZE_8: 2500}
    )
    day_four = date(2026, 3, 5)
    result = run(store_with(WrittenOffice({DAY_TWO: cheap, DAY_THREE: cheap}), days=4))
    assert result.observed.price_changes == (
        PriceChange(
            run_id="run-1",
            store_id="store-0",
            event_id="obs-000004",
            sequence=4,
            at=at(DAY_TWO, 10),
            available_at=at(DAY_TWO, 10),
            day=DAY_TWO,
            variant_id=SIZE_8,
            price_cents=9000,
            discount_bps=2500,
        ),
        replace(
            result.observed.price_changes[1],
            at=at(day_four, 10),
            day=day_four,
            variant_id=SIZE_8,
            price_cents=LIST_PRICE,
            discount_bps=0,
        ),
    )


def test_the_first_day_on_sale_is_compared_with_the_list_price() -> None:
    # Size 9 launches on day two, already discounted. Size 8 is discounted from the start.
    cheap_8 = Morning(price_cents={SIZE_8: 9000}, discount_bps={SIZE_8: 2500})
    both = Morning(
        price_cents={SIZE_8: 9000, SIZE_9: 9000}, discount_bps={SIZE_8: 2500, SIZE_9: 2500}
    )
    scenario = store_with(WrittenOffice({DAY_ONE: cheap_8, DAY_TWO: both}), days=2)
    result = run(replace(scenario, launch_day={SIZE_9: DAY_TWO}))
    assert [(p.day, p.variant_id, p.price_cents) for p in result.observed.price_changes] == [
        (DAY_ONE, SIZE_8, 9000),
        (DAY_TWO, SIZE_9, 9000),
    ]


@pytest.mark.parametrize(
    ("morning", "message"),
    [
        (Morning(price_cents={SIZE_8: LIST_PRICE}), "price.*boot-black-9"),
        (Morning(price_cents={**LIST_PRICES, "boot-black-13": 1}), "price.*boot-black-13"),
        (Morning(price_cents={**LIST_PRICES, SIZE_8: 0}), "price.*boot-black-8"),
        (normal_morning(discount_bps={"boot-black-13": 2500}), "discount.*boot-black-13"),
        (normal_morning(discount_bps={SIZE_8: 0}), "discount.*boot-black-8"),
        (normal_morning(discount_bps={SIZE_8: 10000}), "discount.*boot-black-8"),
    ],
    ids=["no price", "a price too many", "free", "unknown discount", "no discount", "100% off"],
)
def test_a_morning_with_impossible_prices_is_refused(morning: Morning, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        run(store_with(WrittenOffice({DAY_ONE: morning})))


def test_a_variant_that_has_not_launched_needs_no_price() -> None:
    office = WrittenOffice({DAY_ONE: Morning(price_cents={SIZE_8: LIST_PRICE})})
    scenario = replace(store_with(office, days=2), launch_day={SIZE_9: DAY_TWO})
    assert run(scenario).observed.price_changes == ()


# --- Counting the shelf ---


def test_a_recount_sets_the_record_to_the_shelf_and_creates_no_units() -> None:
    wrong = Adjustment("typo", at(DAY_ONE, 12), SIZE_8, 4, "typed 5 instead of 1")
    office = WrittenOffice({DAY_TWO: normal_morning(recounts=(SIZE_8,))})
    result = run(store_with(office, days=2, adjustments=[wrong]))

    assert (recorded(result)[DAY_ONE, SIZE_8], recorded(result)[DAY_TWO, SIZE_8]) == (5, 1)
    assert on_the_shelf(result)[DAY_ONE, SIZE_8] == on_the_shelf(result)[DAY_TWO, SIZE_8] == 1

    counted = result.observed.adjustments[1]
    assert (counted.day, counted.at) == (DAY_TWO, at(DAY_TWO, 10))
    assert (counted.variant_id, counted.delta_units) == (SIZE_8, -4)
    cause = result.hidden.adjustment_causes[1]
    assert (cause.cause, cause.observed_event_id) == ("recount", counted.event_id)


def test_a_recount_that_finds_nothing_wrong_is_still_written_down() -> None:
    office = WrittenOffice({DAY_ONE: normal_morning(recounts=(SIZE_9,))})
    result = run(store_with(office))
    assert [(a.variant_id, a.delta_units) for a in result.observed.adjustments] == [(SIZE_9, 0)]
    assert [c.cause for c in result.hidden.adjustment_causes] == ["recount"]


def test_a_recount_counts_the_delivery_that_came_the_same_morning() -> None:
    wrong = Adjustment("typo", at(DAY_ONE, 12), SIZE_8, -1, "typed 0 instead of 1")
    morning = normal_morning(deliveries=(boxes_of_8(3),), recounts=(SIZE_8,))
    result = run(store_with(WrittenOffice({DAY_TWO: morning}), days=2, adjustments=[wrong]))
    assert recorded(result)[DAY_TWO, SIZE_8] == on_the_shelf(result)[DAY_TWO, SIZE_8] == 4
    assert [a.delta_units for a in result.observed.adjustments] == [-1, 1]


def test_a_recount_of_something_the_store_does_not_carry_is_refused() -> None:
    office = WrittenOffice({DAY_ONE: normal_morning(recounts=("boot-black-13",))})
    with pytest.raises(ValueError, match="count.*boot-black-13"):
        run(store_with(office))


# --- What the owner can see ---


def test_the_owner_sees_the_record_even_when_the_shelf_says_otherwise() -> None:
    seen = {}

    def look(name: str, day: BusinessDay, visible: Visible) -> None:
        seen[name, day.day] = visible.recorded_units(SIZE_8)

    wrong = Adjustment("typo", at(DAY_ONE, 12), SIZE_8, 4, "typed 5 instead of 1")
    overnight = Adjustment("late", at(DAY_ONE, 23), SIZE_8, 2, "typed after closing")
    office = WrittenOffice(look=look)
    result = run(store_with(office, days=2, adjustments=[wrong, overnight]))
    assert seen == {
        ("morning", DAY_ONE): 1,
        ("evening", DAY_ONE): 5,
        ("morning", DAY_TWO): 7,  # a change made overnight is in the system by morning
        ("evening", DAY_TWO): 7,
    }
    assert set(on_the_shelf(result).values()) == {1}


def test_the_owner_sees_the_sales_so_far_and_nothing_about_who_left_empty_handed() -> None:
    seen: dict[tuple[str, date], tuple[object, ...]] = {}

    def look(name: str, day: BusinessDay, visible: Visible) -> None:
        seen[name, day.day] = (
            visible.units_sold(SIZE_8, DAY_ONE, day.day),
            visible.units_sold(SIZE_8, DAY_TWO, DAY_THREE),
            visible.last_sale_day(SIZE_8),
            visible.last_sale_day(SIZE_9),
            [(sale.variant_id, sale.paid_cents) for sale in visible.sales_on(day.day)],
        )

    requests = [
        Request("r1", at(DAY_ONE, 11), SIZE_8),
        Request("r2", at(DAY_ONE, 12), SIZE_8),
        Request("r3", at(DAY_TWO, 11), SIZE_8),
        Request("r4", at(DAY_TWO, 12), SIZE_8),  # the shelf is empty by now
    ]
    run(store_with(WrittenOffice(look=look), size_8_units=3, days=3, requests=requests))
    one_sale = (SIZE_8, LIST_PRICE)
    assert seen == {
        ("morning", DAY_ONE): (0, 0, None, None, []),
        ("evening", DAY_ONE): (2, 0, DAY_ONE, None, [one_sale, one_sale]),
        ("morning", DAY_TWO): (2, 0, DAY_ONE, None, []),
        ("evening", DAY_TWO): (3, 1, DAY_TWO, None, [one_sale]),
        ("morning", DAY_THREE): (3, 1, DAY_TWO, None, []),
        ("evening", DAY_THREE): (3, 1, DAY_TWO, None, []),
    }


def found_empty(scenario: StoreScenario, days: int) -> dict[tuple[str, date], frozenset[str]]:
    """What the owner hears each morning and evening of empty shelves that the record denies."""
    heard: dict[tuple[str, date], frozenset[str]] = {}

    def look(name: str, day: BusinessDay, visible: Visible) -> None:
        heard[name, day.day] = visible.found_empty_on(day.day)

    run(replace(scenario, back_office=WrittenOffice(look=look), days=days))
    return {when: names for when, names in heard.items() if names}


def test_the_owner_hears_of_an_empty_shelf_only_when_somebody_asked_and_the_record_had_some() -> (
    None
):
    """Somebody of the shop stood there and saw it. Nothing else about the shelf is ever said."""
    stolen = (Loss("loss-1", at(DAY_ONE, 12), SIZE_8, 1, "theft"),)
    asks = Request("r1", at(DAY_TWO, 11), SIZE_8, (SIZE_9,))
    scenario = store_with(WrittenOffice(), days=3, requests=[asks])
    # It was gone on day one, and nobody knew until somebody asked. In the evening they do.
    assert found_empty(replace(scenario, losses=stolen), 3) == {
        ("evening", DAY_TWO): frozenset({SIZE_8})
    }
    # Nobody asked for it.
    assert found_empty(replace(scenario, losses=stolen, requests=()), 3) == {}
    # It was there.
    assert found_empty(scenario, 3) == {}
    # It was gone, and the record said so.
    none_left = store_with(WrittenOffice(), size_8_units=0, days=3, requests=[asks])
    assert found_empty(none_left, 3) == {}


def test_what_a_shopper_would_have_taken_after_what_they_got_is_not_asked_for() -> None:
    both = tuple(Loss(f"loss-{v}", at(DAY_ONE, 12), v, 1, "theft") for v in (SIZE_8, SIZE_9))
    scenario = store_with(WrittenOffice(), days=2)
    asks = Request("r1", at(DAY_TWO, 11), SIZE_9, (SIZE_8,))
    only_8 = replace(scenario, losses=both[:1], requests=(asks,))
    # They got the first thing they asked for, so nobody went to look for the other.
    assert found_empty(only_8, 2) == {}
    # And who gets nothing at all asked for both.
    assert found_empty(replace(scenario, losses=both, requests=(asks,)), 2) == {
        ("evening", DAY_TWO): frozenset({SIZE_8, SIZE_9})
    }


def test_a_pair_that_is_not_keyed_in_yet_is_still_on_the_record_when_the_next_one_asks() -> None:
    """The staff see the same thing as after a theft: the till says one, and there is none."""
    asks = [Request(f"r{n}", at(DAY_ONE, 11 + n), SIZE_8) for n in range(2)]
    scenario = store_with(WrittenOffice(), days=2, requests=asks)
    assert found_empty(scenario, 2) == {}
    late = replace(scenario, late_entries={"r0": LateEntry(timedelta(minutes=5), "busy")})
    assert found_empty(late, 2) == {("evening", DAY_ONE): frozenset({SIZE_8})}


def test_the_view_offers_eleven_questions_and_no_way_to_the_shelf() -> None:
    views: list[Visible] = []
    run(store_with(WrittenOffice(look=lambda name, day, visible: views.append(visible))))
    for view in views:
        public = {name for name in dir(view) if not name.startswith("_")}
        assert public == {
            *("recorded_units", "units_sold", "last_sale_day", "sales_on", "returns_on"),
            *("sales_entered_since", "receipts_on", "cleared_on", "answers_on", "found_empty_on"),
            "heard_on",
            "shifts_on",
        }
        with pytest.raises(KeyError, match="boot-black-13"):
            view.recorded_units("boot-black-13")


def test_a_delivery_is_shown_with_the_units_someone_typed_in() -> None:
    """Three came and five were typed in. The owner is told five, from that evening on."""
    delivery = Delivery("po-7/final", "po-7", SIZE_8, received=3, cancelled=0)
    seen: list[tuple[str, date, list[int]]] = []

    def look(name: str, day: BusinessDay, visible: Visible) -> None:
        booked_in = visible.receipts_on(DAY_ONE)
        seen.append((name, day.day, [row.received_units for row in booked_in]))
        assert {type(row) for row in booked_in} <= {ObservedReceipt}

    office = WrittenOffice(look=look, mornings={DAY_ONE: normal_morning(deliveries=(delivery,))})
    run(replace(store_with(office, days=2), typed_units={"po-7/final": 5}))
    assert seen == [
        ("morning", DAY_ONE, []),
        ("evening", DAY_ONE, [5]),
        ("morning", DAY_TWO, [5]),
        ("evening", DAY_TWO, [5]),
    ]


def test_the_back_office_is_asked_twice_a_day_in_order() -> None:
    office = WrittenOffice()
    run(store_with(office, days=2))
    assert office.calls == [
        ("morning", DAY_ONE),
        ("evening", DAY_ONE),
        ("morning", DAY_TWO),
        ("evening", DAY_TWO),
    ]


# --- What the owner does in the evening ---

ORDER = PlacedOrder(
    order_id="po-7",
    variant_id=SIZE_8,
    supplier_id="supplier-1",
    units=12,
    unit_cost_cents=5000,
    placed_day=DAY_ONE,
    promised_day=DAY_TWO,
)
PLAN = PlannedDelivery(
    order_id="po-7", event_id="po-7/final", due_day=DAY_THREE, received=10, cancelled=2
)
BUSY_EVENING = Evening(
    cash_cents=70000,
    payable_cents=60000,
    orders=(ORDER,),
    postings=(
        BookPosting("invoice", "supplier-1/receipt/po-3", 60000, due_day=DAY_THREE),
        BookPosting("sale", "obs-000001", 12000),
    ),
    planned=(PLAN,),
    deferred=(SIZE_9,),
)


def test_the_evenings_orders_postings_and_cash_are_the_owners_own_records() -> None:
    observed = run(store_with(WrittenOffice(evenings={DAY_ONE: BUSY_EVENING}))).observed
    closing = at(DAY_ONE, 18)
    common = {"run_id": "run-1", "store_id": "store-0", "at": closing, "available_at": closing}
    # The two closing snapshots took numbers 1 and 2.
    assert observed.purchase_orders == (
        ObservedOrder(
            **common,
            event_id="obs-000003",
            sequence=3,
            day=DAY_ONE,
            order_id="po-7",
            variant_id=SIZE_8,
            supplier_id="supplier-1",
            units=12,
            unit_cost_cents=5000,
            promised_day=DAY_TWO,
        ),
    )
    assert observed.postings == (
        ObservedPosting(
            **common,
            event_id="obs-000004",
            sequence=4,
            day=DAY_ONE,
            kind="invoice",
            reference="supplier-1/receipt/po-3",
            cents=60000,
            due_day=DAY_THREE,
        ),
        ObservedPosting(
            **common,
            event_id="obs-000005",
            sequence=5,
            day=DAY_ONE,
            kind="sale",
            reference="obs-000001",
            cents=12000,
            due_day=None,
        ),
    )
    assert observed.cash == (
        CashBalance(
            **common,
            event_id="obs-000006",
            sequence=6,
            day=DAY_ONE,
            cash_cents=70000,
            payable_cents=60000,
        ),
    )


def test_the_suppliers_private_plan_goes_to_the_hidden_layer_only() -> None:
    result = run(store_with(WrittenOffice(evenings={DAY_ONE: BUSY_EVENING})))
    assert result.hidden.delivery_plans == (
        DeliveryPlan(
            run_id="run-1",
            store_id="store-0",
            event_id=f"evening/{DAY_ONE}",
            sequence=2,  # after the close
            at=at(DAY_ONE, 18),
            day=DAY_ONE,
            order_id="po-7",
            delivery_id="po-7/final",
            arrives_day=DAY_THREE,
            units_to_receive=10,
            units_to_cancel=2,
        ),
    )
    # The same evening with another secret plan looks the same to the owner.
    late = replace(BUSY_EVENING, planned=(replace(PLAN, due_day=date(2026, 5, 1), received=1),))
    other = run(store_with(WrittenOffice(evenings={DAY_ONE: late})))
    assert other.observed == result.observed
    assert other.hidden != result.hidden


def test_an_order_put_off_for_lack_of_money_goes_to_the_hidden_layer_only() -> None:
    two = replace(BUSY_EVENING, deferred=(SIZE_9, SIZE_8))
    result = run(store_with(WrittenOffice(evenings={DAY_ONE: two})))
    common = {
        "run_id": "run-1",
        "store_id": "store-0",
        "event_id": f"evening/{DAY_ONE}",
        "sequence": 2,  # after the close
        "at": at(DAY_ONE, 18),
        "day": DAY_ONE,
    }
    # In the order the owner gave them: the most wanted one first.
    assert result.hidden.deferred_orders == (
        DeferredOrder(**common, variant_id=SIZE_9),
        DeferredOrder(**common, variant_id=SIZE_8),
    )
    # An evening on which nothing was put off leaves exactly the same records behind.
    none = replace(BUSY_EVENING, deferred=())
    other = run(store_with(WrittenOffice(evenings={DAY_ONE: none})))
    assert other.observed == result.observed
    assert other.hidden == replace(result.hidden, deferred_orders=())


def test_an_order_too_small_for_its_brand_has_a_hidden_table_of_its_own() -> None:
    order = replace(ORDER, variant_id=SIZE_9)
    evening = replace(BUSY_EVENING, orders=(order,), deferred=(), too_small=((SIZE_8, "pairs"),))
    result = run(store_with(WrittenOffice(evenings={DAY_ONE: evening})))
    assert result.hidden.orders_too_small == (
        OrderTooSmall(
            run_id="run-1",
            store_id="store-0",
            event_id=f"evening/{DAY_ONE}",
            sequence=2,  # after the close
            at=at(DAY_ONE, 18),
            day=DAY_ONE,
            variant_id=SIZE_8,
            too_small="pairs",
        ),
    )
    assert result.hidden.deferred_orders == ()
    # Without it the evening leaves exactly the same records behind.
    none = replace(evening, too_small=())
    other = run(store_with(WrittenOffice(evenings={DAY_ONE: none})))
    assert other.observed == result.observed
    assert other.hidden == replace(result.hidden, orders_too_small=())


def test_the_wish_for_more_of_a_hit_has_a_hidden_table_of_its_own() -> None:
    began = DAY_ONE - timedelta(days=20)
    wishes = WantsMore("boot", "black", 6.0, 12, began), WantsMore("clog", "red", 1.5, 3, DAY_ONE)
    evening = replace(BUSY_EVENING, wants_more=wishes)
    result = run(store_with(WrittenOffice(evenings={DAY_ONE: evening})))
    rows = result.hidden.hits_again
    assert [(row.day, row.at) for row in rows] == [(DAY_ONE, at(DAY_ONE, 18))] * 2
    assert [(r.style_id, r.color, r.pace, r.sold, r.season_began) for r in rows] == [
        ("boot", "black", 6.0, 12, began),
        ("clog", "red", 1.5, 3, DAY_ONE),
    ]
    # Without it the evening leaves exactly the same records behind.
    other = run(store_with(WrittenOffice(evenings={DAY_ONE: BUSY_EVENING})))
    assert other.observed == result.observed
    assert other.hidden == replace(result.hidden, hits_again=())


@pytest.mark.parametrize(
    ("too_small", "message"),
    [
        (((SIZE_9, "sum"),), "9.*put off twice"),  # for want of money already
        (((SIZE_8, "sum"),), "8.*ordered"),
        ((("boot-black-7", "sum"),), "7.*does not carry"),
        ((("boot-black-10", "sum"), ("boot-black-10", "pairs")), "10.*put off twice"),
        ((("boot-black-10", "money"),), "10.*'money'"),
    ],
)
def test_an_impossible_order_that_is_too_small_is_refused(
    too_small: tuple[tuple[str, str], ...], message: str
) -> None:
    evening = replace(BUSY_EVENING, too_small=too_small)
    store = store_with(WrittenOffice(evenings={DAY_ONE: evening}))
    ten = {"boot-black-10": 1}
    prices = {**LIST_PRICES, "boot-black-10": LIST_PRICE}
    store = replace(
        store,
        opening_units={**store.opening_units, **ten},
        price_cents=prices,
        back_office=WrittenOffice({DAY_ONE: Morning(price_cents=prices)}, {DAY_ONE: evening}),
    )
    with pytest.raises(ValueError, match=message):
        run(store)


# The owner gives up on that order before the supplier brings anything.
CUT_PLAN = replace(PLAN, received=0, cancelled=12)
CUT = OwnerCancels("po-7", "po-7/final", DAY_THREE, 12, 10, date(2026, 3, 20))


def test_an_order_the_owner_will_cancel_is_in_the_hidden_layer_only() -> None:
    def lived(cancels: tuple[OwnerCancels, ...]) -> RunResult:
        evening = replace(BUSY_EVENING, planned=(CUT_PLAN,), cancels=cancels)
        return run(store_with(WrittenOffice(evenings={DAY_ONE: evening})))

    result, other = lived((CUT,)), lived(())
    assert result.hidden.owner_cancellations == (
        OwnerCancellation(
            run_id="run-1",
            store_id="store-0",
            event_id=f"evening/{DAY_ONE}",
            sequence=2,  # after the close
            at=at(DAY_ONE, 18),
            day=DAY_ONE,
            order_id="po-7",
            delivery_id="po-7/final",
            cancels_day=DAY_THREE,
            units=12,
            supplier_units=10,
            supplier_day=date(2026, 3, 20),
        ),
    )
    assert other.observed == result.observed
    assert other.hidden == replace(result.hidden, owner_cancellations=())


@pytest.mark.parametrize(
    "wrong",
    [replace(CUT, order_id="po-8"), replace(CUT, day=DAY_TWO), replace(CUT, units=11)],
    ids=["another order", "another day", "other units"],
)
def test_a_cancellation_that_is_not_in_the_plan_is_refused(wrong: OwnerCancels) -> None:
    evening = replace(BUSY_EVENING, planned=(CUT_PLAN,), cancels=(wrong,))
    with pytest.raises(ValueError, match="cancels 'po-[78]'.*no plan"):
        run(store_with(WrittenOffice(evenings={DAY_ONE: evening})))


def test_an_item_dropped_from_the_range_goes_to_the_hidden_layer_only() -> None:
    def lived(dropped: tuple[tuple[str, str], ...]) -> RunResult:
        evening = replace(BUSY_EVENING, dropped=dropped)
        return run(with_catalog(store_with(WrittenOffice(evenings={DAY_ONE: evening}))))

    result, other = lived((("boot", "black"),)), lived(())
    assert result.hidden.range_drops == (
        RangeDrop(
            run_id="run-1",
            store_id="store-0",
            event_id=f"evening/{DAY_ONE}",
            sequence=2,  # after the close
            at=at(DAY_ONE, 18),
            day=DAY_ONE,
            style_id="boot",
            color="black",
        ),
    )
    # An evening on which nothing was dropped leaves exactly the same records behind.
    assert other.observed == result.observed
    assert other.hidden == replace(result.hidden, range_drops=())


@pytest.mark.parametrize(
    ("dropped", "message"),
    [
        ((("boot", "red"),), "boot in red.*not on sale"),
        ((("boot", "black"), ("boot", "black")), "boot in black.*twice"),
    ],
)
def test_an_impossible_drop_is_refused(dropped: tuple[tuple[str, str], ...], message: str) -> None:
    office = WrittenOffice(evenings={DAY_ONE: replace(QUIET_EVENING, dropped=dropped)})
    with pytest.raises(ValueError, match=message):
        run(with_catalog(store_with(office)))


def test_an_item_that_has_not_launched_cannot_be_dropped() -> None:
    evening = replace(QUIET_EVENING, dropped=(("boot", "black"),))
    morning = Morning(price_cents={})
    scenario = with_catalog(store_with(WrittenOffice({DAY_ONE: morning}, {DAY_ONE: evening})))
    later = replace(
        scenario,
        requests=(),
        launch_day={SIZE_8: DAY_TWO, SIZE_9: DAY_TWO},
        variants=tuple(replace(variant, launch_day=DAY_TWO) for variant in scenario.variants),
    )
    with pytest.raises(ValueError, match="boot in black.*not on sale"):
        run(later)


def test_no_observed_table_has_a_column_for_the_shelf_or_the_suppliers_plan() -> None:
    def columns(log: ObservedLog | HiddenLog, tables: set[str]) -> set[str]:
        return {f.name for table in tables for f in fields(getattr(log, table)[0])}

    result = a_run_that_fills_every_table()
    hidden = columns(result.hidden, NEW_HIDDEN)
    secret = {"physical_units", "arrives_day", "units_to_receive", "units_to_cancel"}
    # delivery_id and order_id are on the box when it comes, so an owner knows them by then.
    shared = {"run_id", "store_id", "event_id", "sequence", "at", "day", "variant_id"}
    assert hidden == secret | shared | {"delivery_id", "order_id"}
    assert not secret & columns(result.observed, {f.name for f in fields(result.observed)})


def test_an_order_accepted_on_the_last_evening_is_not_delivered_by_the_run() -> None:
    # The runtime hands out no units by itself. Only a morning's deliveries move stock.
    result = run(store_with(WrittenOffice(evenings={DAY_ONE: BUSY_EVENING}), days=3))
    assert set(on_the_shelf(result).values()) == {1}
    assert result.observed.receipts == ()


@pytest.mark.parametrize(
    ("evening", "message"),
    [
        (replace(BUSY_EVENING, orders=(ORDER, ORDER)), "po-7.*twice"),
        (replace(BUSY_EVENING, orders=(replace(ORDER, variant_id="boot-black-13"),)), "black-13"),
        (replace(BUSY_EVENING, orders=(replace(ORDER, units=0),)), "po-7"),
        (replace(BUSY_EVENING, orders=(replace(ORDER, placed_day=DAY_TWO),)), "po-7.*dated"),
        (replace(BUSY_EVENING, orders=()), "po-7.*was not ordered"),
        (replace(BUSY_EVENING, postings=(BookPosting("gift", "x", 1),)), "gift"),
        (replace(BUSY_EVENING, deferred=("boot-black-13",)), "put off.*black-13"),
        (replace(BUSY_EVENING, deferred=(SIZE_9, SIZE_9)), "put off.*twice"),
    ],
    ids=[
        "an order twice",
        "a variant not carried",
        "no units",
        "another day's order",
        "a plan without its order",
        "an unknown kind of posting",
        "a variant put off and not carried",
        "a variant put off twice",
    ],
)
def test_an_impossible_evening_is_refused(evening: Evening, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        run(store_with(WrittenOffice(evenings={DAY_ONE: evening})))


def test_an_order_id_cannot_be_used_again_on_a_later_evening() -> None:
    again = Evening(cash_cents=0, payable_cents=0, orders=(replace(ORDER, placed_day=DAY_TWO),))
    office = WrittenOffice(evenings={DAY_ONE: BUSY_EVENING, DAY_TWO: again})
    with pytest.raises(ValueError, match="'po-7' is used twice"):
        run(store_with(office, days=2))


# --- The opening stock ---


def with_catalog(scenario: StoreScenario) -> StoreScenario:
    def boot(variant_id: str, size: str, index: int) -> VariantInfo:
        return VariantInfo(
            variant_id, "boot", "black", size, index, "supplier-1", DAY_ONE, 5000, LIST_PRICE
        )

    return replace(scenario, variants=(boot(SIZE_8, "8", 0), boot(SIZE_9, "9", 1)))


def test_a_store_with_a_catalog_writes_down_its_opening_stock_in_both_layers() -> None:
    result = run(with_catalog(two_size_store(size_8_units=4, size_9_units=0, requests=())))
    opening = at(DAY_ONE, 10)
    common = {"run_id": "run-1", "store_id": "store-0", "at": opening, "day": DAY_ONE}
    # One line of the store's first stock list says what a product is and how many there are,
    # so its catalog row and its opening row share a number.
    assert result.observed.opening_stock == tuple(
        OpeningStock(
            **common,
            available_at=opening,
            event_id=f"obs-00000{number}",
            sequence=number,
            variant_id=variant_id,
            recorded_units=units,
        )
        for number, variant_id, units in ((1, SIZE_8, 4), (2, SIZE_9, 0))
    )
    assert [(r.event_id, r.variant_id) for r in result.observed.catalog] == [
        (r.event_id, r.variant_id) for r in result.observed.opening_stock
    ]
    assert result.hidden.opening_balances == tuple(
        OpeningBalance(
            **common, event_id="opening", sequence=0, variant_id=variant_id, physical_units=units
        )
        for variant_id, units in ((SIZE_8, 4), (SIZE_9, 0))
    )


# --- The new tables in the two layers ---


def test_a_scenario_without_a_back_office_or_a_catalog_writes_none_of_the_new_tables() -> None:
    result = run(two_size_store(days=2))
    assert result.observed.sales
    assert {name for name in NEW_OBSERVED if getattr(result.observed, name)} == set()
    assert {name for name in NEW_HIDDEN if getattr(result.hidden, name)} == set()
    logs = (result.observed, result.hidden)
    assert {name for name in TROUBLES for log in logs if getattr(log, name, ())} == set()
    assert {sale.discount_bps for sale in result.observed.sales} == {0}


class EverybodyComes:
    """A memory of shoppers who never stay at home. The runtime still writes a row every day."""

    def fresh(self) -> "EverybodyComes":
        return self

    def who_comes(self, day: BusinessDay, demand: DayDemand) -> DayDemand:
        return demand

    def after_close(self, *, asked: int, disappointed: int, stayed_away: int) -> None:
        pass


class TheFirstDayWaits:
    """On the first day whoever did not come for the cards goes home to wait for a markdown."""

    def fresh(self) -> "TheFirstDayWaits":
        return self

    def who_waits(
        self, day: BusinessDay, demand: DayDemand, discount_bps: Mapping[str, int]
    ) -> PatientDemand:
        if day.day != DAY_ONE:
            return PatientDemand(demand)
        stays = tuple(r for r in demand.requests if r.request_id.endswith("/cards"))
        waits = tuple(r for r in demand.requests if r not in stays)
        left = replace(demand, visits=demand.visits - len(waits), requests=stays)
        return PatientDemand(left, waits=waits)


class OneOfEachKind:
    """Every day one shopper of a known kind who would want a second thing, had there been a first,
    one visitor who only tries something on, one who asks for nothing they do not see, and one who
    does not wait."""

    def requests_for(self, day: BusinessDay, discount_bps: Mapping[str, int]) -> DayDemand:
        asks = Request(f"{day.day}/visit-1", at(day.day, 17), SIZE_9, kind="exact")
        if day.day != DAY_ONE:
            # The size 8 left the store that morning, and one is brought back only later.
            early = replace(asks, at=at(day.day, 10, 30))
            more = replace(early, request_id=f"{asks.request_id}/2")
            asks = replace(early, first_choice=SIZE_8, second=more)
        looks = replace(asks, request_id=f"{day.day}/visit-3", second=None)
        hurries = replace(asks, request_id=f"{day.day}/visit-4", second=None)
        return DayDemand(
            4, (asks, looks, hurries), (TryOn(f"{day.day}/visit-2", day.opens_at, SIZE_8),)
        )

    def more_requests(
        self, day: BusinessDay, discount_bps: Mapping[str, int], share: float
    ) -> DayDemand:
        """Two more who come for the owner's cards. One only looks around."""
        return DayDemand(2, (Request(f"{day.day}/cards", at(day.day, 16), SIZE_9),))


class AnotherBoxForAn8:
    """Whenever there is an 8 left, one of them goes into the box of a 9."""

    def put_back_as(
        self, request_id: str, asked_for: str, shelf: Mapping[str, int], likelier: float = 1.0
    ) -> tuple[str, str] | None:
        return (SIZE_8, SIZE_9) if shelf[SIZE_8] else None


class AlwaysTheOtherSize:
    """Every sale is rung up as the other size."""

    def rung_up_as(self, request_id: str, bought: str, likelier: float = 1.0) -> str:
        return SIZE_9 if bought == SIZE_8 else SIZE_8


class EverythingIsWrittenDown:
    """Whoever does not get what they asked for is in the notebook."""

    notebook = True

    def heard_as(self, request_id: str, wanted: str, asks_today: int) -> str | None:
        return wanted


class WhoeverHasACardFindsNothing:
    """The shoe is somewhere in the back, and the one with the card leaves without it."""

    def not_found(self, units: int, asks: Sequence[str]) -> frozenset[str]:
        return frozenset(name for name in asks if name.endswith("/cards"))


class TheThirdSaysNothing:
    """On the second day, when no size of the boot is there. The other one asks by name."""

    def who_asks(
        self,
        day: BusinessDay,
        demand: DayDemand,
        discount_bps: Mapping[str, int],
        last_there: Mapping[str, date],
    ) -> WallDemand:
        if day.day == DAY_ONE:
            return WallDemand(demand)
        asks, looks, hurries = demand.requests
        heard = replace(demand, requests=(asks, hurries))
        return WallDemand(heard, wanted={looks.request_id: looks})


class OnePersonOnTheFloor:
    """The owner alone. They unpack for half an hour, and whoever does not wait leaves."""

    books_boxes = "at the door"

    def __init__(self) -> None:
        self.has_been_there = False

    def fresh(self) -> "OnePersonOnTheFloor":
        return OnePersonOnTheFloor()

    def day(
        self,
        day: BusinessDay,
        demand: DayDemand,
        landed: Sequence[Delivery],
        *,
        hours_bps: int,
        is_open: bool,
    ) -> FloorDay:
        new = () if self.has_been_there else (NewFace("owner", None, 1.0),)
        self.has_been_there = True
        left = [ask for ask in demand.requests if ask.request_id.endswith("visit-4")]
        asks = tuple(ask for ask in demand.requests if ask not in left)
        later = day.opens_at + timedelta(minutes=30)
        return FloorDay(
            (OnShift("owner", day.opens_at, day.closes_at),),
            replace(demand, requests=asks),
            served={ask.request_id: Service("owner", 0.0, 0.0, True) for ask in asks},
            left=tuple(Unserved(ask, nobody_free=True, waited_minutes=2.0) for ask in left),
            on_the_shelf={box.event_id: later for box in landed},
            new_faces=new,
        )


def a_run_that_fills_every_table() -> RunResult:
    cheap = normal_morning(
        price_cents={SIZE_8: 9000, SIZE_9: LIST_PRICE},
        discount_bps={SIZE_8: 2500},
        deliveries=(boxes_of_8(5), called_off(None)),
        recounts=(SIZE_9,),
        more_visits=0.1,
    )
    request = Request("r1", at(DAY_ONE, 11), SIZE_8, return_after_days=1)

    def store(store_id: str) -> StoreScenario:
        evening = replace(
            BUSY_EVENING, dropped=(("boot", "black"),), planned=(CUT_PLAN,), cancels=(CUT,)
        )
        gives_up = (("close", "ends"),)
        last = replace(
            QUIET_EVENING,
            closes_for_good=True,
            rescue_steps=gives_up,
            ended_by=(SupplierEnds("brand", "court", 2500, DAY_TWO),),
            too_small=((SIZE_9, "sum"),),
            advice=(Advice(SIZE_8, 2, "will run out", "approve", 2),),
            offers=(Offered("deal", "brand", SIZE_8, 3, 2500, DAY_TWO, 0),),
            brand_deals=(Asked("brand", "swap", SIZE_8, 3, 2500, False),),
            wants_more=(WantsMore("boot", "black", 2.0, 3, DAY_ONE),),
            time_spent=TimeSpent(None, 30.0, 12.5, 4, 2, 1, 0, 0, 0, 0),
            coins=(Toss("boot", "black", 2000, None),),
        )
        mornings = {DAY_ONE: cheap, DAY_TWO: cleared(SIZE_8)}
        office = WrittenOffice(mornings, {DAY_ONE: evening, DAY_TWO: last})
        listed = with_catalog(store_with(office, days=2, requests=[request]))
        eight, nine = listed.variants
        dearer_to_buy = replace(nine, new_prices=(NewPrice(DAY_TWO, 5200, LIST_PRICE),))
        return replace(
            listed,
            variants=(eight, dearer_to_buy),
            passed_over=((replace(eight, style_id="clog", variant_id="clog-8"), "boot"),),
            store=FixtureStore(store_id=store_id),
            demand=OneOfEachKind(),
            memory=EverybodyComes(),
            wall=TheThirdSaysNothing(),
            patience=TheFirstDayWaits(),
            crowd_loss=CrowdLoss(DAY_TWO, 0.4, 0, None),
            return_visits={"r1": ReturnVisit(timedelta(hours=1), True, "unworn")},
            # Both pairs in the boxes of a 9: the 9, and the 8 that went into another box.
            losses=(
                Loss("loss-1", at(DAY_ONE, 12), SIZE_9, 2, "theft"),
                Loss("loss-2", at(DAY_ONE, 12), SIZE_8, 1, "damage", written_off=True),
            ),
            typed_units={"po-1/final": 6},
            late_entries={"r1": LateEntry(timedelta(minutes=30), "connection down")},
            till=AlwaysTheOtherSize(),
            floor=AnotherBoxForAn8(),
            room=WhoeverHasACardFindsNothing(),
            crew=OnePersonOnTheFloor(),
            ears=EverythingIsWrittenDown(),
        )

    return run(store("store-0"), store("store-1"))


@pytest.mark.parametrize("layer", ["observed", "hidden"])
def test_every_table_can_be_split_by_store_without_losing_a_row(layer: str) -> None:
    log: ObservedLog | HiddenLog = getattr(a_run_that_fills_every_table(), layer)
    for table in fields(log):
        rows = getattr(log, table.name)
        assert rows, f"this case has to fill {table.name}"
        split = [getattr(log.for_store(name), table.name) for name in ("store-0", "store-1")]
        assert split[0] + split[1] == rows
        assert len(split[0]) == len(split[1])


def test_every_observed_table_hides_rows_that_were_not_available_yet() -> None:
    observed = a_run_that_fills_every_table().observed
    for table in fields(observed):
        rows = getattr(observed, table.name)
        cutoff = max(row.available_at for row in rows)
        kept = getattr(observed.visible_before(cutoff), table.name)
        assert kept == tuple(row for row in rows if row.available_at < cutoff), table.name


# --- One scenario, run twice ---


@dataclass
class CountingOffice(WrittenOffice):
    """A back office with a memory: it notes how many evenings it has worked as its cash."""

    evenings_worked: int = 0

    def fresh(self) -> "CountingOffice":
        return CountingOffice()

    def evening(self, day: BusinessDay, visible: Visible) -> Evening:
        self.evenings_worked += 1
        return replace(QUIET_EVENING, cash_cents=self.evenings_worked)


def test_the_same_scenario_can_be_run_twice_and_its_back_office_starts_over() -> None:
    scenario = store_with(CountingOffice(), days=2)
    first, second = run(scenario), run(scenario)
    assert [row.cash_cents for row in first.observed.cash] == [1, 2]
    assert first == second
