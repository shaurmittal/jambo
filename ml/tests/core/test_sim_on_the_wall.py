"""Shoppers who see which shoes are there: what the runtime does with the world's answer.

The answers here are written by hand. The world's own are tested in tests/integration/. The store
has one shoe in one colour and two sizes without a catalog, so here each variant is a shoe.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from datetime import date
from pathlib import Path

import pytest
from sim_fixture import DAY_ONE, DAY_THREE, DAY_TWO, SIZE_8, SIZE_9, at, two_size_store
from test_sim_back_office import WrittenOffice, normal_morning
from test_sim_comes_again import EverybodyWaits, WrittenHope, box, office
from test_sim_demand import WrittenDemand
from test_sim_memory import WrittenMemory
from test_sim_weekly import boot_store, save

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import (
    DayDemand,
    PatientDemand,
    Request,
    StoreScenario,
    WallDemand,
)
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.hidden import NotOnTheWall, demand_totals
from jambo_ml.simulate.storage.parquet import read_hidden
from jambo_ml.simulate.truth import daily_true_demand, weekly_true_demand

ONE = f"{DAY_ONE}/one"
OTHER = "shoe-red-8"  # a third shoe, in the tests that need one
THREE = {
    "opening_units": {SIZE_8: 0, SIZE_9: 1, OTHER: 2},
    "price_cents": dict.fromkeys((SIZE_8, SIZE_9, OTHER), 12000),
}


def wish(
    name: str = ONE,
    first: str = SIZE_8,
    *alternatives: str,
    second: str | None = None,
    anyway: bool = False,
) -> Request:
    day = date.fromisoformat(name[:10])
    also = None
    if second is not None:
        also = Request(f"{name}/2", at(day, 11), second, return_after_days=9)
    return Request(
        name, at(day, 11), first, alternatives, 30, "easy", second=also, second_anyway=anyway
    )


type Answer = Callable[[Request], Request | None]


@dataclass
class WrittenWall:
    """Gives everybody the same answer. It notes all that it hears."""

    answer: Answer = lambda wants: wants
    seen: list[tuple[date, tuple[str, ...], dict[str, date]]] = field(default_factory=list)
    prices: list[dict[str, int]] = field(default_factory=list)

    def who_asks(
        self,
        day: BusinessDay,
        demand: DayDemand,
        discount_bps: Mapping[str, int],
        last_there: Mapping[str, date],
    ) -> WallDemand:
        self.seen.append((day.day, tuple(r.request_id for r in demand.requests), dict(last_there)))
        self.prices.append(dict(discount_bps))
        said = [(wants, self.answer(wants)) for wants in demand.requests]
        return WallDemand(
            replace(demand, requests=tuple(asks for _, asks in said if asks is not None)),
            wanted={wants.request_id: wants for wants, asks in said if asks != wants},
        )


def takes(first: str, *alternatives: str) -> Answer:
    return lambda wants: replace(wants, first_choice=first, alternatives=alternatives)


def nothing(wants: Request) -> None:
    return None


def store(
    wall: WrittenWall | None,
    *wishes: Request,
    size_8: int = 0,
    size_9: int = 1,
    days: int = 3,
    **changes: object,
) -> StoreScenario:
    by_day: dict[date, list[Request]] = {}
    for one in wishes or (wish(),):
        by_day.setdefault(date.fromisoformat(one.request_id[:10]), []).append(one)
    made = {day: DayDemand(len(some) + 5, tuple(some)) for day, some in by_day.items()}
    plain = two_size_store(requests=(), days=days, size_8_units=size_8, size_9_units=size_9)
    return replace(plain, demand=WrittenDemand(made), wall=wall, **changes)


def run(scenario: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=1, scenarios=[scenario], code_revision="test")


def outcomes(result: RunResult) -> list[tuple[str, str, str | None]]:
    return [(r.event_id, r.first_choice, r.fulfilled_variant) for r in result.hidden.outcomes]


def changed(result: RunResult) -> list[tuple[str, str, str | None]]:
    return [(r.event_id, r.wanted, r.asked_for) for r in result.hidden.not_on_the_wall]


# --- What it is told ---


def test_it_hears_when_each_variant_was_last_there_and_never_how_many() -> None:
    wall = WrittenWall()
    asks = [wish(), wish(f"{DAY_TWO}/one"), wish(f"{DAY_THREE}/one")]
    run(store(wall, *asks, size_8=1))
    # The last one goes on the first day, after the opening. So on that day it was there.
    assert [day for day, _, _ in wall.seen] == [DAY_ONE, DAY_TWO, DAY_THREE]
    assert [last for _, _, last in wall.seen] == [
        {SIZE_8: DAY_ONE, SIZE_9: DAY_ONE},
        {SIZE_8: DAY_ONE, SIZE_9: DAY_TWO},
        {SIZE_8: DAY_ONE, SIZE_9: DAY_THREE},
    ]


def test_a_box_of_this_morning_is_there_and_what_is_cleared_out_is_not() -> None:
    wall = WrittenWall()
    mornings = {
        DAY_TWO: normal_morning(
            deliveries=(box(DAY_TWO, 2), box(DAY_TWO, 0, SIZE_9, cancelled=1)), clearings=(SIZE_9,)
        ),
        DAY_THREE: normal_morning(deliveries=(box(DAY_THREE, 2),), clearings=(SIZE_8,)),
    }
    run(store(wall, back_office=WrittenOffice(mornings)))
    assert [last for _, _, last in wall.seen] == [
        {SIZE_9: DAY_ONE},
        {SIZE_8: DAY_TWO, SIZE_9: DAY_ONE},
        {SIZE_8: DAY_TWO, SIZE_9: DAY_ONE},
    ]


def test_it_goes_by_the_shelf_and_not_by_the_record() -> None:
    wall = WrittenWall()
    boxes = {DAY_TWO: (box(DAY_TWO, 2),)}
    run(store(wall, back_office=office(boxes), typed_units={f"box/{DAY_TWO}/{SIZE_8}": 0}))
    assert wall.seen[1][2][SIZE_8] == DAY_TWO


def test_a_shut_store_has_no_shoppers_and_its_shelf_still_counts() -> None:
    wall = WrittenWall()
    mornings = {
        DAY_TWO: normal_morning(deliveries=(box(DAY_TWO, 1),)),
        DAY_THREE: normal_morning(clearings=(SIZE_8,)),
    }
    shut = frozenset({DAY_TWO})
    run(store(wall, back_office=WrittenOffice(mornings), closed_days=shut))
    assert [day for day, _, _ in wall.seen] == [DAY_ONE, DAY_THREE]
    assert wall.seen[1][2] == {SIZE_8: DAY_TWO, SIZE_9: DAY_THREE}


# --- What becomes of them ---


def test_who_asks_for_another_shoe_is_a_usual_request_with_a_row_beside_it() -> None:
    result = run(store(WrittenWall(takes(SIZE_9))))
    (asked,) = result.hidden.outcomes
    assert outcomes(result) == [(ONE, SIZE_9, SIZE_9)]
    # The id, the time, the kind and the plan to bring it back stay.
    assert (asked.at, asked.return_after_days, asked.alternatives) == (at(DAY_ONE, 11), 30, ())
    assert result.hidden.shopper_kinds[0].kind == "easy"
    assert result.hidden.not_on_the_wall == (
        NotOnTheWall("run-1", "store-0", ONE, asked.sequence, at(DAY_ONE, 11), SIZE_8, SIZE_9),
    )
    assert [(row.visits, row.requests) for row in result.hidden.traffic][0] == (6, 1)


def test_who_leaves_without_a_word_is_a_visit_and_nothing_else() -> None:
    memory, hope = WrittenMemory(), WrittenHope({})
    result = run(store(WrittenWall(nothing), memory=memory, hope=hope))
    assert outcomes(result) == [] and result.hidden.shopper_kinds == ()
    assert changed(result) == [(ONE, SIZE_8, None)]
    assert [(row.visits, row.requests) for row in result.hidden.traffic][0] == (6, 0)
    # Nobody was told no, so the store's name is what it was, and nobody named a size to come for.
    assert memory.told == [(0, 0, 0)] * 3
    assert all(let_down == () for _, let_down, _ in hope.told)


def test_who_asks_as_they_would_have_has_no_row() -> None:
    result = run(store(WrittenWall()))
    assert outcomes(result) == [(ONE, SIZE_8, None)]
    assert result.hidden == run(store(None)).hidden
    assert result.hidden.not_on_the_wall == ()


def test_requests_written_by_hand_are_not_sent_to_the_wall() -> None:
    wall = WrittenWall(nothing)
    result = run(store(wall, requests=(Request("by hand", at(DAY_ONE, 12), SIZE_8),)))
    assert outcomes(result) == [("by hand", SIZE_8, None)]


def test_what_people_were_told_goes_by_what_they_asked_for() -> None:
    """They asked for size 9, which somebody bought an hour before."""
    memory, hope = WrittenMemory(), WrittenHope({DAY_TWO: ONE})
    early = Request("early", at(DAY_ONE, 10), SIZE_9)
    wall = WrittenWall(takes(SIZE_9))
    result = run(store(wall, requests=(early,), memory=memory, hope=hope))
    assert memory.told[0] == (2, 1, 0)
    # They come again for that, by its name, and are not sent to the wall.
    assert hope.wanted[ONE].first_choice == SIZE_9
    assert outcomes(result)[-1] == (f"{ONE}/again-1", SIZE_9, None)
    assert changed(result) == [(ONE, SIZE_8, SIZE_9)]
    assert [names for _, names, _ in wall.seen] == [(ONE,), (), ()]


def test_who_stays_at_home_never_sees_the_wall_and_who_waits_has_seen_it() -> None:
    today = f"{DAY_THREE}/one"
    wall = WrittenWall(takes(SIZE_9))
    kept = run(store(wall, wish(today), memory=WrittenMemory(frozenset({today}))))
    assert wall.seen[-1][1] == () and changed(kept) == []

    result = run(store(WrittenWall(takes(SIZE_9)), wish(today), patience=EverybodyWaits()))
    (waits,) = result.hidden.waiting_shoppers
    assert (waits.visit_id, waits.variant_id) == (today, SIZE_9)
    assert outcomes(result) == []
    assert changed(result) == [(today, SIZE_8, SIZE_9)]


# --- With a second wish ---


def second_too(first: str | None, second: str | None) -> Answer:
    """What becomes of the two wishes. None: that one is not spoken."""

    def answer(wants: Request) -> Request | None:
        also = wants.second
        if second is not None:
            also = replace(also, first_choice=second, alternatives=())
        if first is None:
            return None if second is None else also
        asks = replace(wants, first_choice=first, alternatives=())
        if second is None:
            return replace(asks, second=None, second_anyway=False)
        return replace(asks, second=also)

    return answer


TWO = f"{ONE}/2"


@pytest.mark.parametrize("anyway", [False, True], ids=["unspoken", "asked"])
def test_who_left_without_a_word_has_not_met_their_first_wish(anyway: bool) -> None:
    memory, hope = WrittenMemory(), WrittenHope({})
    wants = wish(second=SIZE_9, anyway=anyway)
    wall = WrittenWall(second_too(None, SIZE_9 if anyway else None))
    result = run(store(wall, wants, memory=memory, hope=hope))
    assert changed(result) == [(ONE, SIZE_8, None)]
    assert outcomes(result) == ([(TWO, SIZE_9, SIZE_9)] if anyway else [])
    assert [w.event_id for w in result.hidden.unspoken_wishes] == ([] if anyway else [TWO])
    assert memory.told[0] == ((1, 0, 0) if anyway else (0, 0, 0))
    assert result.hidden.traffic[0].requests == anyway


def test_who_only_speaks_of_the_second_wish_is_one_person_who_asked() -> None:
    """It is gone too when they ask. So one person was told no, and may come again for that."""
    memory, hope = WrittenMemory(), WrittenHope({DAY_TWO: TWO})
    early = Request("early", at(DAY_ONE, 10), SIZE_9)
    wall = WrittenWall(second_too(None, SIZE_9))
    wants = wish(second=SIZE_9, anyway=True)
    result = run(store(wall, wants, requests=(early,), memory=memory, hope=hope))
    assert memory.told[0] == (2, 1, 0)  # with the one who came early
    assert outcomes(result)[1:] == [(TWO, SIZE_9, None), (f"{TWO}/again-1", SIZE_9, None)]
    # Each of the two wishes counts once, and the first was never asked for.
    assert demand_totals(result.hidden.outcomes).first_choice_demand == {SIZE_9: 2}
    assert changed(result) == [(ONE, SIZE_8, None)]


@dataclass
class WaitsADay(EverybodyWaits):
    """On the first day everybody goes home to wait. On the second they are back."""

    left: tuple[Request, ...] = ()

    def who_waits(
        self, day: BusinessDay, demand: DayDemand, discount_bps: Mapping[str, int]
    ) -> PatientDemand:
        if day.day == DAY_ONE:
            self.left = demand.requests
            gone = replace(demand, visits=demand.visits - len(self.left), requests=())
            return PatientDemand(gone, waits=self.left)
        if day.day != DAY_TWO:
            return PatientDemand(demand)
        comes = {f"{DAY_TWO}/waited/{one.request_id}": one for one in self.left}
        back = tuple(
            Request(name, at(DAY_TWO, 12), one.first_choice) for name, one in comes.items()
        )
        return PatientDemand(
            replace(demand, visits=demand.visits + len(back), requests=(*demand.requests, *back)),
            comes={name: one.request_id for name, one in comes.items()},
        )


def test_who_only_wants_the_second_thing_can_wait_for_its_markdown() -> None:
    """The first wish counts on the day it was missed, and the second on the day they are back."""
    memory, wall = WrittenMemory(), WrittenWall(second_too(None, SIZE_9))
    wants = wish(second=SIZE_9, anyway=True)
    result = run(store(wall, wants, memory=memory, patience=WaitsADay()))
    (waits,) = result.hidden.waiting_shoppers
    assert (waits.visit_id, waits.variant_id, waits.came_back_day) == (TWO, SIZE_9, DAY_TWO)
    assert outcomes(result) == [(f"{DAY_TWO}/waited/{TWO}", SIZE_9, SIZE_9)]
    assert changed(result) == [(ONE, SIZE_8, None)]
    assert result.hidden.unspoken_wishes == ()
    assert memory.told[:2] == [(0, 0, 0), (1, 0, 0)]


@pytest.mark.parametrize(("size_9", "anyway"), [(1, False), (0, True), (0, False)])
def test_a_second_wish_that_is_not_there_is_silent_only_when_its_turn_comes(
    size_9: int, anyway: bool
) -> None:
    """The first wish is asked by name. Then the second would be, and its shoe is not there."""
    wants = wish(first=SIZE_9, second=SIZE_8, anyway=anyway)
    result = run(store(WrittenWall(second_too(SIZE_9, None)), wants, size_9=size_9))
    assert outcomes(result) == [(ONE, SIZE_9, SIZE_9 if size_9 else None)]
    unspoken = [(w.event_id, w.first_choice) for w in result.hidden.unspoken_wishes]
    if size_9 or anyway:
        assert (changed(result), unspoken) == ([(TWO, SIZE_8, None)], [])
    else:
        assert (changed(result), unspoken) == ([], [(TWO, SIZE_8)])


def test_a_second_wish_for_another_shoe_has_a_row_of_its_own() -> None:
    wants = wish(first=SIZE_9, second=SIZE_8)
    result = run(store(WrittenWall(second_too(SIZE_9, OTHER)), wants, **THREE))
    assert outcomes(result) == [(ONE, SIZE_9, SIZE_9), (TWO, OTHER, OTHER)]
    assert changed(result) == [(TWO, SIZE_8, OTHER)]


def test_who_wanted_two_of_one_thing_asks_for_two_of_another() -> None:
    wants = wish(second=SIZE_8)
    result = run(store(WrittenWall(second_too(OTHER, OTHER)), wants, **THREE))
    assert outcomes(result) == [(ONE, OTHER, OTHER), (TWO, OTHER, OTHER)]
    assert changed(result) == [(ONE, SIZE_8, OTHER), (TWO, SIZE_8, OTHER)]


def test_a_second_choice_that_is_in_the_first_wish_already_comes_out() -> None:
    """The second wish is the one it was, so it has no row. It only has fewer second choices."""
    wants = wish(second=SIZE_9)
    wants = replace(wants, second=replace(wants.second, alternatives=(OTHER, SIZE_8)))

    def answer(whole: Request) -> Request:
        also = replace(whole.second, alternatives=(SIZE_8,))
        return replace(whole, first_choice=OTHER, second=also)

    result = run(store(WrittenWall(answer), wants, **THREE))
    assert outcomes(result) == [(ONE, OTHER, OTHER), (TWO, SIZE_9, SIZE_9)]
    assert result.hidden.outcomes[1].alternatives == (SIZE_8,)
    assert changed(result) == [(ONE, SIZE_8, OTHER)]
    # When their turn does not come, what is written down is all that they wanted.
    early = tuple(Request(f"early {n}", at(DAY_ONE, 10), OTHER) for n in range(2))
    result = run(store(WrittenWall(answer), wants, requests=early, **THREE))
    (left,) = result.hidden.unspoken_wishes
    assert (left.first_choice, left.alternatives) == (SIZE_9, (OTHER, SIZE_8))


def test_a_second_wish_never_spoken_is_written_as_it_was_wanted() -> None:
    """The one size 9 went before they came, so they never get to the second wish."""
    early = Request("early", at(DAY_ONE, 10), SIZE_9)
    wants = wish(first=SIZE_9, second=SIZE_8)
    wall = WrittenWall(second_too(SIZE_9, OTHER))
    result = run(store(wall, wants, requests=(early,), **THREE))
    assert [(w.event_id, w.first_choice) for w in result.hidden.unspoken_wishes] == [(TWO, SIZE_8)]
    assert changed(result) == []


def test_a_second_wish_that_they_picked_already_falls_away() -> None:
    wants = wish(second=SIZE_9, anyway=True)
    result = run(store(WrittenWall(second_too(SIZE_9, None)), wants, size_9=5))
    assert outcomes(result) == [(ONE, SIZE_9, SIZE_9)]
    assert changed(result) == [(ONE, SIZE_8, SIZE_9)]
    # That shoe was on the wall, so it is no row of the table. Nobody asked for it a second time.
    assert [w.event_id for w in result.hidden.unspoken_wishes] == [TWO]


# --- An answer that does not add up ---


def said(demand: DayDemand, *asks: Request, wanted: tuple[Request, ...] = ()) -> WallDemand:
    return WallDemand(replace(demand, requests=asks), {w.request_id: w for w in wanted})


def only_first(asks: Request) -> Request:
    return replace(asks, second=None, second_anyway=False)


NINE = {"first_choice": SIZE_9, "alternatives": ()}


@pytest.mark.parametrize(
    "wrong",
    [
        # Somebody vanishes, or asks for something else, and nobody says so.
        lambda d, w: said(d),
        lambda d, w: said(d, replace(w, **NINE)),
        # What they wanted is not what they wanted, or it says so of somebody who changed nothing.
        lambda d, w: said(d, replace(w, **NINE), wanted=(replace(w, return_after_days=3),)),
        lambda d, w: said(d, w, wanted=(w,)),
        lambda d, w: said(d, w, wanted=(replace(w, request_id="stranger"),)),
        # They ask for what is not there, and for more than they would have taken.
        lambda d, w: said(d, replace(w, alternatives=(SIZE_8,)), wanted=(w,)),
        lambda d, w: said(d, replace(w, first_choice=SIZE_9, alternatives=(SIZE_8,)), wanted=(w,)),
        # Something else about them changes.
        lambda d, w: said(d, replace(w, **NINE, return_after_days=3), wanted=(w,)),
        lambda d, w: said(d, replace(w, **NINE, request_id="other"), wanted=(w,)),
        # The second wish comes alone, although they only ask for it after the first.
        lambda d, w: said(d, w.second, wanted=(w,)),
        # It is on the wall, and it falls away for no reason.
        lambda d, w: said(d, only_first(w), wanted=(w,)),
        # Somebody comes in or goes.
        lambda d, w: WallDemand(replace(d, visits=d.visits + 1)),
        lambda d, w: said(d, w, replace(w, request_id="stranger")),
    ],
)
def test_an_answer_that_does_not_add_up_is_refused(
    wrong: Callable[[DayDemand, Request], WallDemand],
) -> None:
    class Wrong(WrittenWall):
        def who_asks(self, day: BusinessDay, demand: DayDemand, *_: object) -> WallDemand:
            return wrong(demand, *demand.requests) if demand.requests else WallDemand(demand)

    with pytest.raises(ValueError, match="what is on the wall"):
        run(store(Wrong(), wish(second=SIZE_9)))


@pytest.mark.parametrize(
    ("second", "answer"),
    [
        # They would go home with one pair twice.
        (OTHER, lambda w: replace(w, **NINE, second=replace(w.second, **NINE))),
        (OTHER, lambda w: replace(w, **NINE, second=replace(w.second, alternatives=(SIZE_9,)))),
        # They wanted two of one thing, and would now ask for two different ones, or for one.
        (SIZE_8, lambda w: replace(w, **NINE, second=replace(w.second, first_choice=OTHER))),
        (SIZE_8, lambda w: replace(w, **NINE)),
        (SIZE_8, lambda w: only_first(replace(w, **NINE))),
        (SIZE_8, lambda w: w.second),
    ],
)
def test_two_wishes_of_one_person_have_to_go_together(second: str, answer: Answer) -> None:
    wants = wish(second=second, anyway=True)
    wants = replace(wants, second=replace(wants.second, alternatives=(SIZE_9,)))
    with pytest.raises(ValueError, match="what is on the wall"):
        run(store(WrittenWall(answer), wants, **THREE))


@pytest.mark.parametrize("answer", [takes(SIZE_9), nothing])
def test_whose_shoe_is_there_asks_for_it(answer: Answer) -> None:
    with pytest.raises(ValueError, match="what is on the wall"):
        run(store(WrittenWall(answer), size_8=1))


# --- What they wanted, and what they asked for ---


def test_the_answer_key_has_what_they_wanted_and_the_report_what_they_asked_for(
    tmp_path: Path,
) -> None:
    """Three want size 8, which is not there. One asks for it, one for size 9, one says nothing."""

    def answer(wants: Request) -> Request | None:
        if wants.request_id.endswith("b"):
            return takes(SIZE_9)(wants)
        return None if wants.request_id.endswith("c") else wants

    asks = tuple(wish(f"{DAY_ONE}/{name}") for name in "abc")
    scenario = replace(
        boot_store(days=7, units=(0, 1), requests=()),
        demand=WrittenDemand({DAY_ONE: DayDemand(9, asks)}),
        wall=WrittenWall(answer),
    )
    # The two sizes are one shoe in this store's catalog. Here they have to be two.
    scenario = replace(
        scenario,
        variants=tuple(replace(v, color=v.variant_id) for v in scenario.variants),
    )
    run_dir = save(tmp_path, scenario)
    assert changed(RunResult(None, None, read_hidden(run_dir))) == [
        (f"{DAY_ONE}/b", SIZE_8, SIZE_9),
        (f"{DAY_ONE}/c", SIZE_8, None),
    ]
    wanted = daily_true_demand(run_dir, level="variant").filter(date=DAY_ONE)
    assert dict(wanted.select("series_id", "first_choice_requests").rows()) == {
        f"store-0|{SIZE_8}": 3,
        f"store-0|{SIZE_9}": 0,
    }
    weeks = weekly_true_demand(run_dir)
    assert weeks["first_choice_requests"].sum() == 3
    assert weeks["got_first_choice"].sum() == 0
    assert weeks["took_something_else"].sum() == 1
    assert weeks["left_with_nothing"].sum() == 2

    measured = measure_run(run_dir)
    hidden = measured.hidden
    assert (hidden.visits, hidden.requests, hidden.unmet_first_choices) == (9, 2, 1)
    assert (hidden.asked_for_another_shoe, hidden.left_without_a_word) == (1, 1)
    assert (hidden.wishes, hidden.wishes_not_met) == (3, 3)
    text = measured.to_markdown()
    assert "| Asked for another shoe | 1 |" in text
    assert "| Left without a word | 1 |" in text
    assert "| Did not get what they wanted | 3 (100.0%) |" in text


def test_a_run_without_it_says_nothing_of_it(tmp_path: Path) -> None:
    run_dir = save(tmp_path, boot_store(days=7))
    assert not (run_dir / "hidden" / "synthetic_hidden_not_on_the_wall.parquet").exists()
    measured = measure_run(run_dir)
    assert measured.hidden.asked_for_another_shoe is None
    assert measured.hidden.wishes_not_met is None
    for name in ("Asked for another shoe", "Left without a word", "Did not get what they wanted"):
        assert name not in measured.to_markdown()
