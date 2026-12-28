"""Shoppers who come back for a size that was gone: what the runtime does with the world's answer.

The answers here are written by hand. The world's own are tested in tests/integration/.
"""

from collections.abc import Callable, Mapping, Sequence, Set
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from pathlib import Path

import pytest
from sim_fixture import DAY_ONE, DAY_THREE, DAY_TWO, SIZE_8, SIZE_9, at, two_size_store
from test_sim_back_office import QUIET_EVENING, WrittenOffice, normal_morning
from test_sim_demand import WrittenDemand
from test_sim_memory import WrittenMemory
from test_sim_weekly import boot_store, save

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import (
    AgainDemand,
    DayDemand,
    Delivery,
    PatientDemand,
    Request,
    StoreScenario,
)
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.hidden import demand_totals, is_first_ask
from jambo_ml.simulate.truth import daily_true_demand, weekly_true_demand
from jambo_ml.simulate.weekly import daily_sales_table, weekly_sales_table

FIRST = f"{DAY_ONE}/1"  # the first who finds size 8 gone
AGAIN = f"{FIRST}/again-1"


@dataclass
class WrittenHope:
    """Whoever is named for a day comes again on it. It notes all that it hears."""

    comes: Mapping[date, str] = field(default_factory=lambda: {DAY_THREE: FIRST})
    seen: list[tuple[date, tuple[str, ...]]] = field(default_factory=list)
    told: list[tuple[date, tuple[str, ...], frozenset[str]]] = field(default_factory=list)
    wanted: dict[str, Request] = field(default_factory=dict)
    times: dict[str, int] = field(default_factory=dict)

    def fresh(self) -> "WrittenHope":
        return self

    def who_comes_again(self, day: BusinessDay, demand: DayDemand) -> AgainDemand:
        self.seen.append((day.day, tuple(r.request_id for r in demand.requests)))
        if (person := self.comes.get(day.day)) is None:
            return AgainDemand(demand)
        self.times[person] = self.times.get(person, 0) + 1
        name = f"{person}/again-{self.times[person]}"
        back = replace(self.wanted[person], request_id=name, at=at(day.day, 12))
        whole = replace(demand, visits=demand.visits + 1, requests=(*demand.requests, back))
        return AgainDemand(whole, again={name: person})

    def after_close(
        self, day: BusinessDay, *, let_down: Sequence[Request], came_in: Set[str]
    ) -> None:
        self.told.append((day.day, tuple(r.request_id for r in let_down), frozenset(came_in)))
        for request in let_down:
            self.wanted.setdefault(request.request_id, request)


def shoppers(day: date, count: int) -> DayDemand:
    made = tuple(
        Request(f"{day}/{n}", at(day, 11 + n), SIZE_8, return_after_days=30, kind="exact")
        for n in range(count)
    )
    return DayDemand(visits=count + 5, requests=made)


def store(hope: WrittenHope | None, **changes: object) -> StoreScenario:
    """One size 8 on the shelf. Three want it on the first day, and one on the last."""
    demand = WrittenDemand({DAY_ONE: shoppers(DAY_ONE, 3), DAY_THREE: shoppers(DAY_THREE, 1)})
    plain = two_size_store(requests=(), days=3)
    return replace(plain, adjustments=(), demand=demand, hope=hope, **changes)


def run(scenario: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=1, scenarios=[scenario], code_revision="test")


def box(day: date, units: int, variant_id: str = SIZE_8, cancelled: int = 0) -> Delivery:
    return Delivery(f"box/{day}/{variant_id}", "po-1", variant_id, units, cancelled)


def office(boxes: Mapping[date, tuple[Delivery, ...]], **evenings: object) -> WrittenOffice:
    mornings = {day: normal_morning(deliveries=came) for day, came in boxes.items()}
    return WrittenOffice(mornings, **evenings)


# --- Which ask of a person it is ---


