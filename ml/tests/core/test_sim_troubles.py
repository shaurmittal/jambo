"""What goes wrong in a store: items brought back, units lost, deliveries booked in wrong.

The first part runs small stores written by hand, so each test shows one rule by itself. The
second part is about the troubles drawn from a seed, in simulate/troubles.py.
"""

from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, fields, replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
from sim_fixture import DAY_ONE, DAY_THREE, DAY_TWO, SIZE_8, SIZE_9, FixtureStore, at
from sim_fixture import two_size_store as plain_store

from jambo_ml.simulate import troubles as troubles_module
from jambo_ml.simulate.core.clock import BusinessDay, business_days
from jambo_ml.simulate.core.interfaces import (
    Adjustment,
    BookPosting,
    Delivery,
    Evening,
    LateSpell,
    Loss,
    Morning,
    PlacedOrder,
    Request,
    ReturnVisit,
    StoreScenario,
    Troubles,
    VariantInfo,
    Visible,
)
from jambo_ml.simulate.core.owner_view import OwnerRecords
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.inventory.ledger import Inventory
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST, FeatureRow
from jambo_ml.simulate.observations.hidden import (
    HiddenLog,
    ReceiptError,
    ReturnReason,
    StockLoss,
)
from jambo_ml.simulate.observations.observed import ObservedLog, ObservedReturn
from jambo_ml.simulate.reconcile import Mismatch, reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, read_observed, run_to_disk
from jambo_ml.simulate.troubles import (
    LOSS_CAUSES,
    LOSS_CHANCES,
    RECEIPT_ERROR_CHANCE,
    SELLABLE_SHARE,
    DrawnTroubles,
    daily_loss_chance,
)

LIST_PRICES = {SIZE_8: 12000, SIZE_9: 13000}
DAY = timedelta(days=1)
NEVER_WORN = ReturnVisit(timedelta(hours=2), sellable=True, reason="unworn")  # at noon
WORN_OUT = ReturnVisit(timedelta(hours=2), sellable=False, reason="worn")


@dataclass
class SmallOffice:
    """An owner who follows a table, counts what is below zero and posts the day's money.

    seen keeps what the owner could look up each evening.
    """

    mornings: Mapping[date, Morning] = field(default_factory=dict)
    orders: tuple[PlacedOrder, ...] = ()
    seen: dict[date, dict[str, object]] = field(default_factory=dict)
    to_count: tuple[str, ...] = ()

    def fresh(self) -> "SmallOffice":
        return self

    def morning(self, day: BusinessDay, visible: Visible) -> Morning:
        assert visible.returns_on(day.day) == ()  # nobody has come in yet
        plan = self.mornings.get(day.day, Morning(price_cents=LIST_PRICES))
        return replace(plan, recounts=(*plan.recounts, *self.to_count))

    def evening(self, day: BusinessDay, visible: Visible) -> Evening:
        self.to_count = tuple(v for v in LIST_PRICES if visible.recorded_units(v) < 0)
        returned = visible.returns_on(day.day)
        self.seen[day.day] = {
            "returns": returned,
            "sold": visible.units_sold(SIZE_8, DAY_ONE, day.day),
            "record": visible.recorded_units(SIZE_8),
        }
        return Evening(
            cash_cents=0,
            payable_cents=0,
            orders=tuple(order for order in self.orders if order.placed_day == day.day),
            postings=tuple(BookPosting("refund", r.sale_id, r.refund_cents) for r in returned),
        )


def boxes_of_8(received: int, cancelled: int = 0) -> Delivery:
    return Delivery("po-1/final", "po-1", SIZE_8, received, cancelled)


def box_on_day_two(received: int, cancelled: int = 0) -> SmallOffice:
    """An owner who ordered one box on day one and gets it on day two."""
    order = PlacedOrder("po-1", SIZE_8, "supplier-1", received + cancelled, 5000, DAY_ONE, DAY_TWO)
    arrives = Morning(price_cents=LIST_PRICES, deliveries=(boxes_of_8(received, cancelled),))
    return SmallOffice({DAY_TWO: arrives}, orders=(order,))


def store_with(
    *requests: Request,
    size_8_units: int = 1,
    size_9_units: int = 1,
    days: int = 3,
    office: SmallOffice | None = None,
    **changes: object,
) -> StoreScenario:
    scenario = plain_store(
        size_8_units=size_8_units, size_9_units=size_9_units, days=days, requests=requests
    )

    def boot(variant_id: str, index: int) -> VariantInfo:
        price = LIST_PRICES[variant_id]
        return VariantInfo(
            variant_id, "boot", "black", str(index), index, "supplier-1", DAY_ONE, 5000, price
        )

    return replace(
        scenario,
        price_cents=LIST_PRICES,
        variants=(boot(SIZE_8, 8), boot(SIZE_9, 9)),
        back_office=office or SmallOffice(),
        **changes,
    )


