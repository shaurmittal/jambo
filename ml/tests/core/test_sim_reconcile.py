"""The stock check: does every variant's closing stock follow from the day's events?

The rows come from small runs written by hand, so they add up to begin with. Each test then
breaks one thing and looks for exactly that in the answer.
"""

from collections.abc import Callable
from dataclasses import replace
from datetime import date, timedelta

import pytest
from sim_fixture import DAY_ONE, DAY_THREE, DAY_TWO, SIZE_8, SIZE_9, FixtureStore, at
from sim_fixture import two_size_store as plain_store

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import (
    Adjustment,
    Delivery,
    Evening,
    Morning,
    PlacedOrder,
    Request,
    ReturnVisit,
    StoreScenario,
    VariantInfo,
    Visible,
)
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.observations.hidden import WrongBox, WrongRing
from jambo_ml.simulate.observations.observed import ObservedReceipt
from jambo_ml.simulate.reconcile import Mismatch, reconcile

PRICE = 12000


class SmallOffice:
    """Orders 10 size 9s on day one. 4 come on day two. On day three 5 more, and 1 never will.

    It also counts the size 8s on day three. Size 9 only launches that day, so the first box
    comes in before the size is on sale.
    """

    def fresh(self) -> "SmallOffice":
        return self

    def morning(self, day: BusinessDay, visible: Visible) -> Morning:
        launched = [SIZE_8] if day.day < DAY_THREE else [SIZE_8, SIZE_9]
        boxes = {
            DAY_TWO: (Delivery("po-1/partial", "po-1", SIZE_9, 4),),
            DAY_THREE: (Delivery("po-1/final", "po-1", SIZE_9, 5, cancelled=1),),
        }
        return Morning(
            price_cents=dict.fromkeys(launched, PRICE),
            deliveries=boxes.get(day.day, ()),
            recounts=(SIZE_8,) if day.day == DAY_THREE else (),
        )

    def evening(self, day: BusinessDay, visible: Visible) -> Evening:
        order = PlacedOrder("po-1", SIZE_9, "supplier-1", 10, 5000, DAY_ONE, DAY_TWO)
        return Evening(cash_cents=0, payable_cents=0, orders=(order,) if day.day == DAY_ONE else ())


def small_store() -> StoreScenario:
    requests = [
        Request("r1", at(DAY_ONE, 11), SIZE_8),
        Request("r2", at(DAY_TWO, 11), SIZE_8),
        Request("r3", at(DAY_THREE, 11), SIZE_9),
    ]
    # Half an hour after the close it is still day two, on the store's calendar and in UTC.
    typo = Adjustment("typo", at(DAY_TWO, 18, 30), SIZE_8, 7, "typed after closing on day two")
    scenario = plain_store(
        size_8_units=6, size_9_units=0, days=3, requests=requests, adjustments=[typo]
    )

    def boot(variant_id: str, index: int, launch: date) -> VariantInfo:
        return VariantInfo(
            variant_id, "boot", "black", str(index), index, "supplier-1", launch, 5000, PRICE
        )

    return replace(
        scenario,
        back_office=SmallOffice(),
        launch_day={SIZE_9: DAY_THREE},
        variants=(boot(SIZE_8, 8, DAY_ONE), boot(SIZE_9, 9, DAY_THREE)),
    )


def run(*scenarios: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=1, scenarios=scenarios, code_revision="test")


def check(result: RunResult) -> tuple[Mismatch, ...]:
    return reconcile(result.observed, result.hidden)


def test_a_run_with_deliveries_sales_a_typo_and_a_recount_adds_up() -> None:
    result = run(small_store())
    # The case has to have something in it to be worth checking.
    assert [r.received_units for r in result.observed.receipts] == [4, 5]
    assert [a.delta_units for a in result.observed.adjustments] == [7, -7]
    assert {b.day for b in result.hidden.balances if b.variant_id == SIZE_9} == {DAY_THREE}
    assert check(result) == ()


def test_units_that_came_before_the_launch_are_in_the_first_closing_stock() -> None:
    # Before its launch a variant has no closing rows. What came in is carried to the first one.
    result = run(small_store())
    without = replace(result.observed, receipts=result.observed.receipts[1:])
    problems = reconcile(without, result.hidden)
    assert {(p.ledger, p.day, p.expected, p.found) for p in problems} == {
        ("physical", DAY_THREE, 4, 8),
        ("recorded", DAY_THREE, 4, 8),
    }
    assert {(p.store_id, p.variant_id) for p in problems} == {("store-0", SIZE_9)}


# --- A hand-written store has no opening tables ---


