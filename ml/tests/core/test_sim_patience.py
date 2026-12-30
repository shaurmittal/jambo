"""Shoppers who go home to wait for a markdown: what the runtime does with the world's answer.

The answers here are written by hand. The world's own are tested in tests/integration/.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import date

import pytest
from sim_fixture import DAY_ONE, DAY_THREE, DAY_TWO, SIZE_8, SIZE_9, at, two_size_store
from test_sim_demand import WrittenDemand
from test_sim_memory import WrittenMemory

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import DayDemand, PatientDemand, Request, StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch


@dataclass
class WrittenPatience:
    """On the first day the second shopper goes home. On the last day they are back."""

    asked: list[date] = field(default_factory=list)

    def fresh(self) -> "WrittenPatience":
        return self

    def who_waits(
        self, day: BusinessDay, demand: DayDemand, discount_bps: Mapping[str, int]
    ) -> PatientDemand:
        self.asked.append(day.day)
        if day.day == DAY_ONE:
            stays, goes, *others = demand.requests
            left = DayDemand(demand.visits - 1, (stays, *others))
            return PatientDemand(left, waits=(goes,))
        if day.day == DAY_THREE:
            back = Request("back", at(DAY_THREE, 12), SIZE_8)
            whole = DayDemand(demand.visits + 1, (*demand.requests, back))
            return PatientDemand(whole, comes={"back": f"{DAY_ONE}/1"})
        return PatientDemand(demand)


def shoppers(day: date, count: int) -> DayDemand:
    made = tuple(Request(f"{day}/{n}", at(day, 11 + n), SIZE_8) for n in range(count))
    return DayDemand(visits=count + 5, requests=made)


def store(patience: WrittenPatience | None, **changes: object) -> StoreScenario:
    demand = WrittenDemand({DAY_ONE: shoppers(DAY_ONE, 3), DAY_THREE: shoppers(DAY_THREE, 1)})
    plain = two_size_store(requests=(), days=3, size_8_units=9)
    return replace(plain, adjustments=(), demand=demand, patience=patience, **changes)


def run(scenario: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=1, scenarios=[scenario], code_revision="test")


def test_who_goes_home_is_in_no_table_but_their_own_and_comes_back_as_a_usual_visit() -> None:
    result = run(store(WrittenPatience()))
    names = [row.event_id for row in result.hidden.outcomes]
    assert names == [f"{DAY_ONE}/0", f"{DAY_ONE}/2", f"{DAY_THREE}/0", "back"]
    counted = [(row.day, row.visits, row.requests) for row in result.hidden.traffic]
    assert counted == [(DAY_ONE, 7, 2), (DAY_TWO, 0, 0), (DAY_THREE, 7, 2)]
    (row,) = result.hidden.waiting_shoppers
    assert (row.day, row.visit_id, row.variant_id) == (DAY_ONE, f"{DAY_ONE}/1", SIZE_8)
    assert row.came_back_day == DAY_THREE


def test_who_is_not_back_when_the_run_ends_has_no_day() -> None:
    (row,) = run(replace(store(WrittenPatience()), days=2)).hidden.waiting_shoppers
    assert row.came_back_day is None


def test_it_is_only_asked_about_days_the_store_is_open() -> None:
    patience = WrittenPatience()
    run(store(patience, closed_days=frozenset({DAY_TWO})))
    assert patience.asked == [DAY_ONE, DAY_THREE]


def test_who_stays_at_home_is_gone_before_anybody_waits() -> None:
    memory = WrittenMemory(frozenset({f"{DAY_ONE}/0"}))
    result = run(store(replace_second(), memory=memory))
    assert [row.visit_id for row in result.hidden.waiting_shoppers] == [f"{DAY_ONE}/2"]
    assert result.hidden.stayed_home[0].requests == 1
    # The memory hears of those who came for something, also of one who had waited.
    assert memory.told == [(1, 0, 1), (0, 0, 0), (2, 0, 0)]


def replace_second() -> WrittenPatience:
    """The same, for a day on which the first of the three stayed at home."""

    @dataclass
    class Later(WrittenPatience):
        def who_waits(
            self, day: BusinessDay, demand: DayDemand, discount_bps: Mapping[str, int]
        ) -> PatientDemand:
            said = super().who_waits(day, demand, discount_bps)
            return replace(said, comes={key: f"{DAY_ONE}/2" for key in said.comes})

    return Later()


NOBODY_MADE = Request("stranger", at(DAY_THREE, 12), SIZE_8)


@pytest.mark.parametrize(
    "wrong",
    [
        # Somebody comes in who never waited.
        lambda d: PatientDemand(DayDemand(d.visits + 1, (*d.requests, NOBODY_MADE))),
        lambda d: PatientDemand(
            DayDemand(d.visits + 1, (*d.requests, NOBODY_MADE)), comes={"stranger": "who"}
        ),
        # They come back for something else.
        lambda d: PatientDemand(
            DayDemand(d.visits + 1, (*d.requests, replace(NOBODY_MADE, first_choice=SIZE_9))),
            comes={"stranger": f"{DAY_ONE}/1"},
        ),
        # They come back and are no visit.
        lambda d: PatientDemand(
            DayDemand(d.visits, (*d.requests, NOBODY_MADE)), comes={"stranger": f"{DAY_ONE}/1"}
        ),
        # Somebody goes home to wait and is served all the same.
        lambda d: PatientDemand(DayDemand(d.visits - 1, d.requests), waits=d.requests),
        # Somebody vanishes.
        lambda d: PatientDemand(DayDemand(d.visits - 1, d.requests[1:])),
    ],
)
def test_an_answer_that_does_not_add_up_is_refused(wrong: object) -> None:
    @dataclass
    class Wrong(WrittenPatience):
        def who_waits(
            self, day: BusinessDay, demand: DayDemand, discount_bps: Mapping[str, int]
        ) -> PatientDemand:
            if day.day == DAY_THREE:
                return wrong(demand)
            return super().who_waits(day, demand, discount_bps)

    with pytest.raises(ValueError, match="who wait"):
        run(store(Wrong()))