def run(*scenarios: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=1, scenarios=scenarios, code_revision="test")


def closing(result: RunResult, variant_id: str = SIZE_8) -> list[tuple[int, int]]:
    """The shelf and the record of one variant at each close."""
    shelf = [b.physical_units for b in result.hidden.balances if b.variant_id == variant_id]
    record = [s.recorded_units for s in result.observed.snapshots if s.variant_id == variant_id]
    return list(zip(shelf, record, strict=True))


def adds_up(result: RunResult) -> bool:
    return reconcile(result.observed, result.hidden) == ()


def buys_8(return_after_days: int | None = 1, hour: int = 11, **changes: object) -> Request:
    return replace(
        Request("r1", at(DAY_ONE, hour), SIZE_8, return_after_days=return_after_days), **changes
    )


# --- Returns ---


def test_a_sellable_return_goes_back_on_the_shelf_and_on_the_record() -> None:
    result = run(store_with(buys_8(), return_visits={"r1": NEVER_WORN}))
    assert closing(result) == [(0, 0), (1, 1), (1, 1)]
    assert adds_up(result)


def test_a_return_that_cannot_be_sold_again_moves_no_stock() -> None:
    result = run(store_with(buys_8(), return_visits={"r1": WORN_OUT}))
    assert closing(result) == [(0, 0), (0, 0), (0, 0)]
    assert [row.restocked for row in result.observed.returns] == [False]
    assert [row.reason for row in result.hidden.return_reasons] == ["worn"]
    assert adds_up(result)


def test_a_return_is_one_row_in_each_layer_tied_to_the_sale_and_to_the_request() -> None:
    result = run(store_with(buys_8(return_after_days=2), return_visits={"r1": NEVER_WORN}))
    (sale,) = result.observed.sales
    (seen,) = result.observed.returns
    noon = at(DAY_THREE, 12)
    assert seen == ObservedReturn(
        run_id="run-1",
        store_id="store-0",
        event_id=seen.event_id,
        sequence=seen.sequence,
        at=noon,
        available_at=noon,
        day=DAY_THREE,
        sale_id=sale.event_id,
        variant_id=SIZE_8,
        refund_cents=12000,
        restocked=True,
    )
    (reason,) = result.hidden.return_reasons
    assert reason == ReturnReason(
        run_id="run-1",
        store_id="store-0",
        event_id="return/r1",
        sequence=reason.sequence,
        at=noon,
        variant_id=SIZE_8,
        request_id="r1",
        observed_event_id=seen.event_id,
        reason="unworn",
    )


def test_the_shopper_gets_back_what_they_paid_and_not_todays_price() -> None:
    cheap = Morning(price_cents={**LIST_PRICES, SIZE_8: 9000}, discount_bps={SIZE_8: 2500})
    for sale_day, paid in ((DAY_ONE, 9000), (DAY_TWO, 12000)):
        office = SmallOffice({sale_day: cheap})
        result = run(store_with(buys_8(), office=office, return_visits={"r1": NEVER_WORN}))
        assert [sale.paid_cents for sale in result.observed.sales] == [paid]
        assert [row.refund_cents for row in result.observed.returns] == [paid]


def test_a_shopper_who_left_with_nothing_has_nothing_to_bring_back() -> None:
    result = run(store_with(buys_8(), size_8_units=0, return_visits={"r1": NEVER_WORN}))
    assert result.observed.returns == result.hidden.return_reasons == ()
    assert closing(result) == [(0, 0)] * 3


def test_the_item_that_comes_back_is_the_one_that_was_sold() -> None:
    substitute = buys_8(alternatives=(SIZE_9,))
    result = run(store_with(substitute, size_8_units=0, return_visits={"r1": NEVER_WORN}))
    assert [(r.variant_id, r.refund_cents) for r in result.observed.returns] == [(SIZE_9, 13000)]
    assert closing(result, SIZE_8) == [(0, 0)] * 3
    assert closing(result, SIZE_9) == [(0, 0), (1, 1), (1, 1)]


@pytest.mark.parametrize(("days_later", "returns"), [(2, 1), (3, 0), (400, 0)])
def test_a_return_after_the_last_day_of_the_run_does_not_happen(
    days_later: int, returns: int
) -> None:
    result = run(store_with(buys_8(days_later), days=3, return_visits={"r1": NEVER_WORN}))
    assert len(result.observed.returns) == len(result.hidden.return_reasons) == returns


