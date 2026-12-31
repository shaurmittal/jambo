"""What the runtime does with the staff of a store: who is served, what is unpacked, what is seen.

The staff here are written by hand, so each test shows one rule by itself. The real ones, made from
simulate/world/, are tested in tests/integration/test_sim_world_staff.py.
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, fields, replace
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest
from sim_fixture import (
    DAY_ONE,
    DAY_THREE,
    DAY_TWO,
    SIZE_8,
    SIZE_9,
    at,
    three_shoppers_want_size_8,
    two_size_store,
)
from test_sim_back_office import (
    AlwaysTheOtherSize,
    AnotherBoxForAn8,
    WrittenOffice,
    boxes_of_8,
    normal_morning,
    with_catalog,
)

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import (
    DayDemand,
    Delivery,
    FloorDay,
    NewFace,
    OnShift,
    Request,
    Service,
    StoreScenario,
    Unserved,
    Visible,
)
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.observations.hidden import NOBODY_FREE, NOT_WON
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_to_disk
from jambo_ml.simulate.truth import daily_true_demand, who_set_out

type Look = Callable[[str, BusinessDay, Visible], None]
type Change = Callable[[BusinessDay, FloorDay], FloorDay]


@dataclass
class WrittenStaff:
    """The owner alone, who serves everybody at once and unpacks on the days that are written."""

    books_boxes: str | None = None
    # The time since the opening at which a box is on the shelf, by the delivery and the day.
    unpacks: Mapping[tuple[str, date], timedelta] = field(default_factory=dict)
    change: Change = lambda day, said: said
    heard: list[tuple[date, bool, int, list[str]]] = field(default_factory=list)

    def fresh(self) -> "WrittenStaff":
        return self

    def day(
        self,
        day: BusinessDay,
        demand: DayDemand,
        landed: Sequence[Delivery],
        *,
        hours_bps: int,
        is_open: bool,
    ) -> FloorDay:
        self.heard.append((day.day, is_open, hours_bps, [box.event_id for box in landed]))
        if not is_open:
            return FloorDay((), demand)
        said = FloorDay(
            (OnShift("owner", day.opens_at, day.closes_at),),
            demand,
            served={ask.request_id: Service("owner", 1.5, 0.25, True) for ask in demand.requests},
            on_the_shelf={
                name: day.opens_at + after
                for (name, when), after in self.unpacks.items()
                if when == day.day
            },
            new_faces=(NewFace("owner", None, None),) if day.day == DAY_ONE else (),
        )
        return self.change(day, said)


@dataclass(frozen=True)
class TheseAsk:
    """Shoppers who come in on their own day. Those of a scenario's requests ask no staff."""

    requests: tuple[Request, ...]

    def requests_for(self, day: BusinessDay, discount_bps: Mapping[str, int]) -> DayDemand:
        there = tuple(ask for ask in self.requests if day.opens_at <= ask.at < day.closes_at)
        return DayDemand(len(there) + 1, there)


def three_shoppers(days: int = 1, requests: Sequence[Request] | None = None) -> StoreScenario:
    """One size 8 and one size 9. Three want the 8, and the second would take a 9 instead."""
    asks = three_shoppers_want_size_8() if requests is None else tuple(requests)
    return replace(with_catalog(two_size_store(days=days, requests=())), demand=TheseAsk(asks))


def run(scenario: StoreScenario) -> RunResult:
    result = run_batch(run_id="run-1", seed=1, scenarios=(scenario,), code_revision="test")
    # The boxes here come without an order, which is all that may be wrong with them.
    wrong = reconcile(result.observed, result.hidden) if result.observed.opening_stock else ()
    assert [one for one in wrong if one.ledger != "orders"] == []
    return result


def leaves(name: str, *, nobody_free: bool = True) -> Change:
    """The request with this id is not served."""

    def change(day: BusinessDay, said: FloorDay) -> FloorDay:
        left = [ask for ask in said.demand.requests if ask.request_id == name]
        return replace(
            said,
            demand=replace(
                said.demand, requests=tuple(a for a in said.demand.requests if a not in left)
            ),
            served={key: how for key, how in said.served.items() if key != name},
            left=tuple(
                Unserved(ask, nobody_free, 4.0, None if nobody_free else "owner") for ask in left
            ),
        )

    return change


STAFFS_OWN = {"not_served", "helped", "employees", "waiting_boxes"}


