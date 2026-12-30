"""Days a store stays shut, and what a store's own rows say about its hours.

These are small stores written by hand, so each test shows one rule by itself. That a generated
store and its shoppers know the same closed days is tested in tests/integration/.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, replace
from datetime import date, datetime, timedelta

import pytest
from sim_fixture import DAY_ONE, DAY_THREE, DAY_TWO, SIZE_8, SIZE_9, FixtureStore, at
from sim_fixture import two_size_store as plain_store

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import (
    DayDemand,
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
    VariantInfo,
    Visible,
)
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.observations.observed import StoreDay, StoreProfile
from jambo_ml.simulate.reconcile import reconcile

PRICES = {SIZE_8: 12000, SIZE_9: 12000}
DAY = timedelta(days=1)
DAY_FOUR, DAY_FIVE = DAY_ONE + 3 * DAY, DAY_ONE + 4 * DAY
HALF_PAST_TEN = LateEntry(timedelta(minutes=30), "connection down")
AT_NOON = ReturnVisit(timedelta(hours=2), sellable=True, reason="unworn")


@dataclass
class SmallOffice:
    """An owner who follows a table of mornings and places one order on the first evening."""

    mornings: Mapping[date, Morning] = field(default_factory=dict)
    evenings: list[date] = field(default_factory=list)

    def fresh(self) -> "SmallOffice":
        return self

    def morning(self, day: BusinessDay, visible: Visible) -> Morning:
        return self.mornings.get(day.day, Morning(price_cents=PRICES))

    def evening(self, day: BusinessDay, visible: Visible) -> Evening:
        self.evenings.append(day.day)
        order = PlacedOrder("po-1", SIZE_8, "supplier-1", 4, 5000, DAY_ONE, DAY_TWO)
        orders = (order,) if day.day == DAY_ONE else ()
        return Evening(cash_cents=0, payable_cents=0, orders=orders)


@dataclass(frozen=True)
class EagerTroubles:
    """Something goes wrong on every day it is asked about. It notes which days those were."""

    asked: list[tuple[str, date]] = field(default_factory=list)

    def return_visit(self, request_id: str, day: BusinessDay) -> ReturnVisit | None:
        self.asked.append(("return", day.day))
        return AT_NOON

    def losses_on(self, day: BusinessDay, shelf: Mapping[str, int]) -> tuple[Loss, ...]:
        self.asked.append(("losses", day.day))
        return (Loss(f"loss/{day.day}", day.opens_at, SIZE_9, 1, "theft"),)

    def typed_units(self, delivery: Delivery) -> int:
        return delivery.received

    def late_spell(self, day: BusinessDay) -> LateSpell | None:
        self.asked.append(("late", day.day))
        return LateSpell(day.opens_at, HALF_PAST_TEN)


def store_with(
    *requests: Request,
    closed: tuple[date, ...] = (),
    days: int = 4,
    office: SmallOffice | None = None,
    **changes: object,
) -> StoreScenario:
    scenario = plain_store(size_8_units=5, size_9_units=5, days=days, requests=requests)

    def boot(variant_id: str, index: int) -> VariantInfo:
        return VariantInfo(
            variant_id, "boot", "black", str(index), index, "supplier-1", DAY_ONE, 5000, 12000
        )

    return replace(
        scenario,
        variants=(boot(SIZE_8, 8), boot(SIZE_9, 9)),
        back_office=office or SmallOffice(),
        closed_days=frozenset(closed),
        **changes,
    )


def buys_8(name: str = "r1", day: date = DAY_ONE, hour: int = 15, **changes: object) -> Request:
    return replace(Request(name, at(day, hour), SIZE_8), **changes)


def run(*scenarios: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=1, scenarios=scenarios, code_revision="test")


def closing(result: RunResult, variant_id: str = SIZE_8) -> list[tuple[int, int]]:
    """The shelf and the record of one variant at each close."""
    shelf = [b.physical_units for b in result.hidden.balances if b.variant_id == variant_id]
    record = [s.recorded_units for s in result.observed.snapshots if s.variant_id == variant_id]
    return list(zip(shelf, record, strict=True))


def adds_up(result: RunResult) -> bool:
    return reconcile(result.observed, result.hidden) == ()


# --- Nobody comes in ---


def test_a_request_on_a_closed_day_is_refused() -> None:
    with pytest.raises(ValueError, match="'r1'.*store-0 is closed"):
        run(store_with(buys_8(day=DAY_TWO), closed=(DAY_TWO,)))


@dataclass(frozen=True)
class SomeDemand:
    """A demand source with a set number of visits a day, and one request on day two."""

    visits: int
    request: Request | None = None

    def requests_for(self, day: BusinessDay, discount_bps: Mapping[str, int]) -> DayDemand:
        asks = self.request is not None and day.opens_at <= self.request.at < day.closes_at
        return DayDemand(self.visits, (self.request,) if asks else ())


def test_shoppers_on_a_closed_day_are_refused_even_when_they_only_look() -> None:
    # The runtime and the demand source would disagree about which days the store is open.
    for demand in (SomeDemand(3), SomeDemand(3, buys_8(day=DAY_TWO))):
        with pytest.raises(ValueError, match=f"{DAY_TWO}.*closed"):
            run(store_with(closed=(DAY_TWO,), demand=demand))
        run(store_with(demand=demand))
    quiet = run(store_with(closed=(DAY_TWO,), demand=SomeDemand(0)))
    assert [(row.day, row.visits) for row in quiet.hidden.traffic][1] == (DAY_TWO, 0)


def test_a_loss_on_a_closed_day_is_refused_and_none_is_drawn() -> None:
    lost = Loss("loss-1", at(DAY_TWO, 12), SIZE_8, 1, "theft")
    with pytest.raises(ValueError, match="'loss-1'.*store-0 is closed"):
        run(store_with(closed=(DAY_TWO,), losses=(lost,)))
    result = run(store_with(closed=(DAY_TWO, DAY_THREE), troubles=EagerTroubles()))
    assert [row.day for row in result.hidden.losses] == [DAY_ONE, DAY_FOUR]
    assert adds_up(result)


def test_what_goes_wrong_is_only_asked_about_open_days() -> None:
    troubles = EagerTroubles()
    run(store_with(closed=(DAY_TWO,), troubles=troubles))
    for kind in ("losses", "late"):
        assert [day for name, day in troubles.asked if name == kind] == [
            DAY_ONE,
            DAY_THREE,
            DAY_FOUR,
        ]


# --- Returns ---


@pytest.mark.parametrize(
    ("closed", "comes_back"),
    [
        ((), DAY_TWO),
        ((DAY_TWO,), DAY_THREE),
        ((DAY_TWO, DAY_THREE), DAY_FOUR),
        ((DAY_THREE,), DAY_TWO),
        ((DAY_TWO, DAY_THREE, DAY_FOUR), None),
    ],
    ids=["open", "one day shut", "two days shut", "shut on another day", "shut until the end"],
)
def test_a_buyer_who_finds_the_store_shut_comes_back_on_the_next_open_day(
    closed: tuple[date, ...], comes_back: date | None
) -> None:
    drawn = store_with(buys_8(return_after_days=1), closed=closed, troubles=EagerTroubles())
    written = replace(drawn, troubles=None, return_visits={"r1": AT_NOON})
    for result in (run(written), run(drawn)):
        assert adds_up(result)
        if comes_back is None:
            assert result.observed.returns == result.hidden.return_reasons == ()
        else:
            (back,) = result.observed.returns
            assert (back.day, back.at) == (comes_back, at(comes_back, 12))


# --- Late sales ---


def test_a_late_sale_waits_for_the_next_day_the_store_is_open() -> None:
    result = run(
        store_with(buys_8(), closed=(DAY_TWO, DAY_THREE), late_entries={"r1": HALF_PAST_TEN})
    )
    (sale,) = result.observed.sales
    assert sale.available_at == at(DAY_FOUR, 10, 30)
    assert closing(result) == [(4, 5), (4, 5), (4, 5), (4, 4)]
    assert adds_up(result)


def test_a_late_sale_keeps_its_price_when_the_price_changes_while_the_store_is_shut() -> None:
    cheap = Morning(price_cents={**PRICES, SIZE_8: 9000}, discount_bps={SIZE_8: 2500})
    result = run(
        store_with(
            buys_8(),
            closed=(DAY_TWO,),
            office=SmallOffice({DAY_TWO: cheap}),
            late_entries={"r1": HALF_PAST_TEN},
        )
    )
    assert [row.day for row in result.observed.price_changes] == [DAY_TWO, DAY_THREE]
    assert [(s.paid_cents, s.discount_bps) for s in result.observed.sales] == [(12000, 0)]


def test_a_late_sale_of_the_last_open_day_waits_for_an_opening_after_the_run() -> None:
    # The run ends on day two, which is a closed day, and the store is still shut on day three.
    scenario = store_with(
        buys_8(), closed=(DAY_TWO, DAY_THREE), days=2, late_entries={"r1": HALF_PAST_TEN}
    )
    (sale,) = run(scenario).observed.sales
    assert sale.available_at == at(DAY_FOUR, 10, 30)
    # A longer run has the same sale. Only its number is another: it is taken at the moment of
    # the entry, and by then the longer run has written the rows of the closed days.
    (same,) = run(replace(scenario, days=5)).observed.sales
    assert replace(same, event_id=sale.event_id, sequence=sale.sequence) == sale
    assert same.sequence > sale.sequence


# --- What goes on as usual ---


def test_the_owners_side_goes_on_as_usual_on_a_closed_day() -> None:
    office = SmallOffice(
        {
            DAY_TWO: Morning(
                price_cents=PRICES,
                deliveries=(Delivery("po-1/final", "po-1", SIZE_8, 4),),
                recounts=(SIZE_9,),
            )
        }
    )
    result = run(store_with(closed=(DAY_TWO,), office=office))
    assert [row.day for row in result.observed.receipts] == [DAY_TWO]
    assert [row.day for row in result.observed.adjustments] == [DAY_TWO]
    assert closing(result) == [(5, 5), (9, 9), (9, 9), (9, 9)]
    assert office.evenings == [DAY_ONE, DAY_TWO, DAY_THREE, DAY_FOUR]
    assert adds_up(result)


def test_a_count_on_a_closed_day_before_the_sale_is_keyed_in_takes_the_pair_off_twice() -> None:
    # The owner counts while the paper slip still lies on the desk. The record is then one short
    # until the next count. Real stores do this to themselves, and the units still add up.
    office = SmallOffice({DAY_TWO: Morning(price_cents=PRICES, recounts=(SIZE_8,))})
    result = run(
        store_with(buys_8(), closed=(DAY_TWO,), office=office, late_entries={"r1": HALF_PAST_TEN})
    )
    assert [row.delta_units for row in result.observed.adjustments] == [-1]
    assert closing(result) == [(4, 5), (4, 4), (4, 3), (4, 3)]
    assert adds_up(result)


# --- The store's own rows about its hours ---


def test_every_day_has_one_row_that_says_whether_the_store_was_open() -> None:
    result = run(store_with(closed=(DAY_TWO,), days=3))
    assert result.observed.store_days == tuple(
        StoreDay(
            run_id="run-1",
            store_id="store-0",
            event_id=f"day/{day}",
            sequence=number,
            at=at(day, 10),
            available_at=at(day, 10),
            day=day,
            opens_at=at(day, 10),
            closes_at=at(day, 18),
            is_open=is_open,
        )
        for number, day, is_open in ((1, DAY_ONE, True), (2, DAY_TWO, False), (3, DAY_THREE, True))
    )


def test_nobody_can_look_up_a_closed_day_before_it_comes() -> None:
    # Closed days after the run are in the scenario, and in no row at all.
    observed = run(store_with(closed=(DAY_THREE, DAY_FIVE))).observed
    assert [row.day for row in observed.store_days] == [DAY_ONE, DAY_TWO, DAY_THREE, DAY_FOUR]
    before = observed.visible_before(at(DAY_THREE, 10)).store_days
    assert [row.is_open for row in before] == [True, True]


def test_the_store_says_where_it_is_and_when_it_opens_once_at_the_first_opening() -> None:
    zone = "America/Los_Angeles"
    store = FixtureStore("store-7", currency="USD", timezone=zone, open_hour=9, close_hour=21)
    result = run(replace(plain_store(days=2, requests=()), store=store), store_with())
    opening = at(DAY_ONE, 9, timezone=zone)
    assert result.observed.for_store("store-7").stores == (
        StoreProfile(
            run_id="run-1",
            store_id="store-7",
            event_id="store",
            sequence=1,
            at=opening,
            available_at=opening,
            timezone=zone,
            currency="USD",
            open_hour=9,
            close_hour=21,
        ),
    )
    assert [row.store_id for row in result.observed.stores] == ["store-0", "store-7"]
    assert {row.closes_at for row in result.observed.for_store("store-7").store_days} == {
        at(day, 21, timezone=zone) for day in (DAY_ONE, DAY_TWO)
    }


def test_the_hours_follow_the_stores_clock_when_the_clocks_change() -> None:
    # The clocks go forward in the night to Sunday March 8, 2026.
    rows = run(store_with(days=8)).observed.store_days
    assert [row.opens_at for row in rows] == [at(DAY_ONE + n * DAY, 10) for n in range(8)]
    assert rows[6].opens_at - rows[5].opens_at == timedelta(hours=23)


def test_neither_table_says_why_or_takes_a_number_from_the_other_rows() -> None:
    result = run(store_with(buys_8(), closed=(DAY_TWO,)))
    common = {"run_id", "store_id", "event_id", "sequence", "at", "available_at"}
    assert {f.name for f in fields(StoreDay)} == common | {
        "day",
        "opens_at",
        "closes_at",
        "is_open",
    }
    assert {f.name for f in fields(StoreProfile)} == common | {
        *("timezone", "currency", "open_hour", "close_hour")
    }
    always_open = run(store_with(buys_8()))
    without = {"store_days": ()}
    assert replace(result.observed, **without) == replace(always_open.observed, **without)


def test_a_date_and_a_moment_are_not_mixed_up() -> None:
    # A moment is never equal to a date, so the store would quietly stay open.
    with pytest.raises(ValueError, match="closed day"):
        run(replace(store_with(), closed_days=frozenset({datetime(2026, 3, 3)})))


# --- A store that closes for good ---


@dataclass
class ClosingOffice(SmallOffice):
    """The same owner, who closes for good after the second day."""

    def fresh(self) -> "ClosingOffice":
        return self

    def morning(self, day: BusinessDay, visible: Visible) -> Morning:
        box = Delivery("po-1/final", "po-1", SIZE_8, 4, 0)
        return Morning(price_cents=PRICES, deliveries=(box,) if day.day == DAY_THREE else ())

    def evening(self, day: BusinessDay, visible: Visible) -> Evening:
        return replace(super().evening(day, visible), closes_for_good=day.day == DAY_TWO)


def test_a_store_that_closes_for_good_ends_like_a_run_that_stops_that_day() -> None:
    def lived(days: int) -> tuple[RunResult, ClosingOffice]:
        office = ClosingOffice()
        # One shopper on the last day brings the shoes back a day later, and one comes too late.
        requests = (
            Request("buyer", at(DAY_TWO, 11), SIZE_8, return_after_days=1),
            *([Request("too late", at(DAY_THREE, 11), SIZE_9)] if days > 2 else []),
        )
        store = replace(
            plain_store(),
            days=days,
            requests=requests,
            adjustments=(),
            back_office=office,
            return_visits={"buyer": AT_NOON},
            late_entries={"buyer": HALF_PAST_TEN},
        )
        return run_batch(run_id="r", seed=1, scenarios=[store], code_revision="t"), office

    (long, office), (short, _) = lived(5), lived(2)
    assert office.evenings == [DAY_ONE, DAY_TWO]
    assert (long.observed, long.hidden) == (short.observed, short.hidden)
    (closing,) = long.hidden.closings
    assert (closing.day, closing.at) == (DAY_TWO, at(DAY_TWO, 18))
    assert [row.day for row in long.observed.store_days] == [DAY_ONE, DAY_TWO]
    # The box, the refund and the second shopper never came. The late sale is keyed in, as after
    # any last day.
    assert not long.observed.receipts and not long.observed.returns
    (sale,) = long.observed.sales
    assert sale.available_at == at(DAY_THREE, 10, 30)