def test_a_return_counts_days_on_the_stores_calendar_across_a_clock_change() -> None:
    # The clocks go forward on Sunday March 8, 2026. Noon stays noon.
    result = run(store_with(buys_8(return_after_days=6), days=8, return_visits={"r1": NEVER_WORN}))
    (row,) = result.observed.returns
    assert (row.day, row.at) == (date(2026, 3, 8), at(date(2026, 3, 8), 12))


def test_a_returned_item_can_be_sold_again_from_that_moment() -> None:
    def next_shopper(hour: int) -> list[str | None]:
        second = Request("r2", at(DAY_TWO, hour), SIZE_8)
        result = run(store_with(buys_8(), second, return_visits={"r1": NEVER_WORN}))
        assert adds_up(result)
        return [o.fulfilled_variant for o in result.hidden.outcomes]

    assert next_shopper(11) == [SIZE_8, None]
    assert next_shopper(12) == [SIZE_8, SIZE_8]  # at the very minute it comes back


def test_a_plan_to_return_alone_brings_nothing_back() -> None:
    # A scenario has to say how the visit goes, or have troubles that draw it.
    assert run(store_with(buys_8())).observed.returns == ()


def test_the_owner_sees_the_days_returns_that_evening_and_books_the_refund() -> None:
    office = SmallOffice()
    result = run(store_with(buys_8(), office=office, return_visits={"r1": NEVER_WORN}))
    assert office.seen[DAY_ONE]["returns"] == office.seen[DAY_THREE]["returns"] == ()
    assert office.seen[DAY_TWO]["returns"] == result.observed.returns
    (sale,) = result.observed.sales
    assert [(p.day, p.kind, p.reference, p.cents) for p in result.observed.postings] == [
        (DAY_TWO, "refund", sale.event_id, 12000)
    ]


def test_a_return_is_shown_to_the_owner_only_after_the_moment_it_is_in_the_system() -> None:
    result = run(store_with(buys_8(), return_visits={"r1": NEVER_WORN}))
    (back,) = result.observed.returns
    records = OwnerRecords({SIZE_8: 1})
    records.add(back)
    assert records.view_at(back.available_at).returns_on(DAY_TWO) == ()
    just_after = back.available_at + timedelta(microseconds=1)
    assert records.view_at(just_after).returns_on(DAY_TWO) == (back,)


def test_units_sold_does_not_go_down_when_an_item_comes_back() -> None:
    # The returned pair is on the record again. Taking it off the sales as well would count
    # it twice, and someone who brings a pair back is no proof that fewer people want one.
    office = SmallOffice()
    run(store_with(buys_8(), office=office, return_visits={"r1": NEVER_WORN}))
    assert [office.seen[day]["sold"] for day in (DAY_ONE, DAY_TWO, DAY_THREE)] == [1, 1, 1]
    assert [office.seen[day]["record"] for day in (DAY_ONE, DAY_TWO, DAY_THREE)] == [0, 1, 1]


# --- Stock lost without a record ---


def theft(hour: int = 12, units: int = 1, day: date = DAY_ONE, name: str = "loss-1") -> Loss:
    return Loss(name, at(day, hour), SIZE_8, units, "theft")


def test_a_loss_lowers_the_shelf_and_the_record_does_not_move() -> None:
    result = run(store_with(size_8_units=3, losses=(theft(units=2),)))
    assert closing(result) == [(1, 3), (1, 3), (1, 3)]
    assert result.hidden.losses == (
        StockLoss(
            run_id="run-1",
            store_id="store-0",
            event_id="loss-1",
            sequence=1,
            at=at(DAY_ONE, 12),
            day=DAY_ONE,
            variant_id=SIZE_8,
            units=2,
            cause="theft",
        ),
    )
    assert adds_up(result)


def test_nothing_the_store_can_see_changes_when_a_unit_is_lost() -> None:
    # Not a row and not a number: a gap in the numbering would give the loss away.
    shopper = Request("r1", at(DAY_TWO, 11), SIZE_8)
    lost = run(store_with(shopper, size_8_units=3, losses=(theft(),)))
    kept = run(store_with(shopper, size_8_units=3))
    assert lost.observed == kept.observed
    assert lost.hidden != kept.hidden


def test_somebody_who_writes_off_what_broke_takes_it_off_the_record_too() -> None:
    broke = Loss("loss-1", at(DAY_ONE, 12), SIZE_8, 2, "damage", written_off=True)
    result = run(store_with(size_8_units=3, losses=(broke,)))
    assert closing(result) == [(1, 1), (1, 1), (1, 1)]
    (row,), (change,) = result.observed.write_offs, result.observed.adjustments
    assert (row.units, row.reason, row.adjustment_id) == (2, "damage", change.event_id)
    assert [loss.units for loss in result.hidden.losses] == [2]
    assert adds_up(result)