# --- Who is served ---


def test_staff_who_serve_everybody_change_nothing_but_their_own_tables() -> None:
    plain = three_shoppers(3)
    alone, staffed = run(plain), run(replace(plain, crew=WrittenStaff()))
    assert staffed.observed.shifts and staffed.hidden.helped and staffed.hidden.employees
    own = {"shifts", *STAFFS_OWN}
    assert without_numbers(staffed.observed, own) == without_numbers(alone.observed, own)
    assert without_numbers(staffed.hidden, own) == without_numbers(alone.hidden, own)


def plain_row(row: object) -> dict[str, object]:
    values = {field.name: getattr(row, field.name) for field in fields(row)}
    return {
        name: value
        for name, value in values.items()
        if name != "sequence" and not str(value).startswith("obs-")
    }


def without_numbers(log: object, left_out: set[str]) -> dict[str, list[object]]:
    """The rows of these tables. The number and the id of an observed row go by all rows of its
    layer, so both are left out there, and from the hidden rows that name them."""
    return {
        table.name: [plain_row(row) for row in getattr(log, table.name)]
        for table in fields(log)
        if table.name not in left_out
    }


def test_whoever_nobody_helps_leaves_and_the_shop_hears_nothing_of_it() -> None:
    plain = three_shoppers()
    result = run(replace(plain, crew=WrittenStaff(change=leaves("r1"))))
    (gone,) = result.hidden.not_served
    assert (gone.event_id, gone.wanted, gone.why) == ("r1", SIZE_8, NOBODY_FREE)
    assert (gone.at, gone.waited_minutes, gone.person_id) == (at(DAY_ONE, 11), 4.0, None)
    # The pair is there for the next one, who would have taken a 9 instead.
    assert [(row.request_id, row.variant_id) for row in sales_of(result)] == [("r2", SIZE_8)]
    assert "r1" not in {row.event_id for row in result.hidden.outcomes}
    for table in fields(ObservedLog):
        assert "r1" not in str(getattr(result.observed, table.name)), table.name
    (traffic,) = result.hidden.traffic
    alone = run(plain).hidden.traffic[0]
    assert (traffic.visits, traffic.requests) == (alone.visits, alone.requests - 1)


@dataclass(frozen=True)
class Sold:
    request_id: str
    variant_id: str


def sales_of(result: RunResult) -> list[Sold]:
    return [
        Sold(row.event_id, row.fulfilled_variant)
        for row in result.hidden.outcomes
        if row.fulfilled_variant is not None
    ]


def test_the_answer_key_counts_whom_nobody_had_time_for_and_not_whom_nobody_won(
    tmp_path: Path,
) -> None:
    plain = three_shoppers(7)
    asks = {}
    for name, nobody_free in (("free", True), ("won", False)):
        staff = WrittenStaff(change=leaves("r1", nobody_free=nobody_free))
        folder = run_to_disk(
            run_id=name,
            seed=1,
            scenarios=[replace(plain, crew=staff)],
            root=tmp_path,
            code_revision="test",
        )
        day_one = who_set_out(folder).row(0, named=True)
        wanted = daily_true_demand(folder, level="variant")["first_choice_requests"].sum()
        asks[name] = day_one["visits"], day_one["requests"], wanted
    visits = asks["free"][0]
    assert asks == {"free": (visits, 3, 3), "won": (visits, 2, 2)}


def test_whoever_nobody_won_was_helped_by_somebody() -> None:
    plain = three_shoppers()
    result = run(replace(plain, crew=WrittenStaff(change=leaves("r1", nobody_free=False))))
    (gone,) = result.hidden.not_served
    assert (gone.why, gone.person_id) == (NOT_WON, "owner")
    assert [row.event_id for row in result.hidden.helped] == ["r2", "r3"]
    helped = result.hidden.helped[0]
    assert (helped.waited_minutes, helped.rush, helped.offered) == (1.5, 0.25, True)


def test_what_nobody_spoke_of_is_a_wish_that_nobody_heard() -> None:
    second = Request("r1/2", at(DAY_ONE, 11), SIZE_9)
    first = Request("r1", at(DAY_ONE, 11), SIZE_8, second=second)

    def silent(day: BusinessDay, said: FloorDay) -> FloorDay:
        asks = tuple(replace(ask, second=None) for ask in said.demand.requests)
        return replace(said, demand=replace(said.demand, requests=asks))

    plain = three_shoppers(requests=(first,))
    assert len(sales_of(run(plain))) == 2
    result = run(replace(plain, crew=WrittenStaff(change=silent)))
    assert [row.request_id for row in sales_of(result)] == ["r1"]
    (unheard,) = result.hidden.unspoken_wishes
    assert (unheard.event_id, unheard.first_choice) == ("r1/2", SIZE_9)