def test_a_store_without_opening_tables_needs_its_opening_units_given() -> None:
    scenario = plain_store(size_8_units=3, size_9_units=1, days=2)
    result = run(scenario)
    assert reconcile(result.observed, result.hidden, opening_units=scenario.opening_units) == ()
    wrong = {SIZE_8: 4, SIZE_9: 1}
    assert reconcile(result.observed, result.hidden, opening_units=wrong) == (
        Mismatch("store-0", SIZE_8, DAY_ONE, "physical", "does not add up", 1, 0),
        Mismatch("store-0", SIZE_8, DAY_ONE, "recorded", "does not add up", 1, 0),
    )
    with pytest.raises(ValueError, match="opening"):
        reconcile(result.observed, result.hidden)


def test_opening_units_are_refused_when_the_store_wrote_down_its_own() -> None:
    result = run(small_store())
    with pytest.raises(ValueError, match="opening"):
        reconcile(result.observed, result.hidden, opening_units={SIZE_8: 6, SIZE_9: 0})


def test_two_stores_in_one_log_are_refused() -> None:
    other = replace(small_store(), store=FixtureStore(store_id="store-1"))
    result = run(small_store(), other)
    with pytest.raises(ValueError, match="one store at a time"):
        check(result)
    for store_id in ("store-0", "store-1"):
        assert (
            reconcile(result.observed.for_store(store_id), result.hidden.for_store(store_id)) == ()
        )


# --- Broken in one way at a time ---


def problems_after(change: Callable[[RunResult], RunResult]) -> list[tuple[object, ...]]:
    problems = check(change(run(small_store())))
    return [(p.variant_id, p.day, p.ledger, p.problem, p.expected, p.found) for p in problems]


def in_observed(result: RunResult, **tables: object) -> RunResult:
    return replace(result, observed=replace(result.observed, **tables))


def in_hidden(result: RunResult, **tables: object) -> RunResult:
    return replace(result, hidden=replace(result.hidden, **tables))


def test_one_unit_missing_from_the_shelf_is_reported_once_and_not_again_the_next_day() -> None:
    def lose_one(result: RunResult) -> RunResult:
        return in_hidden(
            result,
            balances=tuple(
                replace(b, physical_units=b.physical_units - 1)
                if b.variant_id == SIZE_8 and b.day >= DAY_TWO
                else b
                for b in result.hidden.balances
            ),
        )

    assert problems_after(lose_one) == [(SIZE_8, DAY_TWO, "physical", "does not add up", 4, 3)]


def test_a_wrong_record_is_reported_apart_from_the_shelf() -> None:
    def misprint(result: RunResult) -> RunResult:
        *others, last = result.observed.snapshots
        return in_observed(
            result, snapshots=(*others, replace(last, recorded_units=last.recorded_units + 2))
        )

    assert problems_after(misprint) == [(SIZE_9, DAY_THREE, "recorded", "does not add up", 8, 10)]


def test_a_sale_that_moved_no_stock_is_reported_in_both_ledgers() -> None:
    def repeat_a_sale(result: RunResult) -> RunResult:
        return in_observed(result, sales=(*result.observed.sales, result.observed.sales[0]))

    assert problems_after(repeat_a_sale) == [
        (SIZE_8, DAY_ONE, "physical", "does not add up", 4, 5),
        (SIZE_8, DAY_ONE, "recorded", "does not add up", 4, 5),
    ]


def test_a_change_to_the_record_without_its_row_is_reported_in_the_record_only() -> None:
    # The typo was made after day two's close, so it belongs in day three's closing record.
    def forget_the_typo(result: RunResult) -> RunResult:
        return in_observed(result, adjustments=result.observed.adjustments[1:])

    assert problems_after(forget_the_typo) == [
        (SIZE_8, DAY_THREE, "recorded", "does not add up", -3, 4)
    ]


def test_cancelled_units_are_not_stock() -> None:
    def cancel_more(result: RunResult) -> RunResult:
        first, last = result.observed.receipts
        return in_observed(result, receipts=(first, replace(last, cancelled_units=0)))

    assert problems_after(cancel_more) == []


def test_fewer_than_no_units_on_the_shelf_is_reported() -> None:
    def oversell(result: RunResult) -> RunResult:
        # Everything still adds up, from a shelf that started with 6 fewer size 8s.
        def lower(rows: tuple[object, ...]) -> tuple[object, ...]:
            return tuple(
                replace(row, physical_units=row.physical_units - 6)
                if row.variant_id == SIZE_8
                else row
                for row in rows
            )

        hidden = result.hidden
        return in_hidden(
            result,
            balances=lower(hidden.balances),
            opening_balances=lower(hidden.opening_balances),
        )

    assert problems_after(oversell) == [
        (SIZE_8, DAY_ONE, "physical", "below zero", 0, -1),
        (SIZE_8, DAY_TWO, "physical", "below zero", 0, -2),
        (SIZE_8, DAY_THREE, "physical", "below zero", 0, -2),
    ]