def test_a_till_takes_off_no_more_than_it_says_there_is() -> None:
    # The record has one pair less than the shelf, by a mistake made before.
    mistake = Adjustment("wrong", at(DAY_ONE, 11), SIZE_8, -1, "typed in wrong")
    for units, said in ((2, 1), (1, 0)):
        broke = Loss("loss-1", at(DAY_ONE, 12), SIZE_8, units, "damage", written_off=True)
        scenario = store_with(size_8_units=units, losses=(broke,))
        result = run(replace(scenario, adjustments=(mistake,)))
        assert closing(result)[0] == (0, 0)
        assert [row.units for row in result.observed.write_offs] == [said][: bool(said)]
        assert len(result.observed.adjustments) == 1 + bool(said)
        assert adds_up(result)


def test_a_shopper_after_the_loss_finds_an_empty_shelf_while_the_record_says_one() -> None:
    before = Request("r1", at(DAY_ONE, 11), SIZE_8)
    same_minute = Request("r1", at(DAY_ONE, 12), SIZE_8)
    after = Request("r1", at(DAY_ONE, 13), SIZE_8)
    got = {}
    for request in (before, same_minute, after):
        result = run(store_with(request, losses=(theft(hour=12),)))
        got[request.at.astimezone(UTC)] = (
            result.hidden.outcomes[0].fulfilled_variant,
            closing(result)[0],
            sum(row.units for row in result.hidden.losses),
        )
        assert adds_up(result)
    assert list(got.values()) == [(SIZE_8, (0, 0), 0), (SIZE_8, (0, 0), 0), (None, (0, 1), 1)]


def test_no_more_can_be_lost_than_there_is_and_the_row_says_what_really_went() -> None:
    result = run(store_with(size_8_units=2, losses=(theft(units=5), theft(13, name="loss-2"))))
    assert closing(result)[0] == (0, 2)
    assert [(row.event_id, row.units) for row in result.hidden.losses] == [("loss-1", 2)]
    assert adds_up(result)


def test_a_recount_finds_the_loss_and_does_not_say_why() -> None:
    count = Morning(price_cents=LIST_PRICES, recounts=(SIZE_8,))
    result = run(
        store_with(size_8_units=3, losses=(theft(),), office=SmallOffice({DAY_TWO: count}))
    )
    assert closing(result) == [(2, 3), (2, 2), (2, 2)]
    (seen,) = result.observed.adjustments
    assert (seen.day, seen.delta_units) == (DAY_TWO, -1)
    assert [row.cause for row in result.hidden.adjustment_causes] == ["recount"]
    # The row a store writes for a count has no column that could say why.
    columns = {f.name for f in fields(seen)}
    assert columns == {
        *("run_id", "store_id", "event_id", "sequence", "at", "available_at"),
        *("day", "variant_id", "delta_units"),
    }
    assert adds_up(result)


# --- Deliveries booked in wrong ---


@pytest.mark.parametrize("typed", [4, 6, 7, 0])
def test_the_shelf_gets_what_came_and_the_record_what_was_typed(typed: int) -> None:
    office = box_on_day_two(5, cancelled=1)
    result = run(store_with(office=office, typed_units={"po-1/final": typed}))
    assert closing(result) == [(1, 1), (6, 1 + typed), (6, 1 + typed)]
    (receipt,) = result.observed.receipts
    assert (receipt.received_units, receipt.cancelled_units) == (typed, 1)
    assert result.hidden.receipt_errors == (
        ReceiptError(
            run_id="run-1",
            store_id="store-0",
            event_id="po-1/final",
            sequence=result.hidden.receipt_errors[0].sequence,
            at=at(DAY_TWO, 10),
            variant_id=SIZE_8,
            observed_event_id=receipt.event_id,
            true_units=5,
            typed_units=typed,
        ),
    )
    assert adds_up(result)


def test_a_delivery_typed_in_right_leaves_no_hidden_row() -> None:
    result = run(store_with(office=box_on_day_two(5), typed_units={"po-1/final": 5}))
    assert result.hidden.receipt_errors == ()
    assert closing(result)[1] == (6, 6)


def test_the_record_can_go_below_zero_and_is_then_counted_the_next_morning() -> None:
    # Six pairs are on the shelf and the system thinks there are four. All six sell.
    shoppers = [Request(f"r{n}", at(DAY_TWO, 11, n), SIZE_8) for n in range(8)]
    office = box_on_day_two(5)
    result = run(store_with(*shoppers, office=office, typed_units={"po-1/final": 3}))
    assert closing(result) == [(1, 1), (0, -2), (0, 0)]
    assert len(result.observed.sales) == 6
    (count,) = result.observed.adjustments
    assert (count.day, count.variant_id, count.delta_units) == (DAY_THREE, SIZE_8, 2)
    assert adds_up(result)


# --- What a run refuses ---


