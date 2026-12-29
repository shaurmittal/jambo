"""Owners who try to win shoppers back (ml/docs/world/WINS-BACK.md).

When an owner does it belongs to the rescues (test_sim_world_rescue_efforts.py). The owners here do
not wait for that: they start and stop on written days.
"""

from dataclasses import dataclass, replace
from datetime import date, timedelta
from pathlib import Path

import pytest
from test_sim_world_asks_for_time import BOTH, Quiet, lived
from test_sim_world_collections import PROPOSED

from jambo_ml.simulate import assembly, assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.storage.parquet import run_to_disk
from jambo_ml.simulate.truth import who_set_out
from jambo_ml.simulate.world.wins_back import WinsBack, visits_factor

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
STARTS, STOPS = MONDAY + 9 * DAY, MONDAY + 74 * DAY  # the evenings on which the owner decides
DAYS = 130
# Many come for it, so there is something to see within weeks. A tenth more is the most.
WORKS = WinsBack(cost_cents=20_000, most_more=0.1, builds_days=14, fades_days=20)
IN_VAIN = replace(WORKS, most_more=0.0)
OFF = replace(PROPOSED, fixed_costs=True, other_costs=True, owner_habits=True)
OPTIONS = replace(OFF, rescues=True)
BUSY = 0


@dataclass
class Writes(Quiet):
    """An owner who writes to the shoppers from one evening on, and stops on another."""

    def _look_at_trouble(self, today: date, *_: object) -> None:
        # What is decided tonight holds from tomorrow on.
        began = STARTS + DAY if today >= STARTS else None
        self._win_back(began, STOPS + DAY if today >= STOPS else None)


def year(
    owner: type[WorldBackOffice],
    rule: WinsBack = WORKS,
    options: WorldOptions = OPTIONS,
    index: int = BUSY,
) -> tuple:
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(assembly, "WorldBackOffice", owner)
        patch.setattr(assembly_back_office, "rescues", lambda *_: BOTH)
        patch.setattr(assembly_back_office, "wins_back", lambda *_: rule)
        scenario = world_store(SEED, index, MONDAY, DAYS, options)
        ((observed, hidden),) = run_stores(run_id="synthetic-v1-test", scenarios=[scenario])
    return scenario.source["resolved"], observed, hidden


@pytest.fixture(scope="module")
def quiet() -> tuple:
    return year(Quiet)


@pytest.fixture(scope="module")
def busy() -> tuple:
    return year(Writes)


def test_the_draw_changes_nothing_until_an_owner_does_something(quiet: tuple) -> None:
    before, observed, hidden = year(WorldBackOffice, options=OFF)
    drawn, same, also = quiet
    assert (observed, hidden) == (same, also)
    assert not hidden.won_back
    assert "wins_back" not in before
    assert drawn["wins_back"]["most_more"] == 0.1


def test_the_store_pays_for_it_every_thirty_days(quiet: tuple, busy: tuple) -> None:
    def bills(run: tuple) -> list:
        return [
            (p.day, p.cents, p.due_day)
            for p in run[1].postings
            if p.reference.startswith("events/") and p.kind == "invoice"
        ]

    assert bills(quiet) == []
    # The first on the first day of it. The last month is paid in full, though it stops halfway.
    days = [STARTS + DAY + 30 * n * DAY for n in range(3)]
    assert days[-1] < STOPS < days[-1] + 30 * DAY
    assert bills(busy) == [(day, 20_000, day) for day in days]
    paid = {p.reference for p in busy[1].postings if p.kind == "payment"}
    assert sum(name.startswith("events/") for name in paid) == 3


def test_more_people_come_while_it_goes_on_and_a_while_after(busy: tuple) -> None:
    _, _, hidden = busy
    came = {row.day: row.visits for row in hidden.won_back}
    began, ended = STARTS + DAY, STOPS + DAY
    assert min(came) >= began
    assert max(came) < ended + WORKS.fades_days * DAY
    assert any(day > ended for day in came)
    # As many as the paper says, for the visits that this store has without them.
    usual = {row.day: row.visits - came.get(row.day, 0) for row in hidden.traffic}
    expected = sum(
        visits * (visits_factor(WORKS, day, began, ended) - 1) for day, visits in usual.items()
    )
    assert expected > 100
    # Four standard deviations of a count that is this large.
    assert sum(came.values()) == pytest.approx(expected, abs=4 * expected**0.5)


def test_they_want_things_as_everybody_does(busy: tuple) -> None:
    _, _, hidden = busy
    won = sum(row.requests for row in hidden.won_back)
    ids = [row.event_id for row in hidden.outcomes if "/won/visit-" in row.event_id]
    firsts = [name for name in ids if name.count("/") == 2]
    assert len(firsts) == won > 10
    share = won / sum(row.visits for row in hidden.won_back)
    everybody = sum(r.requests for r in hidden.traffic) / sum(r.visits for r in hidden.traffic)
    assert share == pytest.approx(everybody, rel=0.5)


def test_the_others_are_the_same_people(quiet: tuple, busy: tuple) -> None:
    """Until the owner prices or buys differently, all else is the same to the letter."""

    def others(run: tuple) -> dict[date, tuple[int, int]]:
        won = {row.day: (row.visits, row.requests) for row in run[2].won_back}
        return {row.day: (row.visits - won.get(row.day, (0, 0))[0]) for row in run[2].traffic}

    assert others(quiet) == others(busy)

    def before(run: tuple) -> list:
        return [row for row in run[2].outcomes if row.event_id < str(STARTS + DAY)]

    assert before(quiet) == before(busy)


