"""Sales that reach the records late: the shoe leaves the store today and is keyed in tomorrow.

The first part runs small stores written by hand, so each test shows one rule by itself. The
second part is about the late spells drawn from a seed, in simulate/troubles.py.
"""

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, field, fields, replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
from sim_fixture import DAY_ONE, DAY_THREE, DAY_TWO, SIZE_8, SIZE_9, FixtureStore, at
from sim_fixture import two_size_store as plain_store

from jambo_ml.simulate.core.clock import BusinessDay, business_days
from jambo_ml.simulate.core.interfaces import (
    BookPosting,
    Delivery,
    Evening,
    LateEntry,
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
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST, FeatureRow, daily_features
from jambo_ml.simulate.observations.hidden import SaleEnteredLate
from jambo_ml.simulate.observations.observed import ObservedLog, ObservedSale
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, read_observed, run_to_disk, write_run
from jambo_ml.simulate.troubles import (
    LATE_CAUSES,
    LATE_DAY_CHANCES,
    MOST_MINUTES_AFTER_OPENING,
    DrawnTroubles,
    late_day_chance,
)
from jambo_ml.simulate.weekly import daily_sales_table, weekly_sales_table

PRICES = {SIZE_8: 12000, SIZE_9: 13000}
DAY = timedelta(days=1)
DAY_FOUR, DAY_FIVE = DAY_ONE + 3 * DAY, DAY_ONE + 4 * DAY
A_MOMENT = timedelta(microseconds=1)
HALF_PAST_TEN = LateEntry(timedelta(minutes=30), "connection down")
ON_PAPER = LateEntry(timedelta(minutes=45), "written on paper")


@dataclass
class Bookkeeper:
    """An owner who posts what was entered since the evening before, and notes what they saw."""

    recounts: Mapping[date, tuple[str, ...]] = field(default_factory=dict)
    boxes: Mapping[date, tuple[Delivery, ...]] = field(default_factory=dict)
    cheap_days: tuple[date, ...] = ()
    seen: dict[tuple[str, date], dict[str, object]] = field(default_factory=dict)
    since: datetime = datetime(2026, 1, 1, tzinfo=UTC)
    cash: int = 0

    def fresh(self) -> "Bookkeeper":
        self.seen.clear()
        return replace(self, since=datetime(2026, 1, 1, tzinfo=UTC), cash=0)

    def morning(self, day: BusinessDay, visible: Visible) -> Morning:
        self._note("morning", day, visible)
        cheap = day.day in self.cheap_days
        return Morning(
            price_cents={**PRICES, SIZE_8: 9000} if cheap else PRICES,
            discount_bps={SIZE_8: 2500} if cheap else {},
            deliveries=self.boxes.get(day.day, ()),
            recounts=self.recounts.get(day.day, ()),
        )

    def evening(self, day: BusinessDay, visible: Visible) -> Evening:
        self._note("evening", day, visible)
        sales, self.since = visible.sales_entered_since(self.since), day.closes_at
        returned = visible.returns_on(day.day)
        self.cash += sum(s.paid_cents for s in sales) - sum(r.refund_cents for r in returned)
        tomorrow = day.day + DAY
        return Evening(
            cash_cents=self.cash,
            payable_cents=0,
            orders=tuple(
                PlacedOrder(
                    box.order_id, box.variant_id, "supplier-1", box.received, 1, day.day, tomorrow
                )
                for box in self.boxes.get(tomorrow, ())
            ),
            postings=(
                *(BookPosting("sale", s.event_id, s.paid_cents) for s in sales),
                *(BookPosting("refund", r.sale_id, r.refund_cents) for r in returned),
            ),
        )

    def _note(self, name: str, day: BusinessDay, visible: Visible) -> None:
        self.seen[name, day.day] = {
            "record": visible.recorded_units(SIZE_8),
            "sold": visible.units_sold(SIZE_8, DAY_ONE, day.day),
            "last sale": visible.last_sale_day(SIZE_8),
            "on day one": len(visible.sales_on(DAY_ONE)),
        }


def store_with(
    *requests: Request,
    size_8_units: int = 5,
    size_9_units: int = 5,
    days: int = 3,
    office: Bookkeeper | None = None,
    **changes: object,
) -> StoreScenario:
    scenario = plain_store(
        size_8_units=size_8_units, size_9_units=size_9_units, days=days, requests=requests
    )

    def boot(variant_id: str, index: int) -> VariantInfo:
        price = PRICES[variant_id]
        return VariantInfo(
            variant_id, "boot", "black", str(index), index, "supplier-1", DAY_ONE, 5000, price
        )

    return replace(
        scenario,
        price_cents=PRICES,
        variants=(boot(SIZE_8, 8), boot(SIZE_9, 9)),
        back_office=office or Bookkeeper(),
        **changes,
    )


def buys_8(name: str = "r1", day: date = DAY_ONE, hour: int = 15, **changes: object) -> Request:
    return replace(Request(name, at(day, hour), SIZE_8), **changes)


def one_late_sale(days: int = 3, **changes: object) -> StoreScenario:
    """One size 8, sold at 3 PM on day one and keyed in at 10:30 on day two."""
    return store_with(buys_8(), days=days, late_entries={"r1": HALF_PAST_TEN}, **changes)


def run(*scenarios: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=1, scenarios=scenarios, code_revision="test")


def closing(result: RunResult, variant_id: str = SIZE_8) -> list[tuple[int, int]]:
    """The shelf and the record of one variant at each close."""
    shelf = [b.physical_units for b in result.hidden.balances if b.variant_id == variant_id]
    record = [s.recorded_units for s in result.observed.snapshots if s.variant_id == variant_id]
    return list(zip(shelf, record, strict=True))


def adds_up(result: RunResult) -> bool:
    return reconcile(result.observed, result.hidden) == ()


def posted(result: RunResult, kind: str = "sale") -> list[tuple[date, str]]:
    return [(p.day, p.reference) for p in result.observed.postings if p.kind == kind]


# --- The sale and the stock ---


def test_a_late_sale_has_the_time_it_was_made_and_the_later_time_it_was_keyed_in() -> None:
    result = run(one_late_sale())
    (sale,) = result.observed.sales
    assert (sale.at, sale.day) == (at(DAY_ONE, 15), DAY_ONE)
    assert sale.available_at == at(DAY_TWO, 10, 30)
    assert (sale.variant_id, sale.units, sale.paid_cents) == (SIZE_8, 1, 12000)


def test_the_shelf_goes_down_at_once_and_the_record_when_the_sale_is_keyed_in() -> None:
    result = run(one_late_sale())
    assert closing(result) == [(4, 5), (4, 4), (4, 4)]
    # The sale itself is what arrives. Nobody corrected anything.
    assert result.observed.adjustments == ()
    assert adds_up(result)


def test_a_late_sale_empties_the_shelf_for_the_next_shopper() -> None:
    scenario = store_with(
        buys_8(), buys_8("r2", hour=16), size_8_units=1, late_entries={"r1": HALF_PAST_TEN}
    )
    result = run(scenario)
    assert [o.fulfilled_variant for o in result.hidden.outcomes] == [SIZE_8, None]
    assert closing(result)[0] == (0, 1)


def test_the_price_is_that_of_the_day_it_was_sold() -> None:
    result = run(one_late_sale(office=Bookkeeper(cheap_days=(DAY_ONE,))))
    assert [(s.paid_cents, s.discount_bps) for s in result.observed.sales] == [(9000, 2500)]
    result = run(one_late_sale(office=Bookkeeper(cheap_days=(DAY_TWO,))))
    assert [(s.paid_cents, s.discount_bps) for s in result.observed.sales] == [(12000, 0)]


def test_the_shoppers_outcome_is_the_same_whenever_the_sale_is_keyed_in() -> None:
    late, on_time = run(one_late_sale()), run(store_with(buys_8()))
    (sale,) = late.observed.sales
    (outcome,) = late.hidden.outcomes
    assert outcome.sale_event_id == sale.event_id
    assert replace(outcome, sale_event_id=None) == replace(
        on_time.hidden.outcomes[0], sale_event_id=None
    )


def test_a_request_marked_late_that_ends_without_a_sale_leaves_nothing_to_key_in() -> None:
    result = run(one_late_sale(size_8_units=0))
    assert result.observed.sales == result.hidden.late_entries == ()
    assert [o.sale_event_id for o in result.hidden.outcomes] == [None]
    assert closing(result) == [(0, 0)] * 3


def test_a_late_sale_of_an_alternative_lowers_the_record_of_what_was_sold() -> None:
    request = buys_8(alternatives=(SIZE_9,))
    result = run(store_with(request, size_8_units=0, late_entries={"r1": HALF_PAST_TEN}))
    assert closing(result, SIZE_8) == [(0, 0)] * 3
    assert closing(result, SIZE_9) == [(4, 5), (4, 4), (4, 4)]
    assert adds_up(result)


def test_the_ledger_takes_a_late_sale_off_the_record_once_and_only_later() -> None:
    stock = Inventory({SIZE_8: 2})
    stock.sell("r1", SIZE_8, on_record=False)
    assert (stock.physical(SIZE_8), stock.recorded(SIZE_8)) == (1, 2)
    stock.enter_sale("entry/r1", SIZE_8)
    assert (stock.physical(SIZE_8), stock.recorded(SIZE_8)) == (1, 1)
    with pytest.raises(ValueError, match="already applied"):
        stock.enter_sale("entry/r1", SIZE_8)
    assert stock.recorded(SIZE_8) == 1


# --- The hidden row ---


def test_only_the_hidden_layer_says_why_a_sale_was_late() -> None:
    result = run(one_late_sale())
    (sale,) = result.observed.sales
    (late,) = result.hidden.late_entries
    assert late == SaleEnteredLate(
        run_id="run-1",
        store_id="store-0",
        event_id="entry/r1",
        sequence=late.sequence,
        at=at(DAY_ONE, 15),
        entered_at=at(DAY_TWO, 10, 30),
        variant_id=SIZE_8,
        observed_event_id=sale.event_id,
        cause="connection down",
    )
    # An observed row has the same columns as before, late or not.
    assert {f.name for f in fields(sale)} == {
        *("run_id", "store_id", "event_id", "sequence", "at", "available_at", "day"),
        *("variant_id", "units", "paid_cents", "currency", "discount_bps"),
    }
    values = {
        value
        for table in fields(result.observed)
        for row in getattr(result.observed, table.name)
        for value in vars(row).values()
    }
    assert not values & {"connection down", "entry/r1", "r1"}
    assert not {"cause", "entered_at"} & {
        *FEATURE_ALLOWLIST,
        *(f.name for f in fields(FeatureRow)),
        *(
            f.name
            for t in fields(result.observed)
            for row in getattr(result.observed, t.name)
            for f in fields(row)
        ),
    }


def test_another_reason_changes_nothing_the_store_can_see() -> None:
    plain = one_late_sale()
    other = replace(plain, late_entries={"r1": replace(HALF_PAST_TEN, cause="written on paper")})
    assert run(plain).observed == run(other).observed
    assert run(plain).hidden != run(other).hidden


def test_until_it_is_keyed_in_nothing_in_the_records_shows_that_a_sale_is_missing() -> None:
    # Until then the store's own rows are those of a store where nobody bought, also after the
    # opening, when a box has come in and the prices are new.
    def busy_morning() -> Bookkeeper:
        box = Delivery("po-1/final", "po-1", SIZE_9, 4)
        return Bookkeeper(cheap_days=(DAY_TWO,), boxes={DAY_TWO: (box,)})

    late = run(one_late_sale(office=busy_morning())).observed
    nobody = run(store_with(office=busy_morning())).observed
    for cutoff in (at(DAY_TWO, 9), at(DAY_TWO, 10) + A_MOMENT, at(DAY_TWO, 10, 30)):
        assert late.visible_before(cutoff) == nobody.visible_before(cutoff)
    seen = late.visible_before(at(DAY_TWO, 10, 30))
    assert seen.receipts and seen.price_changes and not seen.sales
    assert late.visible_before(at(DAY_TWO, 10, 30) + A_MOMENT).sales


def numbers_are_without_a_gap(observed: ObservedLog) -> bool:
    """Whether the store's rows are numbered 1, 2, 3 and so on, with none left out."""
    numbers = {
        row.sequence
        for table in fields(observed)
        if table.name not in ("stores", "store_days")  # these have numbers of their own
        for row in getattr(observed, table.name)
    }
    return max(numbers, default=0) == len(numbers)


def a_store_with_much_going_on(days: int = 4) -> StoreScenario:
    """Late sales on two days, a day shut in between, and an owner who is busy every morning."""
    office = Bookkeeper(
        recounts={DAY_TWO: (SIZE_8, SIZE_9), DAY_THREE: (SIZE_8,), DAY_FIVE: (SIZE_8,)},
        boxes={DAY_TWO: (Delivery("po-1/final", "po-1", SIZE_8, 4),)},
        cheap_days=(DAY_TWO, DAY_FOUR),
    )
    requests = [
        buys_8("r1", DAY_ONE, 11),
        buys_8("r2", DAY_ONE, 15, return_after_days=1),
        buys_8("r3", DAY_ONE, 16),
        Request("r4", at(DAY_TWO, 10, 10), SIZE_9),  # before the slips of yesterday
        buys_8("r5", DAY_TWO, 12),
        buys_8("r6", DAY_TWO, 17, return_after_days=1),
    ]
    late = {"r2": HALF_PAST_TEN, "r3": HALF_PAST_TEN, "r6": ON_PAPER}
    visits = {
        "r2": ReturnVisit(timedelta(minutes=20), sellable=True, reason="unworn"),
        "r6": ReturnVisit(timedelta(minutes=5), sellable=True, reason="unworn"),
    }
    # A shorter run has only the shoppers of its own days.
    came = [request for request in requests if request.at < at(DAY_ONE + days * DAY, 0)]
    names = {request.request_id for request in came}
    return store_with(
        *came,
        days=days,
        office=office,
        closed_days=frozenset({DAY_THREE}),
        late_entries={name: entry for name, entry in late.items() if name in names},
        return_visits={name: visit for name, visit in visits.items() if name in names},
    )


def test_no_moment_shows_a_gap_in_the_numbers_of_the_records() -> None:
    result = run(a_store_with_much_going_on())
    observed = result.observed
    assert len(result.hidden.late_entries) == 3
    moments = {row.available_at for t in fields(observed) for row in getattr(observed, t.name)}
    assert len(moments) > 10
    for moment in sorted(moments):
        for cutoff in (moment, moment + A_MOMENT):
            assert numbers_are_without_a_gap(observed.visible_before(cutoff)), cutoff
    assert adds_up(result)


def test_every_row_points_only_at_rows_that_are_there_already() -> None:
    observed = run(a_store_with_much_going_on()).observed
    entered = {sale.event_id: sale.available_at for sale in observed.sales}
    pointers = [(row.sale_id, row.available_at) for row in observed.returns]
    pointers += [(p.reference, p.available_at) for p in observed.postings]
    assert len(observed.returns) == 2 and len(pointers) == 10
    assert all(entered[sale] <= seen for sale, seen in pointers)
    # At one moment, the sale has the lower number.
    number = {sale.event_id: sale.sequence for sale in observed.sales}
    assert all(number[back.sale_id] < back.sequence for back in observed.returns)


def test_a_late_sale_takes_its_place_among_the_things_that_happen_that_morning() -> None:
    scenario = store_with(
        buys_8("r1"),
        Request("r2", at(DAY_TWO, 10, 29), SIZE_9),
        Request("r3", at(DAY_TWO, 10, 30), SIZE_9),
        office=Bookkeeper(cheap_days=(DAY_TWO,), recounts={DAY_TWO: (SIZE_9,)}),
        late_entries={"r1": HALF_PAST_TEN},
    )
    observed = run(scenario).observed
    rows = (*observed.price_changes, *observed.adjustments, *observed.sales)
    that_day = [row for row in rows if at(DAY_TWO, 9) < row.available_at < at(DAY_TWO, 18)]
    assert [
        (type(row).__name__, row.variant_id, row.at)
        for row in sorted(that_day, key=lambda row: row.sequence)
    ] == [
        ("PriceChange", SIZE_8, at(DAY_TWO, 10)),
        ("ObservedAdjustment", SIZE_9, at(DAY_TWO, 10)),
        ("ObservedSale", SIZE_9, at(DAY_TWO, 10, 29)),
        ("ObservedSale", SIZE_8, at(DAY_ONE, 15)),
        # A shopper who pays at that very moment comes after it.
        ("ObservedSale", SIZE_9, at(DAY_TWO, 10, 30)),
    ]


# --- What the owner sees, and the books ---


def test_the_owner_sees_the_sale_only_once_it_is_keyed_in() -> None:
    office = Bookkeeper()
    run(one_late_sale(office=office))
    unseen = {"sold": 0, "last sale": None, "on day one": 0}
    seen = {"sold": 1, "last sale": DAY_ONE, "on day one": 1}
    assert office.seen == {
        ("morning", DAY_ONE): {"record": 5, **unseen},
        ("evening", DAY_ONE): {"record": 5, **unseen},
        # Half an hour before it is keyed in, the record still has the pair.
        ("morning", DAY_TWO): {"record": 5, **unseen},
        ("evening", DAY_TWO): {"record": 4, **seen},
        ("morning", DAY_THREE): {"record": 4, **seen},
        ("evening", DAY_THREE): {"record": 4, **seen},
    }


def test_the_money_of_a_late_sale_is_in_the_books_one_evening_later() -> None:
    result = run(one_late_sale())
    (sale,) = result.observed.sales
    assert posted(result) == [(DAY_TWO, sale.event_id)]
    assert [row.cash_cents for row in result.observed.cash] == [0, 12000, 12000]


def test_two_late_days_in_a_row_post_every_sale_exactly_once() -> None:
    requests = [
        buys_8("r1", DAY_ONE, 11),
        buys_8("r2", DAY_ONE, 15),
        buys_8("r3", DAY_TWO, 10),  # on time, and before yesterday's sale is in
        buys_8("r4", DAY_TWO, 15),
        buys_8("r5", DAY_THREE, 11),
    ]
    late = {"r2": HALF_PAST_TEN, "r4": ON_PAPER}
    result = run(store_with(*requests, days=4, late_entries=late))
    name = {o.sale_event_id: o.event_id for o in result.hidden.outcomes}
    assert [(day, name[sale]) for day, sale in posted(result)] == [
        (DAY_ONE, "r1"),
        (DAY_TWO, "r3"),
        (DAY_TWO, "r2"),
        (DAY_THREE, "r4"),
        (DAY_THREE, "r5"),
    ]
    assert [row.cash_cents for row in result.observed.cash] == [12000, 36000, 60000, 60000]
    assert closing(result) == [(3, 4), (1, 2), (0, 0), (0, 0)]
    assert adds_up(result)


def a_sale(name: str, made: datetime, entered: datetime) -> ObservedSale:
    return ObservedSale("run-1", "store-0", name, 1, made, entered, DAY_ONE, SIZE_8, 1, 1, "CAD")


def test_asking_every_evening_since_the_last_one_gives_every_sale_once() -> None:
    # Also a sale that got in at the very moment of a close, or while the store was shut.
    noon, close, night = at(DAY_ONE, 12), at(DAY_ONE, 18), at(DAY_ONE, 23)
    records = OwnerRecords({SIZE_8: 5})
    records.add(a_sale("on time", noon, noon))
    records.add(a_sale("at the close", noon, close))
    records.add(a_sale("at night", noon, night))
    evenings = [at(DAY_ONE, 18), at(DAY_TWO, 18), at(DAY_THREE, 18)]
    since, got = at(DAY_ONE, 9), []
    for evening in evenings:
        view = records.view_at(evening)
        got.append([sale.event_id for sale in view.sales_entered_since(since)])
        since = evening
    assert got == [["on time"], ["at the close", "at night"], []]


# --- When it is keyed in ---


def test_the_records_can_be_keyed_in_at_the_very_opening() -> None:
    at_opening = LateEntry(timedelta(0), "connection down")
    office = Bookkeeper()
    result = run(replace(one_late_sale(office=office), late_entries={"r1": at_opening}))
    (sale,) = result.observed.sales
    assert sale.available_at == at(DAY_TWO, 10)
    # What gets in exactly now is not known yet.
    assert office.seen["morning", DAY_TWO]["sold"] == 0
    assert office.seen["evening", DAY_TWO]["sold"] == 1


def test_the_next_opening_is_on_the_stores_clock_when_the_clocks_change() -> None:
    # The clocks go forward in the night to Sunday March 8, 2026.
    saturday, sunday = date(2026, 3, 7), date(2026, 3, 8)
    request = buys_8(day=saturday)
    result = run(store_with(request, days=8, late_entries={"r1": HALF_PAST_TEN}))
    (sale,) = result.observed.sales
    assert sale.available_at == at(sunday, 10, 30)
    assert sale.available_at - sale.at == timedelta(hours=18, minutes=30)


def test_a_late_sale_on_the_last_day_is_there_and_gets_in_after_the_run() -> None:
    result = run(one_late_sale(days=1))
    (sale,) = result.observed.sales
    (late,) = result.hidden.late_entries
    assert sale.available_at == late.entered_at == at(DAY_TWO, 10, 30)
    assert late.observed_event_id == sale.event_id == result.hidden.outcomes[0].sale_event_id
    # Within the run the record never went down and the money never got into the books.
    assert closing(result) == [(4, 5)]
    assert posted(result) == []
    assert [row.cash_cents for row in result.observed.cash] == [0]
    assert result.observed.visible_before(at(DAY_ONE, 23)).sales == ()
    assert adds_up(result)


@pytest.mark.parametrize("last_day", [DAY_ONE, DAY_TWO], ids=["next day open", "next day shut"])
def test_a_run_that_ends_on_a_late_day_is_the_first_part_of_a_longer_one(last_day: date) -> None:
    days = (last_day - DAY_ONE).days + 1
    short, whole = (run(a_store_with_much_going_on(n)).observed for n in (days, 5))
    over = at(last_day, 18) + A_MOMENT
    openings = [at(DAY_ONE + n * DAY, 10) + timedelta(seconds=1) for n in range(days)]
    for cutoff in (*openings, over):
        assert short.visible_before(cutoff) == whole.visible_before(cutoff), cutoff
    waiting = [sale for sale in short.sales if sale.available_at > over]
    assert waiting
    # What is keyed in after the end has the time it has in the longer run, also when that is
    # the moment its buyer is back. Only its number is another: the longer run first writes the
    # rows of the days in between.
    entered = {sale.at: sale.available_at for sale in whole.sales}
    assert {sale.at: entered[sale.at] for sale in short.sales} == {
        sale.at: sale.available_at for sale in short.sales
    }
    if last_day == DAY_ONE:
        assert sorted(s.available_at for s in waiting) == [at(DAY_TWO, 10, 20), at(DAY_TWO, 10, 30)]
    else:
        assert [sale.available_at for sale in waiting] == [at(DAY_FOUR, 10, 5)]


# --- Late sales and the other things that happen in a morning ---


def test_a_count_before_the_entry_corrects_the_record_and_the_entry_lowers_it_again() -> None:
    # The owner counts at the opening. The slip of yesterday still lies on the desk, so the count
    # finds one pair too few and says so. Half an hour later the slip takes the pair off again.
    result = run(one_late_sale(office=Bookkeeper(recounts={DAY_TWO: (SIZE_8,)})))
    (count,) = result.observed.adjustments
    (sale,) = result.observed.sales
    assert count.available_at == at(DAY_TWO, 10) < sale.available_at
    assert count.sequence < sale.sequence
    # Worked out from what the store's own rows say at that moment, and the shelf: 4 - 5.
    (known,) = [
        row.recorded_units
        for row in result.observed.visible_before(count.available_at).snapshots
        if row.variant_id == SIZE_8
    ]
    assert (known, count.delta_units) == (5, -1)
    assert closing(result) == [(4, 5), (4, 3), (4, 3)]
    assert adds_up(result)


def test_a_count_at_the_very_moment_of_the_entry_finds_nothing_wrong() -> None:
    office = Bookkeeper(recounts={DAY_TWO: (SIZE_8,)})
    at_opening = LateEntry(timedelta(0), "connection down")
    result = run(replace(one_late_sale(office=office), late_entries={"r1": at_opening}))
    assert [row.delta_units for row in result.observed.adjustments] == [0]
    assert closing(result) == [(4, 5), (4, 4), (4, 4)]
    assert adds_up(result)


def test_a_pair_that_comes_back_before_its_sale_was_keyed_in_has_its_sale_looked_up_first() -> None:
    # Back at five past ten, while the pile of paper slips is due at half past.
    visit = ReturnVisit(timedelta(minutes=5), sellable=True, reason="unworn")
    scenario = store_with(
        buys_8("r0", hour=14),
        buys_8("r1", return_after_days=1),
        buys_8("r2", hour=16),
        return_visits={"r1": visit},
        late_entries=dict.fromkeys(("r0", "r1", "r2"), HALF_PAST_TEN),
    )
    result = run(scenario)
    (back,) = result.observed.returns
    entered = {sale.event_id: sale.available_at for sale in result.observed.sales}
    assert back.at == back.available_at == at(DAY_TWO, 10, 5)
    # No moment shows a refund of a sale the store does not have. The other two slips wait.
    assert entered[back.sale_id] == back.available_at
    assert sorted(entered.values()) == [at(DAY_TWO, 10, 5), *[at(DAY_TWO, 10, 30)] * 2]
    assert {row.observed_event_id: row.entered_at for row in result.hidden.late_entries} == entered
    # Three sold, one back.
    assert closing(result) == [(2, 5), (3, 3), (3, 3)]
    assert [day for day, _ in posted(result)] == [DAY_TWO] * 3
    assert posted(result, "refund") == [(DAY_TWO, back.sale_id)]
    assert adds_up(result)


def test_a_pair_that_comes_back_after_its_sale_was_keyed_in_changes_nothing_about_it() -> None:
    visit = ReturnVisit(timedelta(hours=2), sellable=True, reason="unworn")
    for days_later in (1, 2):
        request = buys_8(return_after_days=days_later)
        scenario = store_with(
            request, return_visits={"r1": visit}, late_entries={"r1": HALF_PAST_TEN}
        )
        result = run(scenario)
        (sale,), (back,) = result.observed.sales, result.observed.returns
        assert sale.available_at == at(DAY_TWO, 10, 30)
        assert (back.sale_id, back.day) == (sale.event_id, DAY_ONE + days_later * DAY)
        assert adds_up(result)


# --- What a forecast is shown ---


def test_the_daily_features_have_the_sale_after_its_entry_and_not_before() -> None:
    observed = run(one_late_sale()).observed
    entered = at(DAY_TWO, 10, 30)

    def day_one(cutoff: datetime) -> FeatureRow:
        rows = daily_features(observed, cutoff)
        return next(r for r in rows if (r.day, r.variant_id) == (DAY_ONE, SIZE_8))

    without = FeatureRow("store-0", SIZE_8, DAY_ONE, 0, 0, 0, 5)
    for cutoff in (at(DAY_ONE, 19), at(DAY_TWO, 9), entered):
        assert day_one(cutoff) == without
    # It counts for the day it was made. That day's closing record stays what it was.
    assert day_one(entered + A_MOMENT) == replace(without, units_sold=1, paid_cents=12000)


def test_the_sales_tables_have_the_sale_after_its_entry_and_not_before(tmp_path: Path) -> None:
    # Sold on Sunday, the last day of the first week, and keyed in on Monday.
    sunday, monday = DAY_ONE + 6 * DAY, DAY_ONE + 7 * DAY
    scenario = store_with(
        buys_8("r0", DAY_TWO),
        buys_8("r1", sunday),
        days=14,
        late_entries={"r1": HALF_PAST_TEN},
    )
    run_dir = write_run(run(scenario), tmp_path)
    entered = at(monday, 10, 30)
    after = entered + A_MOMENT

    def week(cutoff: datetime) -> list[tuple[object, ...]]:
        table = weekly_sales_table(run_dir, cutoff=cutoff)
        return table.select("week_start", "y", "paid_cents").rows()

    def sundays_units(cutoff: datetime) -> list[float]:
        table = daily_sales_table(run_dir, level="style_color", cutoff=cutoff)
        return table.filter(date=sunday)["y"].to_list()

    # On Sunday evening the week is over, and it is one sale short.
    for cutoff in (at(sunday, 19), entered):
        assert week(cutoff) == [(DAY_ONE, 1.0, 12000)]
        assert sundays_units(cutoff) == [0.0]
    assert week(after) == [(DAY_ONE, 2.0, 24000)]
    assert sundays_units(after) == [1.0]


# --- The stock check ---


def test_the_check_takes_a_late_sale_off_the_shelf_and_off_the_record_on_two_days() -> None:
    result = run(one_late_sale())
    # As if it had been keyed in at once: then the record should have gone down on day one.
    sales = tuple(replace(sale, available_at=sale.at) for sale in result.observed.sales)
    problems = reconcile(replace(result.observed, sales=sales), result.hidden)
    assert [(p.day, p.ledger, p.expected, p.found) for p in problems] == [
        (DAY_ONE, "recorded", 4, 5),
        (DAY_TWO, "recorded", 5, 4),
    ]


# --- What a run refuses ---


@dataclass(frozen=True)
class OneSpell:
    """Troubles with one late spell, given by hand, and nothing else."""

    spell: LateSpell | None = None
    on: date = DAY_ONE
    asked: list[date] = field(default_factory=list)

    def return_visit(self, request_id: str, day: BusinessDay) -> ReturnVisit | None:
        return None

    def losses_on(self, day: BusinessDay, shelf: Mapping[str, int]) -> tuple[Loss, ...]:
        return ()

    def typed_units(self, delivery: Delivery) -> int:
        return delivery.received

    def late_spell(self, day: BusinessDay) -> LateSpell | None:
        self.asked.append(day.day)
        return self.spell if day.day == self.on else None


FROM_THREE = LateSpell(at(DAY_ONE, 15), HALF_PAST_TEN)


@pytest.mark.parametrize(
    ("scenario", "message"),
    [
        (store_with(buys_8(), late_entries={"r9": HALF_PAST_TEN}), "r9"),
        (store_with(buys_8(), late_entries={"r1": LateEntry(-A_MOMENT, "x")}), "r1.*closed"),
        (
            store_with(buys_8(), late_entries={"r1": LateEntry(timedelta(hours=8), "x")}),
            "r1.*closed",
        ),
        (
            store_with(troubles=OneSpell(replace(FROM_THREE, begins_at=at(DAY_ONE, 9)))),
            f"{DAY_ONE}.*closed",
        ),
        (
            store_with(troubles=OneSpell(replace(FROM_THREE, begins_at=at(DAY_ONE, 18)))),
            f"{DAY_ONE}.*closed",
        ),
    ],
    ids=[
        "a sale of nobody",
        "keyed in before opening",
        "keyed in at closing time",
        "a spell before opening",
        "a spell from the close",
    ],
)
def test_an_impossible_late_entry_is_refused(scenario: StoreScenario, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        run(scenario)


# --- A late spell ---


def test_a_spell_makes_every_sale_late_from_its_first_moment_until_the_close() -> None:
    requests = [
        buys_8("r1", hour=11),
        Request("r2", at(DAY_ONE, 15) - A_MOMENT, SIZE_8),
        buys_8("r3", hour=15),  # at the very moment it begins
        buys_8("r4", hour=17),
        buys_8("r5", DAY_TWO, hour=17),
    ]
    troubles = OneSpell(FROM_THREE)
    result = run(store_with(*requests, troubles=troubles))
    late = {row.event_id for row in result.hidden.late_entries}
    assert late == {"entry/r3", "entry/r4"}
    assert {s.at: s.available_at for s in result.observed.sales if s.at != s.available_at} == {
        at(DAY_ONE, 15): at(DAY_TWO, 10, 30),
        at(DAY_ONE, 17): at(DAY_TWO, 10, 30),
    }
    assert closing(result) == [(1, 3), (0, 0), (0, 0)]
    assert troubles.asked == [DAY_ONE, DAY_TWO, DAY_THREE]
    assert adds_up(result)


def test_a_sale_written_down_by_hand_as_late_goes_before_the_drawn_spell() -> None:
    result = run(store_with(buys_8(), late_entries={"r1": ON_PAPER}, troubles=OneSpell(FROM_THREE)))
    (late,) = result.hidden.late_entries
    assert (late.entered_at, late.cause) == (at(DAY_TWO, 10, 45), "written on paper")


# --- Saved, read back and split by store ---


def test_late_entries_survive_the_disk_and_can_be_split_by_store(tmp_path: Path) -> None:
    scenarios = [replace(one_late_sale(), store=FixtureStore(store_id=name)) for name in ("a", "b")]
    result = run(*scenarios)
    split = [result.hidden.for_store(name).late_entries for name in ("a", "b")]
    assert [len(rows) for rows in split] == [1, 1]
    run_dir = run_to_disk(
        run_id="run-1", seed=1, scenarios=scenarios, root=tmp_path, code_revision="test"
    )
    assert read_observed(run_dir) == result.observed
    assert read_hidden(run_dir) == result.hidden


def test_every_number_in_the_records_is_used_once() -> None:
    requests = [buys_8("r1"), buys_8("r2", DAY_TWO, 11), buys_8("r3", DAY_THREE)]
    result = run(store_with(*requests, late_entries={"r1": HALF_PAST_TEN, "r3": HALF_PAST_TEN}))
    own_numbers = {"opening_stock", "stores", "store_days"}
    tables = {f.name for f in fields(ObservedLog)} - own_numbers
    rows = [row for table in tables for row in getattr(result.observed, table)]
    assert sorted(row.sequence for row in rows) == list(range(1, len(rows) + 1))
    # The table is in the order the sales reached the records.
    sales = result.observed.sales
    assert [s.sequence for s in sales] == sorted(s.sequence for s in sales)


# --- Late spells drawn from a seed ---

SEED = 42


def store_that_is_late(chance: float = max(LATE_DAY_CHANCES)) -> str:
    return next(f"store-{n}" for n in range(100) if late_day_chance(SEED, f"store-{n}") == chance)


def drawn(store_id: str, seed: int = SEED, **switches: bool) -> DrawnTroubles:
    return DrawnTroubles(seed=seed, store_id=store_id, **switches)


def days_from(first: date, count: int) -> tuple[BusinessDay, ...]:
    return business_days(FixtureStore(), first, count)


def spells(
    troubles: Troubles, days: tuple[BusinessDay, ...]
) -> dict[date, tuple[timedelta, timedelta, str]]:
    found = {}
    for day in days:
        spell = troubles.late_spell(day)
        if spell is not None:
            begins = spell.begins_at - day.opens_at
            found[day.day] = (begins, spell.entry.after_opening, spell.entry.cause)
    return found


def test_each_store_has_its_own_chance_of_a_late_day_for_good() -> None:
    chances = Counter(late_day_chance(SEED, f"store-{n}") for n in range(300))
    assert LATE_DAY_CHANCES == (0, 0.01, 0.03)
    assert set(chances) == set(LATE_DAY_CHANCES)
    assert min(chances.values()) > 60
    assert late_day_chance(SEED, "store-0") == late_day_chance(SEED, "store-0")


def test_spells_come_at_the_stores_rate_and_begin_and_end_when_they_should() -> None:
    days = days_from(DAY_ONE, 10_000)
    open_for = days[0].closes_at - days[0].opens_at
    for chance in LATE_DAY_CHANCES:
        found = spells(drawn(store_that_is_late(chance)), days)
        expected = chance * len(days)
        assert abs(len(found) - expected) <= 4 * expected**0.5
    begins, waits, causes = zip(*found.values(), strict=True)
    assert all(timedelta(0) <= begin < open_for for begin in begins)
    assert min(begins) < open_for / 20 and max(begins) > open_for * 19 / 20
    assert MOST_MINUTES_AFTER_OPENING == 120
    assert {wait.total_seconds() % 60 for wait in waits} == {0}
    assert timedelta(0) <= min(waits) < timedelta(minutes=10)
    assert timedelta(minutes=110) < max(waits) <= timedelta(minutes=120)
    assert set(causes) == set(LATE_CAUSES) == {"connection down", "written on paper"}
    assert min(Counter(causes).values()) > len(causes) / 3


def test_a_spell_follows_from_the_seed_the_store_and_the_day_and_nothing_else() -> None:
    days = days_from(DAY_ONE, 1000)
    name = store_that_is_late()
    found = spells(drawn(name), days)
    assert len(found) > 10
    # Not all on one day of the week or at one hour: each day has a draw of its own.
    assert len(set(found.values())) == len(found)
    assert spells(drawn(name), days[::-1]) == found
    assert spells(drawn(name), days[500:]) == {d: s for d, s in found.items() if d >= days[500].day}
    assert spells(drawn(name, returns=False, shrinkage=False, receipt_errors=False), days) == found
    twin = next(
        f"store-{n}"
        for n in range(100)
        if f"store-{n}" != name and late_day_chance(SEED, f"store-{n}") == max(LATE_DAY_CHANCES)
    )
    assert spells(drawn(twin), days) != found
    assert spells(drawn(name, late_entries=False), days) == {}


def test_the_settings_say_every_interim_value_of_the_late_entries() -> None:
    name = store_that_is_late()
    settings = drawn(name).settings()["late_entries"]
    assert settings["late_day_chance"] == max(LATE_DAY_CHANCES)
    assert settings["chances_drawn_from"] == list(LATE_DAY_CHANCES)
    assert settings["causes"] == list(LATE_CAUSES)
    assert settings["most_minutes_after_opening"] == MOST_MINUTES_AFTER_OPENING
    assert settings["rule"]
    assert "late_entries" not in drawn(name, late_entries=False).settings()