@pytest.mark.parametrize(
    ("name", "first"),
    [
        ("2026-03-02/visit-00007", True),
        ("2026-03-02/visit-00007/2", True),
        ("2026-03-04/waited/2026-03-02/visit-00007", True),
        ("again-1", True),
        ("2026-03-02/visit-00007/again-1", False),
        ("2026-03-02/visit-00007/2/again-3", False),
        ("2026-03-04/waited/2026-03-02/visit-00007/again-2", False),
    ],
)
def test_the_id_says_whether_somebody_asks_for_the_first_time(name: str, first: bool) -> None:
    assert is_first_ask(name) is first


# --- What happens to them ---


def test_who_comes_again_is_a_usual_visit_and_request_of_that_day() -> None:
    result = run(store(WrittenHope()))
    names = [row.event_id for row in result.hidden.outcomes]
    assert names == [f"{DAY_ONE}/0", FIRST, f"{DAY_ONE}/2", f"{DAY_THREE}/0", AGAIN]
    counted = [(row.day, row.visits, row.requests) for row in result.hidden.traffic]
    assert counted == [(DAY_ONE, 8, 3), (DAY_TWO, 0, 0), (DAY_THREE, 7, 2)]
    last = result.hidden.outcomes[-1]
    assert (last.first_choice, last.return_after_days) == (SIZE_8, 30)
    assert result.hidden.shopper_kinds[-1].kind == "exact"


def test_it_hears_who_left_with_nothing_and_what_came_in_and_not_what_is_there() -> None:
    hope = WrittenHope()
    boxes = {DAY_ONE: (box(DAY_ONE, 0, cancelled=2), box(DAY_ONE, 1, SIZE_9))}
    run(store(hope, back_office=office(boxes)))
    # Those who come again and find it gone are let down too. A box without a unit is no box.
    assert hope.told == [
        (DAY_ONE, (FIRST, f"{DAY_ONE}/2"), frozenset({SIZE_9})),
        (DAY_TWO, (), frozenset()),
        (DAY_THREE, (f"{DAY_THREE}/0", AGAIN), frozenset()),
    ]


def test_what_came_in_is_what_really_came_and_not_what_was_typed_in() -> None:
    hope = WrittenHope({})
    boxes = {DAY_TWO: (box(DAY_TWO, 2),)}
    wrong = {f"box/{DAY_TWO}/{SIZE_8}": 0}
    result = run(store(hope, back_office=office(boxes), typed_units=wrong))
    assert [row.received_units for row in result.observed.receipts] == [0]
    assert hope.told[1] == (DAY_TWO, (), frozenset({SIZE_8}))


def test_it_is_only_asked_when_the_store_is_open_and_then_hears_of_the_box_before() -> None:
    hope = WrittenHope()
    boxes = {DAY_TWO: (box(DAY_TWO, 2),)}
    result = run(store(hope, back_office=office(boxes), closed_days=frozenset({DAY_TWO})))
    assert [day for day, _ in hope.seen] == [DAY_ONE, DAY_THREE]
    assert [(day, came_in) for day, _, came_in in hope.told] == [
        (DAY_ONE, frozenset()),
        (DAY_THREE, frozenset({SIZE_8})),
    ]
    assert result.hidden.outcomes[-1].event_id == AGAIN
    assert result.hidden.outcomes[-1].fulfilled_variant == SIZE_8


class EverybodyWaits:
    """On the last day whoever asks goes home to wait for a markdown."""

    def fresh(self) -> "EverybodyWaits":
        return self

    def who_waits(
        self, day: BusinessDay, demand: DayDemand, discount_bps: Mapping[str, int]
    ) -> PatientDemand:
        if day.day != DAY_THREE:
            return PatientDemand(demand)
        left = replace(demand, visits=demand.visits - len(demand.requests), requests=())
        return PatientDemand(left, waits=demand.requests)


@pytest.mark.parametrize(
    "sends_home",
    [
        {"memory": WrittenMemory(frozenset({f"{DAY_THREE}/0", AGAIN}))},
        {"patience": EverybodyWaits()},
    ],
)
def test_who_comes_again_is_never_sent_home(sends_home: dict[str, object]) -> None:
    """Who stays at home and who waits for a markdown is settled before, among the others."""
    hope = WrittenHope()
    result = run(store(hope, **sends_home))
    assert hope.seen[-1] == (DAY_THREE, ())
    assert result.hidden.outcomes[-1].event_id == AGAIN
    assert len(result.hidden.outcomes) == 4