@pytest.mark.parametrize(
    ("scenario", "message"),
    [
        (store_with(buys_8(0), return_visits={"r1": NEVER_WORN}), "r1.*at least a day"),
        (store_with(buys_8(-2)), "r1.*at least a day"),
        (store_with(buys_8(None), return_visits={"r1": NEVER_WORN}), "r1.*no plan"),
        (store_with(buys_8(), return_visits={"r9": NEVER_WORN}), "r9"),
        (
            store_with(
                buys_8(), return_visits={"r1": replace(NEVER_WORN, after_opening=8 * DAY / 24)}
            ),
            "r1.*closed",
        ),
        (
            store_with(buys_8(), return_visits={"r1": replace(NEVER_WORN, after_opening=-DAY)}),
            "r1.*closed",
        ),
        (store_with(losses=(theft(hour=9),)), "loss-1.*closed"),
        (store_with(losses=(theft(hour=18),)), "loss-1.*closed"),
        (store_with(losses=(theft(units=0),)), "loss-1.*one whole unit"),
        (store_with(losses=(replace(theft(), variant_id="boot-black-13"),)), "boot-black-13"),
        (store_with(losses=(replace(theft(), at=datetime(2026, 3, 2, 12)),)), "loss-1.*UTC"),
        (store_with(losses=(theft(), theft(13))), "'loss-1' is used twice"),
        (store_with(office=box_on_day_two(5), typed_units={"po-1/final": -1}), "po-1/final"),
        (store_with(office=box_on_day_two(5), typed_units={"po-1/final": 2.5}), "po-1/final"),
    ],
    ids=[
        "back the same day",
        "back before it was sold",
        "a visit without a plan",
        "a visit of nobody",
        "back at closing time",
        "back before opening",
        "lost before opening",
        "lost at closing time",
        "nothing lost",
        "a variant not carried",
        "no time zone",
        "one loss twice",
        "fewer than none typed",
        "half a unit typed",
    ],
)
def test_an_impossible_trouble_is_refused(scenario: StoreScenario, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        run(scenario)


@dataclass(frozen=True)
class BadTroubles:
    """Drawn troubles that could not happen. A run checks them like the ones written by hand."""

    visit: ReturnVisit | None = None
    lost: tuple[Loss, ...] = ()
    typed: int | None = None

    def return_visit(self, request_id: str, day: BusinessDay) -> ReturnVisit | None:
        return self.visit

    def losses_on(self, day: BusinessDay, shelf: Mapping[str, int]) -> tuple[Loss, ...]:
        return self.lost

    def typed_units(self, delivery: Delivery) -> int:
        return delivery.received if self.typed is None else self.typed

    def late_spell(self, day: BusinessDay) -> LateSpell | None:
        return None


@pytest.mark.parametrize(
    ("bad", "message"),
    [
        (BadTroubles(visit=replace(NEVER_WORN, after_opening=DAY)), "r1.*closed"),
        (BadTroubles(lost=(theft(day=DAY_THREE),)), "loss-1.*closed"),
        (BadTroubles(typed=-1), "po-1/final"),
    ],
    ids=["a return at night", "a loss on another day", "fewer than none typed"],
)
def test_drawn_troubles_are_checked_like_written_ones(bad: BadTroubles, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        run(store_with(buys_8(), office=box_on_day_two(5), troubles=bad))


@dataclass(frozen=True)
class CuriousTroubles(BadTroubles):
    """Troubles that never do anything, and note which shelf they were shown each morning."""

    shown: list[dict[str, int]] = field(default_factory=list)

    def losses_on(self, day: BusinessDay, shelf: Mapping[str, int]) -> tuple[Loss, ...]:
        self.shown.append(dict(shelf))
        return ()


def test_drawn_losses_are_asked_for_with_the_shelf_before_opening_and_not_the_record() -> None:
    curious = CuriousTroubles()
    scenario = store_with(size_8_units=3, office=box_on_day_two(5), losses=(theft(units=2),))
    run(replace(scenario, troubles=curious))
    # Two were stolen on day one, which the record does not know. Day two's box comes later.
    assert [shelf[SIZE_8] for shelf in curious.shown] == [3, 1, 6]


def test_the_ledger_refuses_what_cannot_be() -> None:
    stock = Inventory({SIZE_8: 1})
    with pytest.raises(ValueError, match="only 1"):
        stock.lose("loss-1", SIZE_8, 2)
    with pytest.raises(ValueError, match="0 units"):
        stock.lose("loss-1", SIZE_8, 0)
    with pytest.raises(ValueError, match="-1 units"):
        stock.receive("box-1", SIZE_8, 3, recorded_units=-1)
    assert (stock.physical(SIZE_8), stock.recorded(SIZE_8)) == (1, 1)
    stock.lose("loss-1", SIZE_8, 1)
    with pytest.raises(ValueError, match="already applied"):
        stock.take_back("loss-1", SIZE_8)
    assert (stock.physical(SIZE_8), stock.recorded(SIZE_8)) == (0, 1)


# --- The two layers ---


def everything_goes_wrong(store_id: str = "store-0") -> StoreScenario:
    """Two returns, a loss, a box booked in wrong and a count, over four days."""
    shoppers = [
        Request("r1", at(DAY_ONE, 11), SIZE_8, return_after_days=1),
        Request("r2", at(DAY_ONE, 12), SIZE_9, return_after_days=2),
        Request("r3", at(DAY_TWO, 11), SIZE_8),
    ]
    office = box_on_day_two(5)
    office.mornings = {**office.mornings, DAY_THREE: Morning(LIST_PRICES, recounts=(SIZE_8,))}
    scenario = store_with(
        *shoppers,
        size_8_units=4,
        days=4,
        office=office,
        return_visits={"r1": NEVER_WORN, "r2": WORN_OUT},
        losses=(theft(units=2, day=DAY_TWO),),
        typed_units={"po-1/final": 6},
    )
    return replace(scenario, store=FixtureStore(store_id=store_id))


def test_a_run_where_everything_goes_wrong_adds_up() -> None:
    result = run(everything_goes_wrong())
    # Size 8: 4, one sold. Then 5 came and 6 were typed, one sold, 2 stolen, one came back.
    assert closing(result) == [(3, 3), (6, 9), (6, 6), (6, 6)]
    assert closing(result, SIZE_9) == [(0, 0)] * 4
    assert adds_up(result)


def test_hidden_troubles_have_no_table_no_column_and_no_number_in_the_observed_layer() -> None:
    result = run(everything_goes_wrong())
    observed, hidden = result.observed, result.hidden
    assert hidden.losses and hidden.receipt_errors and hidden.return_reasons

    tables = {f.name for f in fields(ObservedLog)}
    assert not {"losses", "receipt_errors", "return_reasons"} & tables
    columns = {f.name for table in tables for row in getattr(observed, table) for f in fields(row)}
    secret = {"true_units", "typed_units", "request_id", "reason", "cause", "observed_event_id"}
    assert not secret & (columns | set(FEATURE_ALLOWLIST) | {f.name for f in fields(FeatureRow)})

    # Every number is there. The catalog and the opening stock are one list with one numbering,
    # and the rows about the store itself have names of their own.
    numbered = sorted(tables - {"opening_stock", "stores", "store_days"})
    rows = [row for table in numbered for row in getattr(observed, table)]
    assert sorted(row.sequence for row in rows) == list(range(1, len(rows) + 1))
    assert all(row.event_id == f"obs-{row.sequence:06d}" for row in rows)

    # And no value of an observed row is the id of a hidden event.
    values = {value for row in rows for value in vars(row).values() if isinstance(value, str)}
    assert not values & {"r1", "r2", "r3", "return/r1", "return/r2", "loss-1", "theft", "worn"}


def test_the_new_tables_survive_the_disk_and_can_be_split_by_store(tmp_path: Path) -> None:
    scenarios = [everything_goes_wrong(), everything_goes_wrong("store-1")]
    result = run(*scenarios)
    for log, table in (
        (result.observed, "returns"),
        (result.hidden, "return_reasons"),
        (result.hidden, "losses"),
        (result.hidden, "receipt_errors"),
    ):
        rows = getattr(log, table)
        assert rows
        split = [getattr(log.for_store(name), table) for name in ("store-0", "store-1")]
        assert split[0] + split[1] == rows and len(split[0]) == len(split[1])
    run_dir = run_to_disk(
        run_id="run-1", seed=1, scenarios=scenarios, root=tmp_path, code_revision="test"
    )
    assert read_observed(run_dir) == result.observed
    assert read_hidden(run_dir) == result.hidden


# --- The stock check notices when a trouble is left out ---


def problems_without(change: Callable[[RunResult], RunResult]) -> set[tuple[object, ...]]:
    result = change(run(everything_goes_wrong()))
    problems: Sequence[Mismatch] = reconcile(result.observed, result.hidden)
    return {(p.variant_id, p.day, p.ledger, p.expected, p.found) for p in problems}


def in_hidden(result: RunResult, **tables: object) -> RunResult:
    return replace(result, hidden=replace(result.hidden, **tables))


def in_observed(result: RunResult, **tables: object) -> RunResult:
    return replace(result, observed=replace(result.observed, **tables))


def test_a_loss_without_its_row_is_a_mismatch_of_the_shelf_only() -> None:
    assert problems_without(lambda r: in_hidden(r, losses=())) == {
        (SIZE_8, DAY_TWO, "physical", 8, 6)
    }


def test_a_receipt_error_without_its_row_is_a_mismatch_of_the_shelf() -> None:
    problems = problems_without(lambda r: in_hidden(r, receipt_errors=()))
    assert (SIZE_8, DAY_TWO, "physical", 7, 6) in problems
    # More was typed in than was ordered. Without the hidden row that looks like a wrong order.
    assert (SIZE_8, DAY_TWO, "orders", 5, 6) in problems
    assert {ledger for _, _, ledger, _, _ in problems} == {"physical", "orders"}


def test_a_return_without_its_row_or_put_back_when_it_was_not_is_a_mismatch() -> None:
    assert problems_without(lambda r: in_observed(r, returns=r.observed.returns[1:])) == {
        (SIZE_8, DAY_TWO, "physical", 5, 6),
        (SIZE_8, DAY_TWO, "recorded", 8, 9),
    }

    def all_restocked(result: RunResult) -> RunResult:
        rows = tuple(replace(row, restocked=True) for row in result.observed.returns)
        return in_observed(result, returns=rows)

    assert problems_without(all_restocked) == {
        (SIZE_9, DAY_THREE, "physical", 1, 0),
        (SIZE_9, DAY_THREE, "recorded", 1, 0),
    }


# --- Troubles drawn from a seed ---

SEED = 42
STORE = "store-0"


def days_from(first: date, count: int) -> tuple[BusinessDay, ...]:
    return business_days(FixtureStore(), first, count)


def drawn(store_id: str = STORE, seed: int = SEED, **switches: bool) -> DrawnTroubles:
    return DrawnTroubles(seed=seed, store_id=store_id, **switches)


def test_drawn_troubles_fit_the_interface_and_can_be_switched_off_one_by_one() -> None:
    troubles: Troubles = drawn(returns=False)
    (day,) = days_from(DAY_ONE, 1)
    shelf = {f"v{n}": 1000 for n in range(100)}
    box = [Delivery(f"po-{n}/final", f"po-{n}", SIZE_8, 5) for n in range(300)]

    assert troubles.return_visit("r1", day) is None
    assert troubles.losses_on(day, shelf)
    assert any(troubles.typed_units(d) != 5 for d in box)
    assert drawn().return_visit("r1", day) is not None
    assert drawn(shrinkage=False).losses_on(day, shelf) == ()
    assert all(drawn(receipt_errors=False).typed_units(d) == 5 for d in box)


def test_most_returns_can_be_sold_again_and_all_come_in_opening_hours() -> None:
    (day,) = days_from(DAY_ONE, 1)
    visits = [drawn().return_visit(f"r{n}", day) for n in range(4000)]
    share = sum(visit.sellable for visit in visits) / len(visits)
    assert SELLABLE_SHARE == 0.9
    assert abs(share - SELLABLE_SHARE) < 0.02
    open_for = day.closes_at - day.opens_at
    assert all(timedelta(0) <= visit.after_opening < open_for for visit in visits)
    assert min(v.after_opening for v in visits) < open_for / 20
    assert max(v.after_opening for v in visits) > open_for * 19 / 20
    assert {v.reason for v in visits if v.sellable} == {"unworn"}
    assert {v.reason for v in visits if not v.sellable} == {"worn", "damaged"}


def test_a_return_follows_from_the_seed_the_store_and_the_sale_and_nothing_else() -> None:
    (day,) = days_from(DAY_ONE, 1)
    troubles = drawn()
    names = [f"r{n}" for n in range(50)]
    first = [troubles.return_visit(name, day) for name in names]
    assert [troubles.return_visit(name, day) for name in reversed(names)] == first[::-1]
    assert len({visit.after_opening for visit in first}) > 45
    assert [drawn("store-1").return_visit(name, day) for name in names] != first
    assert [drawn(seed=43).return_visit(name, day) for name in names] != first


def test_losses_come_at_the_stores_own_rate_from_what_is_on_the_shelf() -> None:
    shelf = {f"v{n:02d}": 40 for n in range(50)} | {"empty": 0}
    days = days_from(DAY_ONE, 1000)
    troubles = drawn()
    losses = [loss for day in days for loss in troubles.losses_on(day, shelf)]
    expected = daily_loss_chance(SEED, STORE) * 2000 * len(days)
    assert expected > 50
    assert abs(sum(loss.units for loss in losses) - expected) < 4 * expected**0.5
    assert "empty" not in {loss.variant_id for loss in losses}
    assert {loss.cause for loss in losses} == set(LOSS_CAUSES)
    for day in days:
        assert all(
            day.opens_at <= loss.at < day.closes_at for loss in troubles.losses_on(day, shelf)
        )
    assert len({loss.at.time() for loss in losses}) > len(losses) / 2


def test_the_loss_chance_is_drawn_once_per_store_from_the_list() -> None:
    chances = Counter(daily_loss_chance(SEED, f"store-{n}") for n in range(200))
    assert set(chances) == set(LOSS_CHANCES)
    assert len(LOSS_CHANCES) > 1
    assert daily_loss_chance(SEED, STORE) == daily_loss_chance(SEED, STORE)


def test_each_day_has_its_own_losses_whatever_was_asked_before() -> None:
    shelf = {f"v{n:02d}": 500 for n in range(50)}
    days = days_from(DAY_ONE, 30)

    def lost(order: Sequence[BusinessDay]) -> dict[date, list[tuple[str, timedelta]]]:
        troubles = drawn()
        return {
            day.day: [(x.variant_id, x.at - day.opens_at) for x in troubles.losses_on(day, shelf)]
            for day in order
        }

    assert lost(days) == lost(days[::-1])
    seen = [tuple(rows) for rows in lost(days).values() if rows]
    assert len(set(seen)) == len(seen) > 10

    # Two stores with the same shelves and the same chance do not lose the same things.
    def what(store_id: str) -> list[list[str]]:
        return [[x.variant_id for x in drawn(store_id).losses_on(day, shelf)] for day in days]

    twin = next(
        f"store-{n}"
        for n in range(1, 50)
        if daily_loss_chance(SEED, f"store-{n}") == daily_loss_chance(SEED, STORE)
    )
    assert what(twin) != what(STORE)


def test_what_is_lost_of_one_variant_does_not_depend_on_the_stock_of_another() -> None:
    days = days_from(DAY_ONE, 60)
    full = {f"v{n:02d}": 500 for n in range(50)}
    half_empty = {v: 0 if v < "v25" else units for v, units in full.items()}

    def lost(shelf: Mapping[str, int]) -> list[Loss]:
        return [loss for day in days for loss in drawn().losses_on(day, shelf)]

    kept = [loss for loss in lost(full) if loss.variant_id >= "v25"]
    assert kept
    assert lost(half_empty) == kept


def test_about_three_deliveries_in_a_hundred_are_typed_in_wrong_by_one_or_two() -> None:
    boxes = [Delivery(f"po-{n}/final", f"po-{n}", SIZE_8, 6) for n in range(20_000)]
    typed = [drawn().typed_units(box) for box in boxes]
    off_by = Counter(units - 6 for units in typed)
    share = 1 - off_by[0] / len(boxes)
    assert RECEIPT_ERROR_CHANCE == 0.03
    assert abs(share - RECEIPT_ERROR_CHANCE) < 0.005
    assert set(off_by) == {-2, -1, 0, 1, 2}
    # It follows from the delivery alone.
    assert [drawn().typed_units(box) for box in reversed(boxes[:500])] == typed[:500][::-1]
    assert [drawn("store-1").typed_units(box) for box in boxes[:2000]] != typed[:2000]


def test_fewer_than_no_units_are_never_typed_and_no_goods_means_nothing_to_mistype() -> None:
    small = [Delivery(f"po-{n}/final", f"po-{n}", SIZE_8, 1) for n in range(20_000)]
    assert {drawn().typed_units(box) for box in small} == {0, 1, 2, 3}
    none = [replace(box, received=0, cancelled=1) for box in small]
    assert {drawn().typed_units(box) for box in none} == {0}


def test_the_settings_say_every_interim_value_and_only_for_what_is_on() -> None:
    settings = drawn().settings()
    assert set(settings) == {"returns", "shrinkage", "receipt_errors", "late_entries"}
    assert settings["returns"]["sellable_share"] == SELLABLE_SHARE
    assert settings["shrinkage"]["daily_loss_chance_per_unit"] == daily_loss_chance(SEED, STORE)
    assert settings["shrinkage"]["chances_drawn_from"] == list(LOSS_CHANCES)
    assert settings["shrinkage"]["causes"] == LOSS_CAUSES
    assert settings["receipt_errors"]["chance_per_delivery"] == RECEIPT_ERROR_CHANCE
    assert settings["receipt_errors"]["typed_wrong_by"] == [-2, -1, 1, 2]
    assert set(drawn(returns=False).settings()) == {"shrinkage", "receipt_errors", "late_entries"}
    everything_off = dict.fromkeys(settings, False)
    assert drawn(**everything_off).settings() == {}


def test_the_troubles_know_nothing_of_the_world() -> None:
    source = Path(troubles_module.__file__).read_text(encoding="utf-8")
    assert "simulate.world" not in source


def test_empty_hidden_and_observed_logs_have_the_new_tables() -> None:
    assert ObservedLog().returns == ()
    assert HiddenLog().losses == HiddenLog().receipt_errors == HiddenLog().return_reasons == ()