# --- Mistakes ---


def test_mistakes_are_asked_for_with_how_stretched_the_floor_is() -> None:
    asked = []

    class Till(AlwaysTheOtherSize):
        def rung_up_as(self, request_id: str, bought: str, likelier: float = 1.0) -> str:
            asked.append(("till", request_id, likelier))
            return bought

    class Boxes(AnotherBoxForAn8):
        def put_back_as(
            self, request_id: str, asked_for: str, shelf: Mapping[str, int], likelier: float = 1.0
        ) -> None:
            asked.append(("box", request_id, likelier))

    def full(day: BusinessDay, said: FloorDay) -> FloorDay:
        load = {"r1": 3.0, "r2": 0.5, "r3": 1.0}
        served = {name: replace(how, mistakes=load[name]) for name, how in said.served.items()}
        return replace(said, served=served)

    plain = replace(three_shoppers(), till=Till(), floor=Boxes())
    run(replace(plain, crew=WrittenStaff(change=full)))
    assert [one for one in asked if one[0] == "till"] == [("till", "r1", 3.0), ("till", "r2", 0.5)]
    assert {one[1:] for one in asked if one[0] == "box"} == {("r1", 3.0), ("r2", 0.5), ("r3", 1.0)}
    asked.clear()
    run(plain)
    assert {one[2] for one in asked} == {1.0}


# --- Boxes that wait ---

BOX = "po-1/final"


def one_box(
    staff: WrittenStaff | None,
    *,
    days: int = 3,
    look: Look | None = None,
    **morning: object,
) -> StoreScenario:
    """Five pairs of size 8 land on the first day. Somebody asks for one at noon every day."""
    asks = [Request(f"r{day.day}", at(day, 12), SIZE_8) for day in (DAY_ONE, DAY_TWO, DAY_THREE)]
    office = WrittenOffice(
        {DAY_ONE: normal_morning(deliveries=(boxes_of_8(5),), **morning)}, {}, look
    )
    plain = with_catalog(two_size_store(size_8_units=0, days=days, requests=asks[:days]))
    return replace(plain, back_office=office, crew=staff)


def units(result: RunResult) -> dict[str, list[int]]:
    """The size 8 at each close: on the shelf, and by the record."""
    return {
        "shelf": [r.physical_units for r in result.hidden.balances if r.variant_id == SIZE_8],
        "record": [r.recorded_units for r in result.observed.snapshots if r.variant_id == SIZE_8],
    }


@pytest.mark.parametrize(
    ("books", "record"), [("at the door", [5, 4, 3]), ("when unpacked", [0, 4, 3])]
)
def test_a_box_is_not_for_sale_until_somebody_has_unpacked_it(
    books: str, record: list[int]
) -> None:
    hour = timedelta(hours=1)
    result = run(one_box(WrittenStaff(books, {(BOX, DAY_TWO): hour})))
    assert [row.request_id for row in sales_of(result)] == ["r3", "r4"]
    assert units(result) == {"shelf": [0, 4, 3], "record": record}
    (box,) = result.hidden.waiting_boxes
    assert (box.event_id, box.units, box.booked_at_the_door) == (BOX, 5, books == "at the door")
    assert (box.at, box.on_shelf_at) == (at(DAY_ONE, 10), at(DAY_TWO, 11))
    (receipt,) = result.observed.receipts
    assert receipt.day == (DAY_ONE if books == "at the door" else DAY_TWO)
    # Without staff it is there before the first shopper.
    assert units(run(one_box(None))) == {"shelf": [4, 3, 2], "record": [4, 3, 2]}


@pytest.mark.parametrize("books", ["at the door", "when unpacked"])
def test_a_box_that_nobody_unpacks_is_still_in_the_building(books: str) -> None:
    result = run(one_box(WrittenStaff(books)))
    (box,) = result.hidden.waiting_boxes
    assert box.on_shelf_at is None
    assert sales_of(result) == []