def test_the_memory_hears_of_each_person_once() -> None:
    memory = WrittenMemory()
    run(store(WrittenHope({DAY_TWO: FIRST, DAY_THREE: FIRST}), memory=memory))
    # Nobody new asked on the second day, and one did on the third.
    assert memory.told == [(3, 2, 0), (0, 0, 0), (1, 1, 0)]


def test_a_sale_to_them_has_nothing_to_tell_it_from_another() -> None:
    boxes = {DAY_THREE: (box(DAY_THREE, 5),)}
    observed = run(store(WrittenHope(), back_office=office(boxes))).observed
    before, usual, again = observed.sales
    assert (before.day, usual.day, again.day) == (DAY_ONE, DAY_THREE, DAY_THREE)
    assert replace(again, event_id="", sequence=0, at=usual.at, available_at=usual.at) == replace(
        usual, event_id="", sequence=0
    )
    assert "again" not in repr(observed)


def test_a_store_that_closes_for_good_ends_while_somebody_still_hopes() -> None:
    hope = WrittenHope()
    last = {DAY_TWO: replace(QUIET_EVENING, closes_for_good=True)}
    result = run(store(hope, back_office=office({}, evenings=last)))
    # They meant to come on the third day, and there is none.
    assert FIRST in hope.wanted
    assert [day for day, _ in hope.seen] == [DAY_ONE, DAY_TWO]
    assert [row.day for row in result.observed.store_days] == [DAY_ONE, DAY_TWO]
    assert [row.day for row in result.hidden.closings] == [DAY_TWO]
    assert [row.event_id for row in result.hidden.outcomes] == [f"{DAY_ONE}/{n}" for n in range(3)]


# --- An answer that does not add up ---


def back(name: str = AGAIN, **changes: object) -> Request:
    first = Request(name, at(DAY_THREE, 12), SIZE_8, return_after_days=30, kind="exact")
    return replace(first, **changes)


def with_them(demand: DayDemand, *asks: Request, person: str = FIRST) -> AgainDemand:
    whole = replace(demand, visits=demand.visits + len(asks), requests=(*demand.requests, *asks))
    return AgainDemand(whole, again={ask.request_id: person for ask in asks})


@pytest.mark.parametrize(
    "wrong",
    [
        # Somebody who got what they wanted on the first day, and somebody who was never there.
        lambda d: with_them(d, back(f"{DAY_ONE}/0/again-1"), person=f"{DAY_ONE}/0"),
        lambda d: with_them(d, back("stranger/again-1"), person="stranger"),
        # Nobody says who it is.
        lambda d: replace(with_them(d, back()), again={}),
        # They want something else than before, or their id does not say who they are.
        lambda d: with_them(d, back(first_choice=SIZE_9)),
        lambda d: with_them(d, back(alternatives=(SIZE_9,))),
        lambda d: with_them(d, back(f"{DAY_ONE}/2/again-1")),
        lambda d: with_them(d, back(f"{FIRST}/twice")),
        # One person comes twice on one day.
        lambda d: with_them(d, back(), back(f"{FIRST}/again-2")),
        # They come and are no visit.
        lambda d: replace(with_them(d, back()), demand=DayDemand(d.visits, (*d.requests, back()))),
        # Somebody else vanishes for them.
        lambda d: AgainDemand(DayDemand(d.visits + 1, (back(),)), again={AGAIN: FIRST}),
        lambda d: AgainDemand(DayDemand(d.visits, ())),
    ],
)
def test_an_answer_that_does_not_add_up_is_refused(
    wrong: Callable[[DayDemand], AgainDemand],
) -> None:
    class Wrong(WrittenHope):
        def who_comes_again(self, day: BusinessDay, demand: DayDemand) -> AgainDemand:
            return wrong(demand) if day.day == DAY_THREE else AgainDemand(demand)

    with pytest.raises(ValueError, match="who come again"):
        run(store(Wrong()))


def test_who_got_it_the_second_time_cannot_come_a_third_time() -> None:
    boxes = {DAY_TWO: (box(DAY_TWO, 1),)}
    hope = WrittenHope({DAY_TWO: FIRST, DAY_THREE: FIRST})
    with pytest.raises(ValueError, match="who come again"):
        run(store(hope, back_office=office(boxes)))


