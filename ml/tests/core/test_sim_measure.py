"""What is in a run: worked out by hand for small runs, and checked on generated ones."""

import json
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, fields, replace
from datetime import date, timedelta
from pathlib import Path
from statistics import median
from zoneinfo import ZoneInfo

import pytest
from sim_fixture import DAY_ONE, SIZE_8, SIZE_9, FixtureStore, at
from test_sim_weekly import SIZE_10, boot_store, buy, in_days, run, save

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import Adjustment, DayDemand, Request, StoreScenario
from jambo_ml.simulate.core.run import RunResult
from jambo_ml.simulate.measure import (
    Buying,
    Cash,
    Counts,
    DeferredOrders,
    DemandGroup,
    MonthOfRequests,
    OpeningStockMeasures,
    Returns,
    RunMeasures,
    SizeShare,
    StockErrors,
    Stockouts,
    UnmetReason,
    Variation,
    measure_run,
)
from jambo_ml.simulate.observations.hidden import DeferredOrder, ReceiptError, StockLoss
from jambo_ml.simulate.observations.observed import (
    CashBalance,
    ObservedAdjustment,
    ObservedLog,
    ObservedOrder,
    ObservedReceipt,
    ObservedReturn,
)
from jambo_ml.simulate.storage.parquet import read_hidden, read_observed, run_to_disk, write_run


def recount(name: str, day: date, delta: int, variant_id: str = SIZE_8) -> Adjustment:
    """A change to the record at 3 PM. The shelf does not change."""
    return Adjustment(name, at(day, 15), variant_id, delta, cause="typing mistake")


def with_recounts(scenario: StoreScenario, *recounts: Adjustment) -> StoreScenario:
    return replace(scenario, adjustments=recounts)


def variation(rows: Sequence[Variation], measure: str) -> Variation:
    (row,) = [row for row in rows if row.measure == measure]
    return row


# --- Rows written by hand ---
#
# The tests below take the rows of a small run and put rows of their own next to them, or
# change some. So the right answer can be worked out by reading the test, and it does not
# depend on how the simulator makes returns, orders or mistakes.


def add_rows(result: RunResult, *rows: object) -> RunResult:
    """The run with more rows. Each one goes to the table that holds its kind."""
    observed, hidden = result.observed, result.hidden
    for number, row in enumerate(rows):
        table = TABLE_OF[type(row)]
        in_place = replace(row, event_id=row.event_id or f"{table}-{number}", sequence=number)
        if table in {field.name for field in fields(ObservedLog)}:
            observed = replace(observed, **{table: (*getattr(observed, table), in_place)})
        else:
            hidden = replace(hidden, **{table: (*getattr(hidden, table), in_place)})
    return replace(result, observed=observed, hidden=hidden)


TABLE_OF = {
    ObservedReturn: "returns",
    ObservedAdjustment: "adjustments",
    ObservedOrder: "purchase_orders",
    ObservedReceipt: "receipts",
    CashBalance: "cash",
    StockLoss: "losses",
    ReceiptError: "receipt_errors",
    DeferredOrder: "deferred_orders",
}


def seen(kind: type, day: int, store_id: str = "store-0", **values: object) -> object:
    """An observed row, written at noon on the day with this number (0 is the first)."""
    noon = at(in_days(day), 12)
    common = {"event_id": "", "sequence": 0, "at": noon, "available_at": noon, "day": in_days(day)}
    return kind(run_id="run-1", store_id=store_id, **(common | values))


def came_back(cents: int, restocked: bool, store_id: str = "store-0") -> object:
    return seen(
        ObservedReturn,
        5,
        store_id,
        sale_id="a sale",
        variant_id=SIZE_8,
        refund_cents=cents,
        restocked=restocked,
    )


def counted(delta: int) -> object:
    return seen(ObservedAdjustment, 3, variant_id=SIZE_8, delta_units=delta)


def ordered(name: str, day: int, promised: int, units: int, store_id: str = "store-0") -> object:
    return seen(
        ObservedOrder,
        day,
        store_id,
        order_id=name,
        variant_id=SIZE_8,
        supplier_id="supplier-1",
        units=units,
        unit_cost_cents=5000,
        promised_day=in_days(promised),
    )


def box(order: str, day: int, units: int, cancelled: int = 0, **changes: object) -> object:
    return seen(
        ObservedReceipt,
        day,
        delivery_id=f"{order}/{day}",
        order_id=order,
        variant_id=SIZE_8,
        received_units=units,
        cancelled_units=cancelled,
        **changes,
    )


def in_the_bank(store_id: str, day: int, cents: int) -> object:
    return seen(CashBalance, day, store_id, cash_cents=cents, payable_cents=77)


def lost(units: int) -> object:
    return StockLoss(
        "run-1", "store-0", "", 0, at(DAY_ONE, 12), DAY_ONE, SIZE_8, units, cause="theft"
    )


def mistyped(receipt: str, true: int, typed: int) -> object:
    return ReceiptError(
        "run-1", "store-0", "", 0, at(DAY_ONE, 12), SIZE_8, receipt, true, typed_units=typed
    )


def put_off(day: int, variant_id: str = SIZE_8, store_id: str = "store-0") -> object:
    evening = in_days(day)
    return DeferredOrder("run-1", store_id, "", 0, at(evening, 18), evening, variant_id)


def with_closes(
    result: RunResult, closes: Mapping[tuple[str, int], tuple[int, int]], store_id: str = "store-0"
) -> RunResult:
    """Other closing units, as (record, shelf), by variant and day. Day -1 is the opening."""

    def change(rows: Sequence[object], column: str, place: int, opening: bool) -> tuple:
        return tuple(
            replace(row, **{column: closes[key][place]})
            if row.store_id == store_id
            and (key := (row.variant_id, -1 if opening else (row.day - DAY_ONE).days)) in closes
            else row
            for row in rows
        )

    observed, hidden = result.observed, result.hidden
    return replace(
        result,
        observed=replace(
            observed,
            snapshots=change(observed.snapshots, "recorded_units", 0, opening=False),
            opening_stock=change(observed.opening_stock, "recorded_units", 0, opening=True),
        ),
        hidden=replace(
            hidden,
            balances=change(hidden.balances, "physical_units", 1, opening=False),
            opening_balances=change(hidden.opening_balances, "physical_units", 1, opening=True),
        ),
    )


def four_sales_and_one_shopper_too_many(days: int = 7, **changes: object) -> StoreScenario:
    """Five shoppers want size 8 on Monday and there are four."""
    shoppers = [buy(f"r{n}", DAY_ONE, hour=11 + n) for n in range(5)]
    return boot_store(days=days, units=(4, 5), requests=shoppers, **changes)


def group(measures: RunMeasures, name: str) -> DemandGroup:
    (found,) = [g for g in measures.hidden.demand_groups if g.requests_per_28_days == name]
    return found


@pytest.fixture
def shortage(tmp_path: Path) -> RunMeasures:
    """Three shoppers want size 8 on Monday, there is one of each size, and a week goes by."""
    return measure_run(save(tmp_path, boot_store(days=7)))