def test_a_count_finds_the_box_that_is_booked_in_and_closed() -> None:
    result = run(one_box(WrittenStaff("at the door"), recounts=(SIZE_8,)))
    # The record says five, and five are there. Nobody wonders where they are.
    assert [row.delta_units for row in result.observed.adjustments] == [0]


def test_a_clear_out_takes_what_is_still_in_the_box() -> None:
    scenario = one_box(WrittenStaff("at the door", {(BOX, DAY_THREE): timedelta(hours=1)}))
    scenario.back_office.mornings[DAY_TWO] = normal_morning(clearings=(SIZE_8,))
    result = run(scenario)
    assert units(result) == {"shelf": [0, 0, 0], "record": [5, 0, 0]}
    (box,) = result.hidden.waiting_boxes
    assert box.on_shelf_at is not None


def test_a_box_that_was_to_be_unpacked_today_can_be_cleared_out_first() -> None:
    scenario = one_box(WrittenStaff("at the door", {(BOX, DAY_TWO): timedelta(hours=1)}))
    scenario.back_office.mornings[DAY_TWO] = normal_morning(clearings=(SIZE_8,))
    result = run(scenario)
    assert units(result) == {"shelf": [0, 0, 0], "record": [5, 0, 0]}
    assert len(result.hidden.waiting_boxes) == 1


def test_news_that_nothing_will_come_is_no_box() -> None:
    news = Delivery(BOX, "po-1", SIZE_8, received=0, cancelled=5)
    staff = WrittenStaff("when unpacked")
    scenario = one_box(staff)
    scenario.back_office.mornings[DAY_ONE] = normal_morning(deliveries=(news,))
    result = run(scenario)
    assert [row.cancelled_units for row in result.observed.receipts] == [5]
    assert staff.heard[0][3] == []


# --- What the staff hear, and what the owner sees ---


def test_the_staff_are_asked_every_day_in_order() -> None:
    staff = WrittenStaff("at the door")
    scenario = one_box(staff, hours_bps=7_000)
    run(replace(scenario, closed_days=frozenset({DAY_TWO}), requests=scenario.requests[:1]))
    assert staff.heard == [
        (DAY_ONE, True, 7_000, [BOX]),
        (DAY_TWO, False, 10_000, []),
        (DAY_THREE, True, 10_000, []),
    ]


def test_the_owner_sees_the_shifts_from_the_evening_on() -> None:
    seen = []

    def look(name: str, day: BusinessDay, visible: Visible) -> None:
        seen.append((name, day.day, [row.person_id for row in visible.shifts_on(DAY_ONE)]))

    run(one_box(WrittenStaff(), days=2, look=look))
    assert seen == [
        ("morning", DAY_ONE, []),
        ("evening", DAY_ONE, ["owner"]),
        ("morning", DAY_TWO, ["owner"]),
        ("evening", DAY_TWO, ["owner"]),
    ]


# --- What staff cannot do ---


def early(day: BusinessDay) -> datetime:
    return day.opens_at - timedelta(minutes=1)


NOBODY = Request("r9", at(DAY_ONE, 11), SIZE_8)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (
            lambda day, said: replace(said, shifts=(OnShift("x", early(day), day.closes_at),)),
            "clos",
        ),
        (lambda day, said: replace(said, demand=DayDemand(said.demand.visits)), "everybody who"),
        (lambda day, said: replace(said, demand=replace(said.demand, visits=9)), "everybody who"),
        (lambda day, said: replace(said, left=(Unserved(NOBODY, True, 1.0),)), "everybody who"),
        (
            lambda day, said: replace(
                said,
                demand=replace(
                    said.demand,
                    requests=tuple(
                        replace(ask, alternatives=(SIZE_9,)) for ask in said.demand.requests
                    ),
                ),
            ),
            "did not want",
        ),
        (
            lambda day, said: replace(said, served={"r1": Service("nobody", 0, 0, True)}),
            "nobody who is there",
        ),
        (
            lambda day, said: replace(said, served={"r1": Service("owner", 0, 0, True, -1.0)}),
            "nobody who is there",
        ),
        (lambda day, said: replace(said, on_the_shelf={"po-1": early(day)}), "is closed"),
    ],
)
def test_staff_who_do_what_they_cannot_are_refused(change: Change, message: str) -> None:
    scenario = replace(three_shoppers(), crew=WrittenStaff(change=change))
    with pytest.raises(ValueError, match=message):
        run(scenario)