# --- Persons are counted, and not asks ---


def test_one_person_who_comes_three_times_is_one_missed_wish(tmp_path: Path) -> None:
    hope = WrittenHope({DAY_TWO: FIRST, DAY_THREE: FIRST})
    demand = WrittenDemand({DAY_ONE: shoppers(DAY_ONE, 3), DAY_THREE: shoppers(DAY_THREE, 1)})
    scenario = replace(boot_store(days=7, requests=()), demand=demand, hope=hope)
    result = run(scenario)
    asks = [row.event_id for row in result.hidden.outcomes if row.event_id.startswith(FIRST)]
    assert asks == [FIRST, AGAIN, f"{FIRST}/again-2"]

    totals = demand_totals(result.hidden.outcomes)
    assert totals.first_choice_demand == {SIZE_8: 4}
    assert (totals.walk_aways, totals.unmet_first_choices) == (3, 3)

    run_dir = save(tmp_path, scenario)
    (week,) = weekly_true_demand(run_dir).to_dicts()
    assert (week["first_choice_requests"], week["left_with_nothing"]) == (4, 3)
    days = daily_true_demand(run_dir, level="style_color")["first_choice_requests"]
    assert days.to_list() == [3, 0, 1, 0, 0, 0, 0]


def test_a_later_sale_has_its_demand_on_the_first_day(tmp_path: Path) -> None:
    """Somebody asks on the first day, and gets it in the next week."""
    later = DAY_ONE + timedelta(days=8)
    asks = DayDemand(1, (Request("one", at(DAY_ONE, 11), SIZE_8),))
    scenario = replace(
        boot_store(days=14, units=(0, 0), requests=()),
        demand=WrittenDemand({DAY_ONE: asks}),
        hope=WrittenHope({later: "one"}),
        back_office=office({later: (box(later, 1),)}),
    )
    run_dir = save(tmp_path, scenario)
    wanted = daily_true_demand(run_dir, level="variant").filter(series_id=f"store-0|{SIZE_8}")
    sold = daily_sales_table(run_dir, level="variant").filter(series_id=f"store-0|{SIZE_8}")
    assert wanted["first_choice_requests"].to_list() == [1] + [0] * 13
    assert sold["y"].to_list() == [0] * 8 + [1] + [0] * 5

    weeks = weekly_true_demand(run_dir)
    assert weeks["first_choice_requests"].to_list() == [1, 0]
    assert weeks["left_with_nothing"].to_list() == [1, 0]
    assert weeks["got_first_choice"].to_list() == [0, 0]
    assert weekly_sales_table(run_dir)["y"].to_list() == [0, 1]


def test_the_run_report_counts_persons_and_says_who_came_again(tmp_path: Path) -> None:
    demand = WrittenDemand({DAY_ONE: shoppers(DAY_ONE, 3), DAY_THREE: shoppers(DAY_THREE, 1)})
    plain = replace(boot_store(days=7, requests=()), demand=demand)
    without = measure_run(save(tmp_path / "without", plain))
    assert without.hidden.people_who_came_again is None
    assert "Came again" not in without.to_markdown()

    twice = WrittenHope({DAY_TWO: FIRST, DAY_THREE: FIRST})
    run_dir = save(tmp_path / "with", replace(plain, hope=twice))
    hidden = measure_run(run_dir).hidden
    assert (hidden.people_who_came_again, hidden.people_who_then_bought) == (1, 0)
    # Every other number is of persons, but for the visits, which are of who came in.
    assert hidden.visits == without.hidden.visits + 2
    same = {"visits": 0, "conversion": 0, "people_who_came_again": None}
    same["people_who_then_bought"] = None
    assert replace(hidden, **same) == replace(without.hidden, **same)
    said = measure_run(run_dir).to_markdown()
    assert "| Came again for what was gone | 1 |" in said
    assert hidden.conversion == (4 + 2) / hidden.visits != hidden.requests / hidden.visits
    assert "Only the visits and the conversion are of everybody who came in" in said