@pytest.fixture(scope="module")
def generated(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return run_to_disk(
        run_id="generated",
        seed=42,
        # Store 3 is short of money in its first month and puts orders off.
        scenarios=[world_store(42, index, date(2026, 1, 5), 28) for index in (1, 2, 3)],
        root=tmp_path_factory.mktemp("runs"),
    )


# --- The size of the run ---


def test_the_run_is_counted(shortage: RunMeasures) -> None:
    assert (shortage.run_id, shortage.stores, shortage.days) == ("run-1", 1, 7)
    observed, hidden = shortage.observed, shortage.hidden
    assert (observed.variants_listed, observed.variants_on_offer) == (2, 2)
    assert observed.units_sold == 2
    assert observed.paid_cents == {"CAD": 24000}
    assert hidden.requests == 3


def test_money_in_different_currencies_is_never_added_up(tmp_path: Path) -> None:
    american = FixtureStore("store-1", currency="USD")
    measures = measure_run(save(tmp_path, boot_store(days=7), boot_store(days=7, store=american)))
    assert measures.observed.paid_cents == {"CAD": 24000, "USD": 24000}
    assert [store.observed.paid_cents for store in measures.by_store] == [
        {"CAD": 24000},
        {"USD": 24000},
    ]


# --- Periods with no sales ---


def test_days_and_weeks_without_a_sale_are_a_share_of_those_on_offer(tmp_path: Path) -> None:
    # Two sizes for 14 days, and a size 10 from day 12 on: 28 + 3 variant-days. Two had a sale.
    scenario = boot_store(days=14, size_10_launch=in_days(11), size_10_style="clog")
    observed = measure_run(save(tmp_path, scenario)).observed
    assert (observed.variant_days, observed.variant_days_without_a_sale) == (31, 29)
    assert observed.zero_sales_day_share == pytest.approx(29 / 31)
    # The boot has two weeks and sold in the first. The clog has the week it launched in.
    assert (observed.style_color_weeks, observed.style_color_weeks_without_a_sale) == (3, 2)
    assert observed.zero_sales_week_share == pytest.approx(2 / 3)


def test_two_sales_of_one_variant_on_one_day_are_one_day_with_a_sale(tmp_path: Path) -> None:
    requests = [buy("r1", DAY_ONE, hour=11), buy("r2", DAY_ONE, hour=12)]
    scenario = boot_store(days=7, units=(5, 5), requests=requests)
    observed = measure_run(save(tmp_path, scenario)).observed
    assert observed.units_sold == 2
    assert observed.variant_days_without_a_sale == 13


def test_a_product_that_is_listed_but_never_launched_is_not_on_offer(tmp_path: Path) -> None:
    scenario = boot_store(days=7, size_10_launch=in_days(30))
    observed = measure_run(save(tmp_path, scenario)).observed
    assert (observed.variants_listed, observed.variants_on_offer) == (3, 2)
    assert observed.variant_days == 14


# --- Empty shelves ---


def test_a_shelf_that_empties_and_stays_empty_is_one_long_stockout(shortage: RunMeasures) -> None:
    both_sizes_all_week = Stockouts(
        variant_days=14,
        empty_variant_days=14,
        empty_share=1.0,
        stockouts=2,
        median_days=7.0,
        mean_days=7.0,
        longest_days=7,
        still_empty_at_the_end=2,
    )
    assert shortage.hidden.stockouts == both_sizes_all_week
    assert shortage.observed.stockouts == both_sizes_all_week


def test_a_stockout_ends_when_units_are_back_and_the_next_one_is_counted_apart(
    tmp_path: Path,
) -> None:
    # The record of size 8 goes 0, 1, 0, 1, 0, 0, 0 over the week. Size 9 always has one.
    scenario = with_recounts(
        boot_store(days=7, units=(0, 1), requests=[]),
        recount("a1", in_days(1), +1),
        recount("a2", in_days(2), -1),
        recount("a3", in_days(3), +1),
        recount("a4", in_days(4), -1),
    )
    assert measure_run(save(tmp_path, scenario)).observed.stockouts == Stockouts(
        variant_days=14,
        empty_variant_days=5,
        empty_share=5 / 14,
        stockouts=3,
        median_days=1.0,
        mean_days=pytest.approx(5 / 3),
        longest_days=3,
        still_empty_at_the_end=1,
    )


def test_the_truth_and_the_record_are_measured_apart(tmp_path: Path) -> None:
    # Both shelves are empty from Monday on, but someone typed in three size 8s too many.
    scenario = with_recounts(boot_store(days=7), recount("a1", DAY_ONE, +3))
    measures = measure_run(save(tmp_path, scenario))
    assert measures.hidden.stockouts.empty_share == 1.0
    assert measures.observed.stockouts.empty_share == 0.5


def test_a_record_below_zero_counts_as_empty(tmp_path: Path) -> None:
    scenario = with_recounts(
        boot_store(days=7, units=(1, 1), requests=[]), recount("a1", DAY_ONE, -2)
    )
    measures = measure_run(save(tmp_path, scenario))
    assert measures.observed.stockouts.empty_variant_days == 7
    assert measures.hidden.stockouts.empty_variant_days == 0
    assert measures.hidden.stockouts.stockouts == 0
    assert measures.hidden.stockouts.longest_days is None


# --- What shoppers wanted ---


def test_one_of_three_switches_one_leaves_and_two_miss_their_first_choice(
    shortage: RunMeasures,
) -> None:
    hidden = shortage.hidden
    assert (hidden.substitutions, hidden.walk_aways, hidden.unmet_first_choices) == (1, 1, 2)
    assert hidden.substitution_rate == pytest.approx(1 / 3)
    assert hidden.walk_away_rate == pytest.approx(1 / 3)
    assert hidden.unmet_first_choice_share == pytest.approx(2 / 3)


def test_switching_and_leaving_are_not_mixed_up(tmp_path: Path) -> None:
    shoppers = [Request(f"r{n}", at(DAY_ONE, 11 + n), SIZE_8, (SIZE_9,)) for n in range(4)]
    scenario = boot_store(days=7, units=(0, 3), requests=shoppers)
    hidden = measure_run(save(tmp_path, scenario)).hidden
    assert (hidden.substitutions, hidden.walk_aways) == (3, 1)
    assert (hidden.substitution_rate, hidden.walk_away_rate) == (0.75, 0.25)


@dataclass(frozen=True)
class FourVisitsADay:
    """Four people come in every day and one of them asks for a size 8."""

    def requests_for(self, day: BusinessDay, discount_bps: Mapping[str, int]) -> DayDemand:
        return DayDemand(4, (Request(f"{day.day}/visit-1", day.opens_at, SIZE_8),))


def test_conversion_is_the_share_of_visitors_who_ask_for_something(tmp_path: Path) -> None:
    # The request handed in by hand came with no visit, so it is not part of the share.
    scenario = replace(
        boot_store(days=7, requests=[buy("by-hand", DAY_ONE)]), demand=FourVisitsADay()
    )
    hidden = measure_run(save(tmp_path, scenario)).hidden
    assert (hidden.visits, hidden.requests) == (28, 8)
    assert hidden.conversion == 0.25


# --- A share of nothing ---


def test_a_share_with_nothing_to_divide_by_is_none_and_not_zero(tmp_path: Path) -> None:
    measures = measure_run(save(tmp_path, boot_store(days=7, requests=[])))
    hidden, observed = measures.hidden, measures.observed
    assert hidden.requests == 0
    # Nobody counted the visits, which is not the same as nobody coming in.
    assert hidden.visits is None
    assert hidden.conversion is None
    assert hidden.substitution_rate is None
    assert hidden.walk_away_rate is None
    assert hidden.unmet_first_choice_share is None
    (store,) = measures.by_store
    assert store.observed.best_size_share is None
    assert [size.share for size in store.observed.sizes] == [None, None]
    assert observed.stockouts.median_days is None
    # Here there is something to divide by, and the answer really is 0 or 1.
    assert observed.stockouts.empty_share == 0.0
    assert observed.zero_sales_day_share == 1.0


# --- Sizes ---


def test_sizes_are_listed_from_small_to_large_and_not_by_their_labels(tmp_path: Path) -> None:
    requests = [
        buy("r1", DAY_ONE, SIZE_8),
        buy("r2", DAY_ONE, SIZE_9),
        buy("r3", DAY_ONE, SIZE_9, hour=13),
        buy("r4", DAY_ONE, SIZE_10),
    ]
    scenario = boot_store(days=7, units=(5, 5), requests=requests, size_10_launch=DAY_ONE)
    (store,) = measure_run(save(tmp_path, scenario)).by_store
    assert store.observed.sizes == (
        SizeShare(size_index=0, size="8", units=1, share=0.25),
        SizeShare(size_index=1, size="9", units=2, share=0.5),
        SizeShare(size_index=2, size="10", units=1, share=0.25),
    )
    assert store.observed.best_size_share == 0.5


def test_a_size_that_never_sold_is_listed_with_zero(tmp_path: Path) -> None:
    scenario = boot_store(days=7, units=(5, 5), requests=[buy("r1", DAY_ONE, SIZE_9)])
    (store,) = measure_run(save(tmp_path, scenario)).by_store
    assert [(size.size, size.units, size.share) for size in store.observed.sizes] == [
        ("8", 0, 0.0),
        ("9", 1, 1.0),
    ]


def test_sizes_are_not_added_up_across_stores(tmp_path: Path) -> None:
    # The first size of a clothing store and of a shoe store have nothing in common.
    stores = [boot_store(days=7, store=FixtureStore(f"store-{n}")) for n in range(2)]
    measures = measure_run(save(tmp_path, *stores))
    assert measures.observed.sizes == ()
    assert measures.observed.best_size_share is None
    assert variation(measures.observed_variation, "best_size_share").median == 0.5


# --- What came back ---


def test_returns_are_a_share_of_the_sales_and_not_of_the_requests(tmp_path: Path) -> None:
    result = add_rows(
        run(four_sales_and_one_shopper_too_many()),
        came_back(12000, restocked=True),
        came_back(9000, restocked=False),
        came_back(500, restocked=True),
    )
    measures = measure_run(write_run(result, tmp_path))
    assert measures.observed.units_sold == 4
    assert measures.hidden.requests == 5
    assert measures.observed.returns == Returns(
        returns=3,
        returned_share=0.75,
        restocked=2,
        restocked_share=pytest.approx(2 / 3),
        refund_cents={"CAD": 21500},
    )


def test_refunds_in_different_currencies_are_never_added_up(tmp_path: Path) -> None:
    american = FixtureStore("store-1", currency="USD")
    result = add_rows(
        run(boot_store(days=7), boot_store(days=7, store=american)),
        came_back(12000, restocked=True),
        came_back(700, restocked=True, store_id="store-1"),
    )
    measures = measure_run(write_run(result, tmp_path))
    assert measures.observed.returns.refund_cents == {"CAD": 12000, "USD": 700}
    assert "| Money refunded, CAD | 120.00 |" in measures.to_markdown()
    assert "| Money refunded, USD | 7.00 |" in measures.to_markdown()


# --- Counting the shelf ---


def test_units_corrected_up_and_down_are_kept_apart(tmp_path: Path) -> None:
    result = add_rows(run(boot_store(days=7)), *(counted(delta) for delta in (2, 0, -3, -1, 0)))
    assert measure_run(write_run(result, tmp_path)).observed.counts == Counts(
        counts=5, found_a_difference=3, units_added=2, units_taken_off=4
    )


# --- Buying ---


def a_few_orders() -> list[object]:
    return [
        # In two boxes, the first after 9 days where 7 were promised, and the rest cancelled.
        ordered("a", 0, promised=7, units=10),
        box("a", 12, 2, cancelled=2),
        box("a", 9, 6),
        # Word that it will take longer, and then the goods: 4 days instead of 3.
        ordered("b", 1, promised=4, units=5),
        box("b", 3, 0),
        box("b", 5, 5),
        # Cancelled in full, and not here yet. Neither ever brought a unit.
        ordered("c", 2, promised=16, units=6),
        box("c", 8, 0, cancelled=6),
        ordered("d", 3, promised=23, units=8),
        # On time: 1 day.
        ordered("e", 0, promised=1, units=1),
        box("e", 1, 1),
    ]


def test_orders_are_followed_until_their_first_box(tmp_path: Path) -> None:
    result = add_rows(run(boot_store(days=14)), *a_few_orders())
    assert measure_run(write_run(result, tmp_path)).observed.buying == Buying(
        order_lines=5,
        units_ordered=30,
        units_received=14,
        units_cancelled=8,
        never_received=2,
        never_received_share=0.4,
        # Over a, b and e only: 9, 4 and 1 days, where 7, 3 and 1 were promised.
        median_wait_days=4.0,
        median_promised_days=3.0,
    )


def test_the_median_wait_of_a_run_is_over_all_its_order_lines(tmp_path: Path) -> None:
    other = FixtureStore("store-1")
    result = add_rows(
        run(boot_store(days=14), boot_store(days=14, store=other)),
        *a_few_orders(),
        ordered("a", 0, promised=13, units=1, store_id="store-1"),
        box("a", 11, 1, store_id="store-1"),
    )
    measures = measure_run(write_run(result, tmp_path))
    # 1, 4, 9 and 11 days. The two stores by themselves have medians of 4 and 11. Both have an
    # order called a, and each one's boxes belong to its own.
    assert measures.observed.buying.median_wait_days == 6.5
    assert measures.observed.buying.median_promised_days == 5.0
    assert [s.observed.buying.median_wait_days for s in measures.by_store] == [4.0, 11.0]


# --- Orders put off for lack of money ---


def two_stores_short_of_money() -> RunResult:
    """Store 0 puts off three lines on two evenings, and store 1 one line. Each week has 7."""
    result = run(boot_store(days=7), boot_store(days=7, store=FixtureStore("store-1")))
    return add_rows(
        result,
        put_off(1, SIZE_8),
        put_off(1, SIZE_9),
        put_off(4, SIZE_8),
        ordered("a", 2, promised=9, units=12),
        put_off(4, SIZE_8, "store-1"),
        *(ordered(name, 3, promised=9, units=5, store_id="store-1") for name in "abc"),
    )


def test_orders_put_off_are_counted_in_lines_in_evenings_and_as_a_share(tmp_path: Path) -> None:
    measures = measure_run(write_run(two_stores_short_of_money(), tmp_path))
    assert [store.hidden.deferred_orders for store in measures.by_store] == [
        DeferredOrders(
            lines_put_off=3,
            lines_ordered=1,
            put_off_share=0.75,  # of the four lines the owner wanted, whatever their units
            evenings_with_a_line_put_off=2,
            evenings=7,
        ),
        DeferredOrders(1, 3, 0.25, 1, 7),
    ]
    # Day 4 is in both stores, and counts once for each: it was a bad evening for two owners.
    assert measures.hidden.deferred_orders == DeferredOrders(4, 4, 0.5, 3, 14)

    saved = json.loads(measures.to_json())
    assert saved["hidden"]["deferred_orders"] == {
        "lines_put_off": 4,
        "lines_ordered": 4,
        "put_off_share": 0.5,
        "evenings_with_a_line_put_off": 3,
        "evenings": 14,
    }
    assert saved["by_store"][0]["hidden"]["deferred_orders"]["lines_put_off"] == 3
    assert "deferred_orders" not in saved["observed"]


def test_orders_put_off_have_a_section_with_a_row_for_every_store(tmp_path: Path) -> None:
    text = measure_run(write_run(two_stores_short_of_money(), tmp_path)).to_markdown()
    _, after = text.split("### Orders put off for lack of money (hidden)")
    rows = [line for line in after.split("###")[0].splitlines() if line.startswith("| ")]
    assert rows[1:] == [
        "| All stores | 4 | 4 | 50.0% | 3 of 14 |",
        "| store-0 | 3 | 1 | 75.0% | 2 of 7 |",
        "| store-1 | 1 | 3 | 25.0% | 1 of 7 |",
    ]


def test_a_store_that_wanted_no_order_has_no_share_of_them_put_off(tmp_path: Path) -> None:
    measures = measure_run(save(tmp_path, boot_store(days=7)))
    assert measures.hidden.deferred_orders == DeferredOrders(0, 0, None, 0, 7)
    assert "| store-0 | 0 | 0 | nothing to measure | 0 of 7 |" in measures.to_markdown()


@pytest.mark.parametrize(
    "missing", [("hidden", "deferred_orders"), ("observed", "purchase_orders")], ids=str
)
def test_an_older_run_does_not_know_what_was_put_off(
    tmp_path: Path, missing: tuple[str, str]
) -> None:
    run_dir = without(write_run(two_stores_short_of_money(), tmp_path), missing)
    measures = measure_run(run_dir)
    assert measures.hidden.deferred_orders is None
    assert "Orders put off" not in measures.to_markdown()


def test_the_orders_are_known_also_when_the_receipts_are_not(tmp_path: Path) -> None:
    run_dir = without(write_run(two_stores_short_of_money(), tmp_path), ("observed", "receipts"))
    assert measure_run(run_dir).hidden.deferred_orders == DeferredOrders(4, 4, 0.5, 3, 14)


# --- Discounts ---


def test_the_discounted_share_is_of_units_sold(tmp_path: Path) -> None:
    result = run(four_sales_and_one_shopper_too_many())
    first, *others = result.observed.sales
    sales = (replace(first, discount_bps=2500), *others)
    result = replace(result, observed=replace(result.observed, sales=sales))
    observed = measure_run(write_run(result, tmp_path)).observed
    assert observed.units_sold_at_a_discount == 1
    assert observed.discounted_share == 0.25


# --- Money in the bank ---


def test_cash_is_added_over_stores_but_never_over_currencies(tmp_path: Path) -> None:
    stores = [
        FixtureStore("store-0"),
        FixtureStore("store-1"),
        FixtureStore("store-2", currency="USD"),
    ]
    result = add_rows(
        run(*(boot_store(days=7, store=store) for store in stores)),
        # The rows of the first store are not in the order of their days.
        *(in_the_bank("store-0", day, cents) for day, cents in ((2, 900), (1, -200), (0, 500))),
        *(in_the_bank("store-1", day, cents) for day, cents in ((0, 1000), (1, 1100), (2, 1200))),
        *(in_the_bank("store-2", day, cents) for day, cents in ((0, 60), (1, 50), (2, 70))),
    )
    measures = measure_run(write_run(result, tmp_path))
    # The lowest is the worst evening of any one store. First and last are the stores together.
    assert measures.observed.cash == {
        "CAD": Cash(lowest_cents=-200, first_cents=1500, last_cents=2100),
        "USD": Cash(lowest_cents=50, first_cents=60, last_cents=70),
    }
    assert measures.by_store[1].observed.cash == {"CAD": Cash(1000, 1000, 1200)}
    assert "| Lowest cash, CAD | -2.00 |" in measures.to_markdown()


# --- Where the record and the shelf come apart ---


def test_losses_wrong_receipts_and_ghost_stock(tmp_path: Path) -> None:
    result = with_closes(
        run(four_sales_and_one_shopper_too_many()),
        {
            **{(SIZE_8, day): (0, 0) for day in range(7)},
            **{(SIZE_9, day): (5, 5) for day in range(7)},
            (SIZE_8, 0): (3, 2),
            (SIZE_8, 1): (1, 0),  # the only ghost: something on the record, nothing there
            (SIZE_8, 2): (0, 2),
            (SIZE_8, 3): (-1, 0),
        },
    )
    result = add_rows(
        result,
        lost(2),
        lost(1),
        # Four deliveries. The last one brought nothing. The third did, and nobody typed it in.
        box("a", 1, 6, event_id="right"),
        box("b", 1, 5, event_id="one-too-many"),
        box("c", 1, 0, event_id="forgotten"),
        box("d", 1, 0, cancelled=3, event_id="only-a-message"),
        mistyped("one-too-many", true=4, typed=5),
        mistyped("forgotten", true=1, typed=0),
    )
    assert measure_run(write_run(result, tmp_path)).hidden.stock_errors == StockErrors(
        units_lost=3,
        lost_share=0.75,  # of the four units sold
        wrong_deliveries=2,
        wrong_delivery_share=pytest.approx(2 / 3),
        disagreeing_variant_days=4,
        disagreeing_share=pytest.approx(4 / 14),
        ghost_variant_days=1,
        ghost_share=pytest.approx(1 / 14),
    )


# --- Shoppers who were let down by a wrong record ---


def test_only_a_shelf_that_was_empty_the_evening_before_is_ghost_stock(tmp_path: Path) -> None:
    # There is no size 8 on any day, and plenty of size 9.
    shoppers = [buy(f"r{day}", in_days(day)) for day in (0, 2, 3, 4)]
    shoppers.append(buy("r5", in_days(5), SIZE_9))
    result = with_closes(
        run(boot_store(days=7, units=(0, 5), requests=shoppers)),
        {
            (SIZE_8, -1): (1, 0),  # the opening, before day 0: ghost stock
            (SIZE_8, 1): (1, 1),  # before day 2: a real unit, sold or stolen before noon
            (SIZE_8, 2): (2, 0),  # before day 3: ghost stock
            (SIZE_8, 3): (0, 0),  # before day 4: the record knew
            (SIZE_9, 4): (3, 0),  # before day 5: ghost stock, but a box came and it was sold
        },
    )
    hidden = measure_run(write_run(result, tmp_path)).hidden
    assert (hidden.requests, hidden.unmet_first_choices) == (5, 4)
    assert hidden.unmet_with_stock_on_record == 3
    assert hidden.unmet_with_stock_on_record_share == 0.6
    assert hidden.unmet_on_ghost_stock == 2
    assert hidden.unmet_on_ghost_stock_share == 0.4


def test_the_evening_before_goes_by_the_stores_own_calendar(tmp_path: Path) -> None:
    zone = "America/Los_Angeles"
    store = FixtureStore(timezone=zone, close_hour=21)
    # 8 PM on day 1 in Los Angeles is already day 2 in UTC.
    evening = Request("late", at(in_days(1), 20, timezone=zone), SIZE_8)
    result = run(boot_store(days=7, units=(0, 1), requests=[evening], store=store))
    before, after = {(SIZE_8, 0): (1, 0)}, {(SIZE_8, 1): (1, 0)}
    for name, closes, expected in (("before", before, 1), ("after", after, 0)):
        run_dir = write_run(with_closes(result, closes), tmp_path / name)
        assert measure_run(run_dir).hidden.unmet_on_ghost_stock == expected


def test_a_launch_has_no_evening_before_and_is_not_counted(tmp_path: Path) -> None:
    launch = in_days(3)
    shoppers = [buy("r1", launch, SIZE_10), buy("r2", launch, SIZE_10, hour=13)]
    scenario = boot_store(days=7, requests=shoppers, size_10_launch=launch)
    hidden = measure_run(save(tmp_path, scenario)).hidden
    assert hidden.unmet_first_choices == 1
    assert hidden.unmet_with_stock_on_record == hidden.unmet_on_ghost_stock == 0


# --- Why a first choice was not met ---


def reasons(measures: RunMeasures) -> dict[str, int]:
    return {row.reason: row.unmet_first_choices for row in measures.hidden.unmet_reasons}


def seven_shoppers_and_one_reason_each(root: Path) -> Path:
    """Six shoppers miss their first choice, and one gets it."""
    launch = in_days(3)
    shoppers = [buy(f"r{day}", in_days(day)) for day in (0, 2, 3, 4, 6)]
    # The only size 10 is sold on the day it launches, and then somebody else wants one.
    shoppers += [buy("ten", launch, SIZE_10), buy("ten-too", launch, SIZE_10, hour=13)]
    scenario = boot_store(days=7, units=(0, 5), requests=shoppers, size_10_launch=launch)
    result = with_closes(
        run(scenario),
        {
            (SIZE_8, -1): (1, 0),  # the opening, before day 0: ghost stock
            (SIZE_8, 1): (1, 1),  # before day 2: a real unit, gone before noon
            (SIZE_8, 2): (2, 0),  # before day 3: ghost stock
            (SIZE_8, 3): (-1, 0),  # before day 4: both empty
            (SIZE_8, 5): (0, 1),  # before day 6: a real unit that the record did not know of
        },
    )
    return write_run(result, root)


def test_every_unmet_first_choice_has_one_reason(tmp_path: Path) -> None:
    measures = measure_run(seven_shoppers_and_one_reason_each(tmp_path))
    hidden = measures.hidden
    assert (hidden.requests, hidden.unmet_first_choices) == (7, 6)
    # The shares are of the six that were not met, so they add up to the whole.
    assert hidden.unmet_reasons == (
        UnmetReason("shelf_and_record_empty", 1, pytest.approx(1 / 6)),
        UnmetReason("ghost_stock", 2, pytest.approx(2 / 6)),
        UnmetReason("ran_out_on_the_day", 2, pytest.approx(2 / 6)),
        UnmetReason("no_close_before", 1, pytest.approx(1 / 6)),
    )
    # The older numbers count the same shoppers. One ran out without being on the record.
    assert hidden.unmet_on_ghost_stock == 2
    assert hidden.unmet_with_stock_on_record == 3
    text = measures.to_markdown()
    assert "| Ghost stock | 2 | 33.3% |" in text
    assert "| No evening before to look at | 1 | 16.7% |" in text


def test_the_first_day_of_an_older_run_has_no_evening_before(tmp_path: Path) -> None:
    run_dir = seven_shoppers_and_one_reason_each(tmp_path)
    without(run_dir, ("observed", "opening_stock"))
    assert reasons(measure_run(run_dir)) == {
        "shelf_and_record_empty": 1,
        "ghost_stock": 1,
        "ran_out_on_the_day": 2,
        "no_close_before": 2,
    }


def test_the_reasons_of_a_run_are_those_of_all_its_stores(tmp_path: Path) -> None:
    # On Tuesday nothing is left in either store. One shopper comes to the first, two to the other.
    tuesday = [buy(f"r{n}", in_days(1), hour=11 + n) for n in range(2)]
    stores = [
        boot_store(
            days=7, units=(0, 1), requests=tuesday[: n + 1], store=FixtureStore(f"store-{n}")
        )
        for n in range(2)
    ]
    measures = measure_run(save(tmp_path, *stores))
    assert reasons(measures)["shelf_and_record_empty"] == 3
    assert [s.hidden.unmet_reasons[0].unmet_first_choices for s in measures.by_store] == [1, 2]


def test_when_every_first_choice_was_met_the_reasons_have_no_share(tmp_path: Path) -> None:
    scenario = boot_store(days=7, requests=[buy("r1", DAY_ONE)])
    rows = measure_run(save(tmp_path, scenario)).hidden.unmet_reasons
    assert [(row.unmet_first_choices, row.share) for row in rows] == [(0, None)] * 4


# --- Month by month ---


def test_first_choices_not_met_are_counted_per_month(tmp_path: Path) -> None:
    # From March 2 to May 5. There is one of each size.
    shoppers = [
        buy("gets-it", date(2026, 3, 10)),
        buy("leaves", date(2026, 3, 31)),
        Request("takes-a-9", at(date(2026, 4, 1), 12), SIZE_8, (SIZE_9,)),
    ]
    measures = measure_run(save(tmp_path, boot_store(days=65, requests=shoppers)))
    march = MonthOfRequests(
        month="2026-03",
        days_covered=30,
        days_in_month=31,
        partial=True,
        requests=2,
        unmet_first_choices=1,
        unmet_first_choice_share=0.5,
        walk_aways=1,
        walk_away_rate=0.5,
    )
    april = MonthOfRequests("2026-04", 30, 30, False, 1, 1, 1.0, 0, 0.0)
    # Nobody asked for anything in May. The month is there all the same, without a share.
    may = MonthOfRequests("2026-05", 5, 31, True, 0, 0, None, 0, None)
    assert measures.hidden.months == (march, april, may)
    text = measures.to_markdown()
    assert "| 2026-03 | 30 of 31 (partial) | 2 | 1 | 50.0% | 50.0% |" in text
    assert "| 2026-04 | 30 | 1 | 1 | 100.0% | 0.0% |" in text
    assert (
        "| 2026-05 | 5 of 31 (partial) | 0 | 0 | nothing to measure | nothing to measure |" in text
    )


def test_a_month_goes_by_each_stores_own_calendar(tmp_path: Path) -> None:
    # 8 PM on March 31 is already April in UTC, in Toronto and in Los Angeles.
    evening = date(2026, 3, 31)
    stores = [
        FixtureStore(f"store-{n}", timezone=zone, close_hour=21)
        for n, zone in enumerate(("America/Toronto", "America/Los_Angeles"))
    ]
    scenarios = [
        boot_store(
            days=31,
            store=store,
            requests=[Request("r1", at(evening, 20, 0, store.timezone), SIZE_8)],
        )
        for store in stores
    ]
    measures = measure_run(save(tmp_path, *scenarios))
    assert [(m.month, m.requests) for m in measures.hidden.months] == [
        ("2026-03", 2),
        ("2026-04", 0),
    ]


def test_the_same_month_of_two_years_is_two_rows(tmp_path: Path) -> None:
    shoppers = [buy("r1", date(2026, 3, 10)), buy("r2", date(2027, 3, 10))]
    months = measure_run(save(tmp_path, boot_store(days=380, requests=shoppers))).hidden.months
    assert [m.month for m in months][:: len(months) - 1] == ["2026-03", "2027-03"]
    assert [m.month for m in months] == sorted({m.month for m in months})
    assert len(months) == 13
    assert (months[0].unmet_first_choices, months[-1].unmet_first_choices) == (0, 1)


def test_a_month_is_partial_when_any_store_misses_days_of_it(tmp_path: Path) -> None:
    # The first store stops on April 1 and the other one on April 30.
    stores = [
        boot_store(days=days, store=FixtureStore(f"store-{n}")) for n, days in enumerate((31, 60))
    ]
    measures = measure_run(save(tmp_path, *stores))
    assert [(m.days_covered, m.partial) for m in measures.hidden.months] == [(30, True), (1, True)]
    april = [store.hidden.months[1] for store in measures.by_store]
    assert [(m.days_covered, m.partial) for m in april] == [(1, True), (30, False)]
    assert measures.hidden.months[0].requests == 6


# --- Opening stock against demand ---


def two_openings() -> list[StoreScenario]:
    """In 14 days: 10 units and 14 requests, and 4 units and 28 requests."""
    return [
        boot_store(
            days=14,
            units=units,
            requests=[buy(f"r{n}", in_days(n % 14)) for n in range(count)],
            store=FixtureStore(f"store-{index}"),
        )
        for index, (units, count) in enumerate((((7, 3), 14), ((4, 0), 28)))
    ]


def test_the_opening_stock_is_put_next_to_the_requests_of_a_week(tmp_path: Path) -> None:
    measures = measure_run(save(tmp_path, *two_openings()))
    assert [store.hidden.opening_stock for store in measures.by_store] == [
        OpeningStockMeasures(
            units=10, requests_per_week=7.0, weeks_of_demand=pytest.approx(10 / 7)
        ),
        OpeningStockMeasures(
            units=4, requests_per_week=14.0, weeks_of_demand=pytest.approx(4 / 14)
        ),
    ]
    # Stores of very different sizes are compared and never added up.
    assert measures.hidden.opening_stock is None
    text = measures.to_markdown()
    assert "| hidden | Units on the record on the first morning | 4 | 7 | 10 |" in text
    assert "| hidden | Requests per week | 7 | 10.5 | 14 |" in text
    assert "| hidden | Weeks of demand in the opening stock | 0.3 | 0.9 | 1.4 |" in text


def test_the_opening_stock_is_what_the_record_said_and_not_the_shelf(tmp_path: Path) -> None:
    result = with_closes(run(two_openings()[0]), {(SIZE_8, -1): (5, 9)})
    (store,) = measure_run(write_run(result, tmp_path)).by_store
    assert store.hidden.opening_stock.units == 5 + 3


def test_opening_stock_without_a_request_lasts_for_an_unknown_time(tmp_path: Path) -> None:
    (store,) = measure_run(save(tmp_path, boot_store(days=7, requests=[]))).by_store
    assert store.hidden.opening_stock == OpeningStockMeasures(2, 0.0, None)


def test_a_run_without_an_opening_list_has_no_opening_stock(tmp_path: Path) -> None:
    run_dir = without(save(tmp_path, boot_store(days=7)), ("observed", "opening_stock"))
    measures = measure_run(run_dir)
    assert measures.by_store[0].hidden.opening_stock is None
    assert variation(measures.hidden_variation, "opening_stock.units").stores == 0


# --- Best sellers and slow sellers ---


def wanted(times: Mapping[str, int]) -> list[Request]:
    return [
        buy(f"{variant_id}/{n}", DAY_ONE, variant_id)
        for variant_id, count in times.items()
        for n in range(count)
    ]


def test_each_group_starts_at_its_lower_number_and_stops_before_the_next(tmp_path: Path) -> None:
    # Over 28 days, so the number of requests is the number per 28 days.
    demand = [(0, 1, 3), (4, 11, 12), (39, 40, 41)]
    scenarios = [
        boot_store(
            days=28,
            store=FixtureStore(f"store-{n}"),
            requests=wanted(dict(zip((SIZE_8, SIZE_9, SIZE_10), counts, strict=True))),
            size_10_launch=DAY_ONE,
        )
        for n, counts in enumerate(demand)
    ]
    groups = measure_run(save(tmp_path, *scenarios)).hidden.demand_groups
    assert [(g.requests_per_28_days, g.variants, g.requests) for g in groups] == [
        ("under 1", 1, 0),
        ("1 to 4", 2, 1 + 3),
        ("4 to 12", 2, 4 + 11),
        ("12 to 40", 2, 12 + 39),
        ("40 and up", 2, 40 + 41),
    ]


def test_how_often_is_counted_over_the_days_on_offer(tmp_path: Path) -> None:
    # In 56 days one request is half a request per 28 days. Size 10 was there for the last 14.
    requests = [*wanted({SIZE_8: 1, SIZE_9: 2}), buy("a", in_days(43), SIZE_10)]
    requests.append(buy("b", in_days(50), SIZE_10))
    scenario = boot_store(days=56, requests=requests, size_10_launch=in_days(42))
    measures = measure_run(save(tmp_path, scenario))
    assert (group(measures, "under 1").variants, group(measures, "under 1").requests) == (1, 1)
    assert (group(measures, "1 to 4").variants, group(measures, "1 to 4").requests) == (1, 2)
    assert (group(measures, "4 to 12").variants, group(measures, "4 to 12").requests) == (1, 2)


def test_what_a_group_shows_is_worked_out_over_all_its_days_and_requests(tmp_path: Path) -> None:
    # All three sizes are asked for 4 times per 28 days: twice in 14 days, or once in 7.
    requests = [
        *(buy(f"8/{day}", in_days(day), SIZE_8) for day in (0, 3)),
        *(buy(f"9/{day}", in_days(day), SIZE_9) for day in (0, 3)),
        buy("10", in_days(8), SIZE_10),
    ]
    scenario = boot_store(days=14, units=(1, 9), requests=requests, size_10_launch=in_days(7))
    result = with_closes(
        run(scenario),
        {
            **{(SIZE_8, day): (4 if day < 7 else 0, 0) for day in range(14)},
            **{(SIZE_9, day): (1, 1) for day in range(14)},
            **{(SIZE_10, day): (1, 1) for day in range(7, 14)},
        },
    )
    measures = measure_run(write_run(result, tmp_path))
    assert group(measures, "4 to 12") == DemandGroup(
        requests_per_28_days="4 to 12",
        variants=3,
        requests=5,
        unmet_first_choices=1,  # the second shopper for size 8
        unmet_share=0.2,
        variant_days=35,
        empty_variant_days=14,  # size 8, whatever its record says
        empty_share=0.4,
        mean_recorded_units=pytest.approx((28 + 14 + 7) / 35),
    )
    # Nothing is known about a group with no variant in it.
    assert group(measures, "40 and up") == DemandGroup("40 and up", 0, 0, 0, None, 0, 0, None, None)
    row = "| 4 to 12 | 3 | 5 | 20.0% | 40.0% | 1.4 |"
    text = measures.to_markdown()
    assert text.index("(hidden)") < text.index(row)
    assert "| 40 and up | 0 | 0 | nothing to measure |" in text


def test_records_below_zero_are_not_dropped_from_the_mean(tmp_path: Path) -> None:
    result = run(*(boot_store(days=7, store=FixtureStore(f"store-{n}")) for n in range(2)))
    below = {(variant_id, day): (-1, 0) for variant_id in (SIZE_8, SIZE_9) for day in range(7)}
    above = {(variant_id, day): (3, 3) for variant_id in (SIZE_8, SIZE_9) for day in range(7)}
    result = with_closes(with_closes(result, below), above, store_id="store-1")
    measures = measure_run(write_run(result, tmp_path))
    # Size 9, which nobody asked for first, in both stores.
    assert group(measures, "under 1").mean_recorded_units == 1.0


# --- A run without some of the tables ---

NEWER_TABLES = {
    "observed": ("returns", "adjustments", "purchase_orders", "receipts", "cash", "opening_stock"),
    "hidden": ("losses", "receipt_errors", "opening_balances", "deferred_orders"),
}


def without(run_dir: Path, *tables: tuple[str, str]) -> Path:
    for layer, table in tables:
        (run_dir / layer / f"synthetic_{layer}_{table}.parquet").unlink()
    return run_dir


def test_empty_tables_give_zero_and_a_share_of_nothing_is_none(tmp_path: Path) -> None:
    measures = measure_run(save(tmp_path, boot_store(days=7)))
    observed, errors = measures.observed, measures.hidden.stock_errors
    assert observed.returns == Returns(0, 0.0, 0, None, {})
    assert observed.counts == Counts(0, 0, 0, 0)
    assert observed.buying == Buying(0, 0, 0, 0, 0, None, None, None)
    assert observed.cash == {}
    assert (errors.units_lost, errors.lost_share) == (0, 0.0)
    assert (errors.wrong_deliveries, errors.wrong_delivery_share) == (0, None)
    assert "None" not in measures.to_markdown()


def test_missing_tables_are_unknown_and_their_rows_are_left_out(tmp_path: Path) -> None:
    every = [(layer, table) for layer, tables in NEWER_TABLES.items() for table in tables]
    measures = measure_run(without(save(tmp_path, boot_store(days=7)), *every))
    observed, hidden = measures.observed, measures.hidden
    assert observed.returns is observed.counts is observed.buying is None
    assert observed.cash == {}
    assert hidden.stock_errors.units_lost is hidden.stock_errors.lost_share is None
    assert hidden.stock_errors.wrong_deliveries is hidden.stock_errors.wrong_delivery_share is None
    assert hidden.stock_errors.disagreeing_share == 0.0
    text = measures.to_markdown()
    assert "None" not in text
    for name in (
        "Sales that came back",
        "Counts of the shelf",
        "Order lines",
        "cash",
        "Units lost",
    ):
        assert name not in text.split("### How different")[0], name
    assert json.loads(measures.to_json())["observed"]["returns"] is None


@pytest.mark.parametrize(
    ("layer", "table"),
    [(layer, table) for layer, tables in NEWER_TABLES.items() for table in tables],
)
def test_any_one_table_can_be_missing(tmp_path: Path, layer: str, table: str) -> None:
    run_dir = without(save(tmp_path, boot_store(days=7)), (layer, table))
    assert measure_run(run_dir).observed.units_sold == 2


def test_a_run_with_no_sales_has_no_shares_of_them(tmp_path: Path) -> None:
    observed = measure_run(save(tmp_path, boot_store(days=7, requests=[]))).observed
    assert observed.returns.returned_share is None
    assert observed.discounted_share is None


# --- Many stores ---


def shop(index: int, sold: int, empty_from: int) -> StoreScenario:
    """A store that sells `sold` size 8s, the last one on the day the shelf has to be empty."""
    last = [buy(f"r{n}", in_days(empty_from), hour=11 + n) for n in range(sold)]
    store = FixtureStore(f"store-{index}")
    return boot_store(days=7, units=(sold, 1), requests=last, store=store)


def test_the_whole_run_and_the_spread_across_stores(tmp_path: Path) -> None:
    # Stockouts of 7, 7 and 1 days. The first store never had a size 8 and nobody asked.
    stores = [shop(0, 0, 0), shop(1, 1, 0), shop(2, 5, 6)]
    measures = measure_run(save(tmp_path, *stores))
    assert [store.store_id for store in measures.by_store] == ["store-0", "store-1", "store-2"]
    assert measures.stores == 3
    assert measures.observed.units_sold == 6
    assert measures.observed.variant_days == 42
    # Over all stockouts together, not an average of each store's average.
    assert measures.hidden.stockouts.stockouts == 3
    assert measures.hidden.stockouts.median_days == 7.0
    assert measures.hidden.stockouts.mean_days == 5.0
    assert variation(measures.observed_variation, "units_sold") == Variation(
        "units_sold", stores=3, smallest=0, median=1, largest=5
    )
    # Two stores had requests. The third has no rate, and it is left out, not counted as 0.
    assert variation(measures.hidden_variation, "walk_away_rate") == Variation(
        "walk_away_rate", stores=2, smallest=0.0, median=0.0, largest=0.0
    )
    assert variation(measures.hidden_variation, "conversion") == Variation(
        "conversion", stores=0, smallest=None, median=None, largest=None
    )


def test_the_stores_are_compared_on_returns_and_on_wrong_records(tmp_path: Path) -> None:
    result = run(*(boot_store(days=7, store=FixtureStore(f"store-{n}")) for n in range(2)))
    result = add_rows(result, came_back(12000, restocked=True, store_id="store-1"))
    result = with_closes(result, {(SIZE_8, 6): (5, 0)}, store_id="store-1")
    measures = measure_run(write_run(result, tmp_path))
    assert variation(measures.observed_variation, "returns.returned_share") == Variation(
        "returns.returned_share", stores=2, smallest=0.0, median=0.25, largest=0.5
    )
    assert variation(measures.hidden_variation, "stock_errors.disagreeing_share") == Variation(
        "stock_errors.disagreeing_share", 2, 0.0, pytest.approx(1 / 28), pytest.approx(1 / 14)
    )
    text = measures.to_markdown()
    assert "| observed | Sales that came back | 0.0% | 25.0% | 50.0% |" in text
    assert "| hidden | Record and shelf disagree | 0.0% | 3.6% | 7.1% |" in text
    assert "| hidden | First choice not met | 66.7% | 66.7% | 66.7% |" in text


# --- The two reports ---


def test_the_observed_part_stays_the_same_when_only_the_truth_changes(tmp_path: Path) -> None:
    # This is what keeps the layers apart, whatever a number is called: the store sees the
    # same rows in both runs, so its part of the report has to be the same too.
    result = add_rows(
        run(boot_store(days=7)), *a_few_orders(), came_back(12000, restocked=True), counted(-1)
    )
    truth = result.hidden
    other = add_rows(
        replace(
            result,
            hidden=replace(
                truth,
                outcomes=truth.outcomes[:1],
                balances=tuple(replace(row, physical_units=9) for row in truth.balances),
            ),
        ),
        lost(5),
        mistyped(result.observed.receipts[1].event_id, true=9, typed=6),
        put_off(2),
    )
    assert other.observed == result.observed
    one = measure_run(write_run(result, tmp_path / "one"))
    two = measure_run(write_run(other, tmp_path / "two"))
    assert one.hidden != two.hidden
    assert one.observed == two.observed
    assert one.observed_variation == two.observed_variation
    assert [store.observed for store in one.by_store] == [store.observed for store in two.by_store]

    def observed_text(measures: RunMeasures) -> list[str]:
        above, below = measures.to_markdown().split("### What really happened (hidden)")
        return [above, *(line for line in below.splitlines() if line.startswith("| observed |"))]

    assert observed_text(one) == observed_text(two)


def test_every_new_number_is_written_in_the_section_of_its_layer(tmp_path: Path) -> None:
    result = add_rows(
        run(boot_store(days=14)),
        *a_few_orders(),
        came_back(12000, restocked=True),
        counted(-3),
        counted(0),
        in_the_bank("store-0", 0, 5000),
        in_the_bank("store-0", 1, 4000),
        lost(1),
        put_off(2),
    )
    text = measure_run(write_run(result, tmp_path)).to_markdown()
    start, middle = text.index("(observed)"), text.index("### What really happened (hidden)")
    observed, hidden = text[start:middle], text[middle : text.index("### How different")]
    for row in (
        "| Sales that came back | 1 (50.0%) |",
        "| Put back on the shelf | 100.0% |",
        "| Money refunded, CAD | 120.00 |",
        "| Counts of the shelf | 2 |",
        "| Counts that found a difference | 1 |",
        "| Units added by counts | 0 |",
        "| Units taken off by counts | 3 |",
        "| Order lines | 5 |",
        "| Units ordered | 30 |",
        "| Units received | 14 |",
        "| Units cancelled | 8 |",
        "| Order lines that never brought a unit | 40.0% |",
        "| Median wait for the first box, in days | 4 |",
        "| Median promised wait, in days | 3 |",
        "| Sold at a discount | 0.0% |",
        "| Lowest cash, CAD | 40.00 |",
        "| Cash after the first day, CAD | 50.00 |",
        "| Cash after the last day, CAD | 40.00 |",
    ):
        assert row in observed, row
        assert row not in hidden, row
    for row in (
        "| Units lost without a record | 1 (50.0%) |",
        "| Deliveries typed in wrong | 0 (0.0%) |",
        "| Record and shelf disagree | 0.0% |",
        "| Ghost stock | 0.0% |",
        "| Not met, with stock on the record | 2 (66.7%) |",  # the first one got the last pair
        "| Not met because of ghost stock | 0 (0.0%) |",
        "| All stores | 1 | 5 | 16.7% | 1 of 14 |",
    ):
        assert row in hidden, row
        assert row not in observed, row
    for heading in (
        "### First choices not met, month by month (hidden)",
        "### Why a first choice was not met (hidden)",
        "### Orders put off for lack of money (hidden)",
    ):
        assert heading in hidden


def test_the_json_keeps_the_two_layers_apart(shortage: RunMeasures) -> None:
    saved = json.loads(shortage.to_json())
    assert saved["observed"]["units_sold"] == 2
    assert saved["hidden"]["substitutions"] == 1
    assert saved["by_store"][0]["store_id"] == "store-0"
    assert "substitutions" not in saved["observed"]
    assert "units_sold" not in saved["hidden"]


def test_the_written_report_explains_its_numbers_and_labels_the_layers(
    shortage: RunMeasures,
) -> None:
    text = shortage.to_markdown()
    observed, hidden = text.index("(observed)"), text.index("(hidden)")
    assert observed < text.index("Units sold") < hidden < text.index("Took something else")
    rows = [line for line in text[:hidden].splitlines() if line.startswith("| Units sold")]
    assert rows[0].split("|")[2].strip() == "2"
    assert "66.7%" in text[hidden:]
    # No number stands there without a sentence next to it.
    for line in text.splitlines():
        if line.startswith("| ") and "|---" not in line and line.count("|") == 4:
            assert line.split("|")[3].strip(), line


def test_an_unknown_number_is_written_as_unknown(tmp_path: Path) -> None:
    text = measure_run(save(tmp_path, boot_store(days=7, requests=[]))).to_markdown()
    assert "None" not in text
    assert "nothing to measure" in text


def test_a_run_that_was_interrupted_is_refused(tmp_path: Path) -> None:
    run_dir = save(tmp_path, boot_store(days=7))
    (run_dir / "manifest.json").unlink()
    with pytest.raises(ValueError, match="not finished"):
        measure_run(run_dir)


# --- Generated stores ---


def test_the_numbers_of_a_generated_run_agree_with_its_rows(generated: Path) -> None:
    measures = measure_run(generated)
    observed, hidden = read_observed(generated), read_hidden(generated)
    assert (measures.stores, measures.days) == (3, 28)
    assert measures.observed.units_sold == sum(sale.units for sale in observed.sales) > 0
    assert measures.observed.variant_days == len(observed.snapshots)
    assert measures.observed.variants_listed == len(observed.catalog)
    assert measures.hidden.requests == len(hidden.outcomes)
    assert measures.hidden.visits == sum(day.visits for day in hidden.traffic)
    empty = sum(balance.physical_units <= 0 for balance in hidden.balances)
    assert measures.hidden.stockouts.empty_variant_days == empty > 0
    assert sum(measures.observed.paid_cents.values()) == sum(s.paid_cents for s in observed.sales)


def test_the_new_numbers_of_a_generated_run_agree_with_its_rows(generated: Path) -> None:
    """Every number is worked out a second time, in plain Python and in another way."""
    measures, observed, hidden = (
        measure_run(generated),
        read_observed(generated),
        read_hidden(generated),
    )
    seen, true = measures.observed, measures.hidden
    assert seen.returns.returns == len(observed.returns) > 0
    assert seen.returns.restocked == sum(row.restocked for row in observed.returns)
    assert sum(seen.returns.refund_cents.values()) == sum(r.refund_cents for r in observed.returns)
    deltas = [row.delta_units for row in observed.adjustments]
    assert seen.counts.counts == len(deltas)
    assert seen.counts.units_added - seen.counts.units_taken_off == sum(deltas)
    assert seen.units_sold_at_a_discount == sum(sale.discount_bps > 0 for sale in observed.sales)

    first_box: dict[tuple[str, str], date] = {}
    for row in observed.receipts:
        if row.received_units > 0:
            key = (row.store_id, row.order_id)
            first_box[key] = min(first_box.get(key, row.day), row.day)
    came = [o for o in observed.purchase_orders if (o.store_id, o.order_id) in first_box]
    waits = [(first_box[o.store_id, o.order_id] - o.day).days for o in came]
    assert seen.buying.order_lines == len(observed.purchase_orders) > len(came) > 0
    assert seen.buying.never_received == len(observed.purchase_orders) - len(came)
    assert seen.buying.median_wait_days == median(waits)
    put_off, ordered = len(hidden.deferred_orders), len(observed.purchase_orders)
    assert true.deferred_orders == DeferredOrders(
        lines_put_off=put_off,
        lines_ordered=ordered,
        put_off_share=pytest.approx(put_off / (put_off + ordered)),
        evenings_with_a_line_put_off=len({(r.store_id, r.day) for r in hidden.deferred_orders}),
        evenings=len(observed.store_days),
    )
    assert put_off > 0
    assert seen.buying.median_promised_days == median((o.promised_day - o.day).days for o in came)
    assert min(cash.lowest_cents for cash in seen.cash.values()) == min(
        row.cash_cents for row in observed.cash
    )

    record = {(s.store_id, s.variant_id, s.day): s.recorded_units for s in observed.snapshots}
    shelf = {(b.store_id, b.variant_id, b.day): b.physical_units for b in hidden.balances}
    assert true.stock_errors.units_lost == sum(row.units for row in hidden.losses)
    assert true.stock_errors.wrong_deliveries == len(hidden.receipt_errors)
    assert true.stock_errors.disagreeing_variant_days == sum(record[k] != shelf[k] for k in shelf)
    assert true.stock_errors.ghost_variant_days == sum(
        record[k] > 0 and shelf[k] == 0 for k in shelf
    )

    settings = json.loads((generated / "manifest.json").read_text())["scenario"]["stores"]
    zone = {store["store_id"]: ZoneInfo(store["timezone"]) for store in settings}
    for row in observed.opening_stock:
        record[row.store_id, row.variant_id, row.day - timedelta(days=1)] = row.recorded_units
    for row in hidden.opening_balances:
        shelf[row.store_id, row.variant_id, row.day - timedelta(days=1)] = row.physical_units
    on_record = on_ghosts = 0
    for row in hidden.outcomes:
        day = row.at.astimezone(zone[row.store_id]).date() - timedelta(days=1)
        before = (row.store_id, row.first_choice, day)
        if row.fulfilled_variant != row.first_choice and record.get(before, 0) > 0:
            on_record += 1
            on_ghosts += shelf[before] == 0
    assert true.unmet_with_stock_on_record == on_record > 0
    assert true.unmet_on_ghost_stock == on_ghosts


def test_months_reasons_and_opening_stock_of_a_generated_run_agree_with_its_rows(
    generated: Path,
) -> None:
    """Worked out a second time in plain Python."""
    measures, observed, hidden = (
        measure_run(generated),
        read_observed(generated),
        read_hidden(generated),
    )
    settings = json.loads((generated / "manifest.json").read_text())["scenario"]["stores"]
    zone = {store["store_id"]: ZoneInfo(store["timezone"]) for store in settings}
    evening = timedelta(days=1)
    record = {
        (s.store_id, s.variant_id, s.day + evening): s.recorded_units for s in observed.snapshots
    }
    record |= {(s.store_id, s.variant_id, s.day): s.recorded_units for s in observed.opening_stock}
    shelf = {(b.store_id, b.variant_id, b.day + evening): b.physical_units for b in hidden.balances}
    shelf |= {(b.store_id, b.variant_id, b.day): b.physical_units for b in hidden.opening_balances}
    asked, unmet, left, why = Counter(), Counter(), Counter(), Counter()
    for row in hidden.outcomes:
        day = row.at.astimezone(zone[row.store_id]).date()
        month = day.isoformat()[:7]
        asked[month] += 1
        left[month] += row.walked_away
        if row.walked_away or row.substituted:
            unmet[month] += 1
            before = (row.store_id, row.first_choice, day)
            if before not in record:
                why["no_close_before"] += 1
            elif shelf[before] > 0:
                why["ran_out_on_the_day"] += 1
            else:
                on_record = record[before] > 0
                why["ghost_stock" if on_record else "shelf_and_record_empty"] += 1
    # The run goes from January 5 to February 1.
    assert [(m.month, m.days_covered, m.partial) for m in measures.hidden.months] == [
        ("2026-01", 27, True),
        ("2026-02", 1, True),
    ]
    for month in measures.hidden.months:
        assert month.requests == asked[month.month] > 0
        assert month.unmet_first_choices == unmet[month.month]
        assert month.walk_aways == left[month.month]
    assert reasons(measures) == {reason: why[reason] for reason in reasons(measures)}
    assert why["shelf_and_record_empty"] > 0 < why["ran_out_on_the_day"]
    for store in measures.by_store:
        opening = sum(
            r.recorded_units for r in observed.opening_stock if r.store_id == store.store_id
        )
        assert store.hidden.opening_stock.units == opening > 0
        assert store.hidden.opening_stock.requests_per_week == store.hidden.requests / 4


def test_the_months_and_the_reasons_of_a_generated_run_leave_nothing_out(generated: Path) -> None:
    measures = measure_run(generated)
    for hidden in (measures.hidden, *(store.hidden for store in measures.by_store)):
        assert sum(m.requests for m in hidden.months) == hidden.requests
        assert sum(m.unmet_first_choices for m in hidden.months) == hidden.unmet_first_choices
        assert sum(m.walk_aways for m in hidden.months) == hidden.walk_aways
        count = {row.reason: row.unmet_first_choices for row in hidden.unmet_reasons}
        assert sum(count.values()) == hidden.unmet_first_choices > 0
        assert sum(row.share for row in hidden.unmet_reasons) == pytest.approx(1)
        # The new rows and the older ones are about the same shoppers.
        assert count["ghost_stock"] == hidden.unmet_on_ghost_stock
        real_unit_on_record = hidden.unmet_with_stock_on_record - hidden.unmet_on_ghost_stock
        assert count["ran_out_on_the_day"] >= real_unit_on_record


def test_the_demand_groups_of_a_generated_run_hold_everything_once(generated: Path) -> None:
    measures = measure_run(generated)

    def total(count: Callable[[DemandGroup], int]) -> int:
        return sum(count(group) for group in measures.hidden.demand_groups)

    assert total(lambda g: g.variants) == measures.observed.variants_on_offer
    assert total(lambda g: g.requests) == measures.hidden.requests
    assert total(lambda g: g.unmet_first_choices) == measures.hidden.unmet_first_choices
    assert total(lambda g: g.variant_days) == measures.observed.variant_days
    empty = measures.hidden.stockouts.empty_variant_days
    assert total(lambda g: g.empty_variant_days) == empty


def test_every_share_of_a_generated_run_is_between_zero_and_one(generated: Path) -> None:
    measures = measure_run(generated)
    checked = 0
    for part in (measures, *measures.by_store):
        shares = [
            part.observed.zero_sales_day_share,
            part.observed.zero_sales_week_share,
            part.observed.best_size_share,
            part.observed.stockouts.empty_share,
            part.hidden.stockouts.empty_share,
            part.hidden.substitution_rate,
            part.hidden.walk_away_rate,
            part.hidden.unmet_first_choice_share,
            part.hidden.conversion,
            part.observed.returns.returned_share,
            part.observed.returns.restocked_share,
            part.observed.discounted_share,
            part.observed.buying.never_received_share,
            part.hidden.stock_errors.lost_share,
            part.hidden.stock_errors.wrong_delivery_share,
            part.hidden.stock_errors.disagreeing_share,
            part.hidden.stock_errors.ghost_share,
            part.hidden.unmet_with_stock_on_record_share,
            part.hidden.unmet_on_ghost_stock_share,
            *(group.unmet_share for group in part.hidden.demand_groups),
            *(group.empty_share for group in part.hidden.demand_groups),
            *(month.unmet_first_choice_share for month in part.hidden.months),
            *(month.walk_away_rate for month in part.hidden.months),
            *(row.share for row in part.hidden.unmet_reasons),
            *(size.share for size in part.observed.sizes),
        ]
        for share in shares:
            assert share is None or 0 <= share <= 1
            checked += share is not None
    assert checked > 30
    for store in measures.by_store:
        assert sum(size.units for size in store.observed.sizes) == store.observed.units_sold
        assert sum(size.share for size in store.observed.sizes) == pytest.approx(1)