def test_they_have_dice_of_their_own() -> None:
    """Even with as many as the day has of its own, nobody comes in at the moment of another."""
    scenario = world_store(SEED, BUSY, MONDAY, 1, OPTIONS)
    (day,) = business_days(scenario.store, MONDAY, 1)
    own = scenario.demand.requests_for(day, {})
    more = scenario.demand.more_requests(day, {}, 1.0)
    assert len(more.requests) > 3
    assert not {r.at for r in own.requests} & {r.at for r in more.requests}
    assert not {r.request_id for r in own.requests} & {r.request_id for r in more.requests}


def test_an_effort_in_vain_only_costs_money() -> None:
    _, observed, hidden = year(Writes, IN_VAIN)
    assert hidden.won_back == ()
    assert sum(p.reference.startswith("events/") for p in observed.postings) == 6


def test_a_bill_nobody_can_pay_stays_owed_and_does_not_close_the_shop() -> None:
    """It is not among those that cannot wait. The owner puts in no money of their own for it."""
    dear = replace(IN_VAIN, cost_cents=1_000_000_000)
    _, observed, hidden = year(Writes, dear)
    lines = [p for p in observed.postings if p.reference.startswith("events/")]
    assert [p.kind for p in lines] == ["invoice"] * 3
    assert not hidden.closings


@pytest.fixture
def owner() -> WorldBackOffice:
    """An owner by themselves, to ask what they would do on a day."""
    made = []

    @dataclass
    class Kept(Quiet):
        def __post_init__(self) -> None:
            super().__post_init__()
            made.append(self)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(assembly, "WorldBackOffice", Kept)
        patch.setattr(assembly_back_office, "rescues", lambda *_: BOTH)
        patch.setattr(assembly_back_office, "wins_back", lambda *_: WORKS)
        world_store(SEED, BUSY, MONDAY, 1, OPTIONS)
    return made[0]


def test_of_two_efforts_the_larger_counts(owner: WorldBackOffice) -> None:
    owner._win_back(None, None)
    assert owner._won_back == []
    first, again = MONDAY + DAY, MONDAY + 33 * DAY
    for _ in range(2):  # the same news twice is one effort
        owner._win_back(first, None)
    with pytest.raises(ValueError, match="before it had stopped"):
        owner._win_back(again, None)
    owner._win_back(first, MONDAY + 31 * DAY)
    owner._win_back(again, None)
    tries = owner._won_back
    assert tries == [(first, MONDAY + 31 * DAY), (again, None)]
    for n in range(31, 70):
        day = MONDAY + n * DAY
        each = [visits_factor(WORKS, day, *one) for one in tries]
        assert owner._come_for_it(day) == pytest.approx(max(each) - 1)


def test_the_effort_is_as_large_as_the_shop(monkeypatch: pytest.MonkeyPatch) -> None:
    """The draw is given what this owner expects to keep in a week, as the loan is."""
    given = []

    def draw(seed: int, store_id: str, margin: float) -> WinsBack:
        given.append((seed, store_id, margin))
        return WORKS

    monkeypatch.setattr(assembly, "WorldBackOffice", Quiet)
    monkeypatch.setattr(assembly_back_office, "rescues", lambda *_: BOTH)
    monkeypatch.setattr(assembly_back_office, "wins_back", draw)
    for index in (0, 1):
        for others in (False, True):
            world_store(SEED, index, MONDAY, 1, replace(OPTIONS, other_costs=others))
    assert given[0] == given[1] and given[-1] == given[-2]
    assert [(seed, name) for seed, name, _ in given[::2]] == [(SEED, "store-0"), (SEED, "store-1")]
    assert all(margin > 0 for _, _, margin in given)


CROWDS = replace(
    OPTIONS,
    collections=True,
    lost_shoppers=True,
    patient_shoppers=True,
    comes_again=True,
    baskets=True,
    on_the_wall=True,
    catalog_habits=True,
    markdowns=True,
)


def test_who_set_out_is_the_same_whether_the_owner_does_it_or_not(tmp_path: Path) -> None:
    """With every setting that lets people answer to what the owner does. Visits only: what they
    ask for can differ, because the two owners do not mark the same things down."""

    def people(owner: type[WorldBackOffice]) -> object:
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(assembly, "WorldBackOffice", owner)
            patch.setattr(assembly_back_office, "rescues", lambda *_: BOTH)
            patch.setattr(assembly_back_office, "wins_back", lambda *_: WORKS)
            run_dir = run_to_disk(
                run_id="run",
                seed=SEED,
                scenarios=[world_store(SEED, n, MONDAY, DAYS, CROWDS) for n in (0, 1)],
                root=tmp_path / owner.__name__,
            )
        return who_set_out(run_dir).select("store_id", "day", "visits")

    assert people(Writes).equals(people(Quiet))


def test_a_store_that_is_short_can_do_both(monkeypatch: pytest.MonkeyPatch) -> None:
    @dataclass
    class Both(Writes):
        def _look_at_trouble(self, today: date, *_: object) -> None:
            super()._look_at_trouble(today)
            self._ask_for_time(today)

    monkeypatch.setattr(assembly_back_office, "rescues", lambda *_: BOTH)
    monkeypatch.setattr(assembly_back_office, "wins_back", lambda *_: WORKS)
    _, observed, hidden = lived(monkeypatch, Both)
    assert hidden.won_back
    assert any(p.reference.startswith("events/") for p in observed.postings)