def test_a_missing_closing_row_is_reported_and_the_next_day_still_adds_up() -> None:
    def lose_the_row(result: RunResult) -> RunResult:
        kept = [b for b in result.hidden.balances if (b.variant_id, b.day) != (SIZE_8, DAY_TWO)]
        return in_hidden(result, balances=tuple(kept))

    assert problems_after(lose_the_row) == [
        (SIZE_8, DAY_TWO, "physical", "no closing row", 4, None)
    ]


def receipts_after(
    change: Callable[[tuple[ObservedReceipt, ...]], tuple[ObservedReceipt, ...]],
) -> list[tuple[object, ...]]:
    return [
        problem
        for problem in problems_after(
            lambda result: in_observed(result, receipts=change(result.observed.receipts))
        )
        if problem[2] == "orders"
    ]


def test_a_delivery_applied_twice_is_reported() -> None:
    assert receipts_after(lambda rows: (*rows, rows[0])) == [
        (SIZE_9, DAY_TWO, "orders", "delivery po-1/partial applied twice", 1, 2),
        (SIZE_9, DAY_THREE, "orders", "more of po-1 came than was ordered", 10, 14),
    ]


def test_an_order_that_brings_more_than_was_ordered_is_reported() -> None:
    # 4 came and 5 came, and now 2 are cancelled: 11 units of an order for 10.
    assert receipts_after(lambda rows: (rows[0], replace(rows[1], cancelled_units=2))) == [
        (SIZE_9, DAY_THREE, "orders", "more of po-1 came than was ordered", 10, 11)
    ]


def test_a_delivery_nobody_ordered_is_reported() -> None:
    assert receipts_after(lambda rows: (rows[0], replace(rows[1], order_id="po-2"))) == [
        (SIZE_9, DAY_THREE, "orders", "more of po-2 came than was ordered", 0, 6)
    ]


# --- A sale that was rung up as another size ---


def rung_up_wrong(result: RunResult) -> RunResult:
    """The same days, but the till was told that the 8 of day one was a 9.

    The row of the sale and that of the return say 9, and so does the record: one 9 too few and one
    8 too many from the sale until the 9 is put back. The shelf is what it was, and the hidden row
    says why.
    """
    (sale,), (back,) = result.observed.sales, result.observed.returns
    off = {SIZE_8: 1, SIZE_9: -1}
    return in_hidden(
        in_observed(
            result,
            sales=(replace(sale, variant_id=SIZE_9),),
            returns=(replace(back, variant_id=SIZE_9),),
            snapshots=tuple(
                replace(row, recorded_units=row.recorded_units + off[row.variant_id])
                if row.day < DAY_THREE or not back.restocked
                else row
                for row in result.observed.snapshots
            ),
        ),
        wrong_rings=(
            WrongRing("run-1", "store-0", "r1", 99, sale.at, SIZE_8, SIZE_9, sale.event_id),
        ),
    )


def wrong_rings_after(
    change: Callable[[tuple[WrongRing, ...]], tuple[WrongRing, ...]], *, worn: bool = False
) -> list[tuple[object, ...]]:
    """What the check says of 2 of each size, an 8 sold on day one and brought back on day three."""
    scenario = replace(
        plain_store(
            size_8_units=2,
            size_9_units=2,
            days=3,
            requests=[Request("r1", at(DAY_ONE, 11), SIZE_8, return_after_days=2)],
        ),
        return_visits={"r1": ReturnVisit(timedelta(hours=2), sellable=not worn, reason="any")},
    )
    result = rung_up_wrong(run(scenario))
    result = in_hidden(result, wrong_rings=change(result.hidden.wrong_rings))
    problems = reconcile(result.observed, result.hidden, opening_units=scenario.opening_units)
    return [(p.variant_id, p.day, p.ledger, p.problem, p.expected, p.found) for p in problems]


# At the sale, and once more when it comes back. The record is not in it: it is as the till says.
NOT_EXPLAINED = [
    (SIZE_8, DAY_ONE, "physical", "does not add up", 2, 1),
    (SIZE_9, DAY_ONE, "physical", "does not add up", 1, 2),
    (SIZE_8, DAY_THREE, "physical", "does not add up", 1, 2),
    (SIZE_9, DAY_THREE, "physical", "does not add up", 3, 2),
]


def test_a_sale_rung_up_as_another_size_adds_up_with_its_hidden_row() -> None:
    assert wrong_rings_after(lambda rows: rows) == []
    # One that comes back worn goes back on neither.
    assert wrong_rings_after(lambda rows: rows, worn=True) == []


def test_without_its_hidden_row_it_is_reported_for_both_sizes() -> None:
    assert wrong_rings_after(lambda rows: ()) == NOT_EXPLAINED


@pytest.mark.parametrize("wrong", [{"bought": SIZE_9}, {"rung_up": SIZE_8}])
def test_a_hidden_row_that_names_the_wrong_size_is_reported(wrong: dict[str, str]) -> None:
    assert wrong_rings_after(lambda rows: (replace(rows[0], **wrong),)) == NOT_EXPLAINED


def test_a_hidden_row_the_wrong_way_round_is_reported_twice_as_far_off() -> None:
    turned = wrong_rings_after(lambda rows: (replace(rows[0], bought=SIZE_9, rung_up=SIZE_8),))
    assert [(*row[:4], row[5] - row[4]) for row in turned] == [
        (SIZE_8, DAY_ONE, "physical", "does not add up", -2),
        (SIZE_9, DAY_ONE, "physical", "does not add up", 2),
        (SIZE_8, DAY_THREE, "physical", "does not add up", 2),
        (SIZE_9, DAY_THREE, "physical", "does not add up", -2),
    ]


def test_a_hidden_row_of_a_sale_that_is_not_there_is_reported_and_explains_nothing() -> None:
    lost = wrong_rings_after(lambda rows: (replace(rows[0], observed_event_id="no-such-sale"),))
    no_sale = (SIZE_9, DAY_ONE, "physical", "no sale no-such-sale was rung up wrong", 1, 0)
    assert sorted(lost, key=str) == sorted([*NOT_EXPLAINED, no_sale], key=str)
    # Also beside the right one, where every unit is explained.
    both = wrong_rings_after(
        lambda rows: (*rows, replace(rows[0], observed_event_id="no-such-sale"))
    )
    assert both == [no_sale]


def test_the_same_hidden_row_twice_is_reported() -> None:
    assert wrong_rings_after(lambda rows: rows * 2) != []


# --- A pair in the box of another size ---


def wrong_boxes_after(rows: tuple[WrongBox, ...]) -> list[tuple[object, ...]]:
    """What the check says of 2 of each size and no shopper, with an 8 in the box of a 9 since the
    afternoon of day two."""
    scenario = plain_store(size_8_units=2, size_9_units=2, days=3, requests=[])
    result = run(scenario)
    off = {SIZE_8: -1, SIZE_9: 1}
    balances = tuple(
        row
        if row.day == DAY_ONE
        else replace(row, physical_units=row.physical_units + off[row.variant_id])
        for row in result.hidden.balances
    )
    result = in_hidden(result, balances=balances, wrong_boxes=rows)
    problems = reconcile(result.observed, result.hidden, opening_units=scenario.opening_units)
    return [(p.variant_id, p.day, p.ledger, p.problem, p.expected, p.found) for p in problems]


AN_8_IN_A_9 = WrongBox("run-1", "store-0", "r1", 99, at(DAY_TWO, 15), SIZE_8, SIZE_9)


def test_a_pair_in_the_box_of_another_size_adds_up_with_its_hidden_row() -> None:
    assert wrong_boxes_after((AN_8_IN_A_9,)) == []


@pytest.mark.parametrize(
    ("rows", "off"),
    [
        ((), 1),
        ((replace(AN_8_IN_A_9, pair=SIZE_9, box=SIZE_8),), 2),
        ((AN_8_IN_A_9, AN_8_IN_A_9), -1),
    ],
    ids=["missing", "the wrong way round", "twice"],
)
def test_a_hidden_row_of_a_box_that_is_not_right_is_reported_for_both_sizes(
    rows: tuple[WrongBox, ...], off: int
) -> None:
    said = [(*row[:4], row[5] - row[4]) for row in wrong_boxes_after(rows)]
    assert said == [
        (SIZE_8, DAY_TWO, "physical", "does not add up", -off),
        (SIZE_9, DAY_TWO, "physical", "does not add up", off),
    ]


def test_a_hidden_row_of_a_box_on_the_wrong_day_is_reported_on_both_days() -> None:
    early = replace(AN_8_IN_A_9, at=at(DAY_ONE, 15))
    assert {row[1] for row in wrong_boxes_after((early,))} == {DAY_ONE, DAY_TWO}
