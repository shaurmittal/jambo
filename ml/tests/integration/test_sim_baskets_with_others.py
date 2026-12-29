"""Shoppers who want two things, together with those who come again, wait or stay at home.

baskets, comes_again, patient_shoppers, lost_shoppers and on_the_wall all say what one person does.
So all of them have to mean the same person. Whoever wanted two things and got neither is one person
who left with nothing. They come again for the first thing they asked for, and a second wish that
was never spoken never comes up again. With on_the_wall somebody can say nothing of the first thing
and ask for the second alone, so their only request has /2 at its end. Such people, by hand, are in
tests/core/test_sim_two_wishes.py and test_sim_on_the_wall.py. These tests are about whole generated
stores.
"""

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from pathlib import Path

import pytest
from test_sim_world_quarter import rows_of

from jambo_ml.simulate.assembly import WorldMemory, WorldOptions, world_store
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies
from jambo_ml.simulate.generate import Settings, main, make_dataset
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.hidden import HiddenLog, demand_totals
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, read_manifest, read_observed
from jambo_ml.simulate.truth import daily_true_demand, weekly_true_demand
from jambo_ml.simulate.world.comes_again import comes_again

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
STORES, LONG, SHORT = 8, 120, 60

EVERYTHING = (
    "baskets",
    "comes_again",
    "core_styles",
    "lost_shoppers",
    "next_size",
    "on_the_wall",
    "patient_shoppers",
    "shopper_types",
)
ALL = replace(WorldOptions(), **dict.fromkeys(EVERYTHING, True))
# With seed 42. More than half of those who left with nothing want it later, a third of the buyers
# want two things, some come three times, and its shoppers mind an empty shelf.
COMES = 125
# And here somebody says nothing of the first thing, misses the second, and comes again for it.
# That is rare: the eight stores of the other tests have nobody like it.
ONLY_THE_SECOND = 161


# --- A generated store ---


@dataclass
class HeardMemory(WorldMemory):
    """The world's own. It notes what it was told: who asked, and who left with nothing."""

    told: list[tuple[int, int]] = field(init=False, default_factory=list)

    def fresh(self) -> "HeardMemory":
        return self

    def after_close(self, *, asked: int, disappointed: int, stayed_away: int) -> None:
        self.told.append((asked, disappointed))
        super().after_close(asked=asked, disappointed=disappointed, stayed_away=stayed_away)


def silent(hidden: HiddenLog) -> set[tuple[str, str]]:
    """The wishes that nobody spoke of, because the shoe was not on the wall."""
    return {(r.store_id, r.event_id) for r in hidden.not_on_the_wall if r.asked_for is None}


def people(outcomes: Iterable) -> dict[tuple[str, str], bool]:
    """Everybody who asked for the first time, by store and visit: left they with nothing at all?

    This goes by the ids alone, and not by any function of the simulator.
    """
    left: dict[tuple[str, str], bool] = {}
    for row in outcomes:
        if "/again-" not in row.event_id:
            person = (row.store_id, row.event_id.removesuffix("/2"))
            left[person] = left.get(person, True) and row.fulfilled_variant is None
    return left


def test_the_memory_of_a_store_hears_of_each_person_once() -> None:
    options = WorldOptions(baskets=True, comes_again=True, lost_shoppers=True)
    scenario = world_store(SEED, COMES, MONDAY, LONG, options)
    usual = scenario.memory
    memory = HeardMemory(usual.seed, usual.store_id, usual.rule, usual.weekly_requests)
    result = run_batch(
        run_id="run-1",
        seed=SEED,
        scenarios=[replace(scenario, memory=memory)],
        code_revision="test",
    )
    by_day: dict[date, list] = {row.day: [] for row in result.hidden.traffic}
    for row in result.hidden.outcomes:
        by_day[date.fromisoformat(row.event_id[:10])].append(row)
    expected = []
    for rows in by_day.values():
        left = people(rows)
        expected.append((len(left), sum(left.values())))
    assert memory.told == expected
    asked, disappointed = (sum(numbers) for numbers in zip(*memory.told, strict=True))
    # Neither the asks nor the wishes would give these numbers.
    names = Counter(
        "again" if "/again-" in row.event_id else row.event_id.endswith("/2")
        for row in result.hidden.outcomes
    )
    assert names["again"] and names[True] and names[False] == asked
    assert 0 < disappointed < sum(row.walked_away for row in result.hidden.outcomes)
    plain = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    assert plain.hidden == result.hidden


# --- Everything at once ---


@pytest.fixture(scope="module")
def run_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Eight stores with all eight. --check-repeat makes it again in a fresh Python and compares."""
    root = tmp_path_factory.mktemp("all")
    small = ["--seed", str(SEED), "--stores", str(STORES), "--days", str(LONG)]
    switches = [f"--{name.replace('_', '-')}" for name in EVERYTHING]
    first_day = ["--first-day", MONDAY.isoformat()]
    arguments = [*small, *first_day, *switches, "--check-repeat", "--out", str(root)]
    assert main(arguments) == 0, "the same settings gave other files the second time"
    (made,) = root.iterdir()
    return made


@pytest.fixture(scope="module")
def result(run_dir: Path) -> RunResult:
    return RunResult(read_manifest(run_dir), read_observed(run_dir), read_hidden(run_dir))


def test_with_everything_on_the_stock_adds_up(result: RunResult) -> None:
    for number in range(STORES):
        name = f"store-{number}"
        assert reconcile(result.observed.for_store(name), result.hidden.for_store(name)) == ()


def who_came_again(hidden: HiddenLog) -> dict[tuple[str, str], list]:
    """The later asks of everybody who came again, by the store and the id of what they first asked
    for. Everything about them that has to hold in any run is looked at here.
    """
    first = {(row.store_id, row.event_id): row for row in hidden.outcomes}
    left = people(hidden.outcomes)
    came: dict[tuple[str, str], list] = {}
    for row in hidden.outcomes:
        visit, again, _ = row.event_id.partition("/again-")
        if again:
            came.setdefault((row.store_id, visit), []).append(row)
    for (store, visit), rows in came.items():
        person = store, visit
        assert left[store, visit.removesuffix("/2")]
        # For the second thing only if that is all they asked for.
        if visit.endswith("/2"):
            assert (store, visit.removesuffix("/2")) in silent(hidden) - first.keys()
        assert {row.first_choice for row in rows} == {first[person].first_choice}
        assert {row.alternatives for row in rows} == {first[person].alternatives}
        assert sum(not row.walked_away for row in rows) <= 1
    return came


def test_only_people_who_left_with_nothing_at_all_come_again(result: RunResult) -> None:
    hidden = result.hidden
    came, left = who_came_again(hidden), people(hidden.outcomes)
    first = {(row.store_id, row.event_id): row for row in hidden.outcomes}
    unspoken = {(w.store_id, w.event_id.removesuffix("/2")) for w in hidden.unspoken_wishes}
    # Among them are people who never spoke of a second thing, and some who missed both.
    asked_twice = {(store, name.removesuffix("/2")) for store, name in first if name[-2:] == "/2"}
    assert came.keys() & unspoken
    assert came.keys() & asked_twice
    # Many who missed the first thing and got the second do not come again.
    spoke = asked_twice & first.keys()
    assert any(first[person].walked_away and not left[person] for person in spoke)
    # Some said nothing of the first thing and asked for the second.
    assert asked_twice - spoke and asked_twice - spoke <= silent(hidden)


def test_who_only_asked_for_the_second_thing_comes_again_for_that() -> None:
    scenario = world_store(SEED, ONLY_THE_SECOND, MONDAY, LONG, ALL)
    hidden = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test").hidden
    assert any(visit.endswith("/2") for _, visit in who_came_again(hidden))


def test_every_wish_ends_in_one_place(result: RunResult) -> None:
    """It was asked for, or never spoken because the first was not met, or the shoe was not there
    and they said nothing. And a second wish has a first, unless they waited with it.
    """
    hidden = result.hidden
    asked = {(r.store_id, r.event_id) for r in hidden.outcomes if "/again-" not in r.event_id}
    unspoken = {(wish.store_id, wish.event_id) for wish in hidden.unspoken_wishes}
    quiet = silent(hidden)
    assert asked and unspoken and quiet
    everything = asked | unspoken | quiet
    assert len(everything) == len(asked) + len(unspoken) + len(quiet)
    for store, name in everything:
        if name.endswith("/2") and "/waited/" not in name:
            assert (store, name.removesuffix("/2")) in asked | quiet
    # Who asked for another shoe has a request, unless they went home to wait for that one.
    waited = {(row.store_id, row.visit_id) for row in hidden.waiting_shoppers}
    instead = {(r.store_id, r.event_id) for r in hidden.not_on_the_wall if r.asked_for is not None}
    assert instead and instead <= asked | waited


def test_a_wish_that_was_never_spoken_is_in_no_request_and_no_sale(result: RunResult) -> None:
    hidden = result.hidden
    asked = [(row.store_id, row.event_id) for row in hidden.outcomes]
    for wish in hidden.unspoken_wishes:
        assert wish.event_id.endswith("/2") and "/again-" not in wish.event_id
    unspoken = {(wish.store_id, wish.event_id) for wish in hidden.unspoken_wishes}
    assert len(unspoken) == len(hidden.unspoken_wishes) > 0
    assert not unspoken & {(store, name.partition("/again-")[0]) for store, name in asked}


def test_who_comes_back_for_a_markdown_wants_one_thing_and_is_counted_once(
    result: RunResult,
) -> None:
    hidden = result.hidden
    asked = {(row.store_id, row.event_id) for row in hidden.outcomes}
    waited = {(row.store_id, row.visit_id) for row in hidden.waiting_shoppers}
    back = {(store, name) for store, name in asked if "/waited/" in name}
    assert waited and back
    # Each of them went home for that one thing. It is the second only if they said nothing of the
    # first, and nobody comes back for both.
    went = {(store, name.partition("/waited/")[2].partition("/again-")[0]) for store, name in back}
    assert went <= waited
    first = {(store, visit.removesuffix("/2")) for store, visit in waited if visit[-2:] == "/2"}
    assert first <= silent(hidden) - waited
    # They were no request on the day they went home, so nobody is counted twice.
    assert not waited & asked


def test_the_counters_of_a_run_agree_about_who_is_who(run_dir: Path, result: RunResult) -> None:
    hidden, measured = result.hidden, measure_run(run_dir).hidden
    left, quiet = people(hidden.outcomes), silent(hidden)
    again = [row for row in hidden.outcomes if "/again-" in row.event_id]
    second = [row for row in hidden.outcomes if row.event_id.endswith("/2")]
    # Who asked for the second thing alone is one of the people, and it is their only request.
    asked = {(row.store_id, row.event_id) for row in hidden.outcomes}
    alone = {(row.store_id, row.event_id.removesuffix("/2")) for row in second} - asked
    assert alone and alone <= quiet
    wanted = len(left) + len(second) - len(alone)
    assert len(hidden.outcomes) == wanted + len(again)
    # Traffic is of people who came in, also those who came again.
    assert sum(row.requests for row in hidden.traffic) == len(left) + len(again)
    # The report has each wish that was spoken, once. The demand has those of which nobody said
    # anything because the shoe was not there, too.
    assert measured.requests == wanted
    assert sum(demand_totals(hidden.outcomes).first_choice_demand.values()) == wanted
    demand = daily_true_demand(run_dir, level="variant")["first_choice_requests"].sum()
    assert demand == measured.wishes == wanted + len(quiet) > wanted
    # The weeks are whole ones, and the last day of the run is in none.
    last_day = (MONDAY + (LONG - 1) * DAY).isoformat()
    in_no_week = [
        name for _, name in [*asked, *quiet] if name.startswith(last_day) and "/again-" not in name
    ]
    in_weeks = weekly_true_demand(run_dir)["first_choice_requests"].sum()
    assert in_weeks == demand - len(in_no_week)
    assert measured.people_who_came_again == len(
        {(row.store_id, row.event_id.partition("/again-")[0]) for row in again}
    )
    then = measured.people_who_then_bought
    assert then == sum(not row.walked_away for row in again) > 0
    assert len(result.observed.sales) == wanted - measured.walk_aways + then


def test_with_everything_on_a_shorter_run_is_the_start_of_a_longer_one(
    result: RunResult, tmp_path: Path
) -> None:
    made = make_dataset(Settings(SEED, STORES, SHORT, MONDAY, ALL), "short", tmp_path)
    short = RunResult(read_manifest(made), read_observed(made), read_hidden(made))
    last = MONDAY + (SHORT - 1) * DAY
    for number in range(STORES):
        begun, whole = (rows_of(one, f"store-{number}", last) for one in (short, result))
        # A run can only say who came back for a markdown while it lasted.
        for rows in (begun, whole):
            rows["waiting_shoppers"] = [
                replace(row, came_back_day=None) for row in rows["waiting_shoppers"]
            ]
        assert begun == whole
    assert short.hidden.unspoken_wishes and short.hidden.not_on_the_wall
    assert any("/again-" in row.event_id for row in short.hidden.outcomes)


# --- What cannot be compared ---


@pytest.mark.parametrize(
    "name", ["lost_shoppers", "patient_shoppers", "comes_again", "baskets", "on_the_wall"]
)
def test_each_of_the_five_has_its_own_word_when_two_rules_are_compared(
    name: str, tmp_path: Path
) -> None:
    options = replace(WorldOptions(), **{name: True})
    made = make_dataset(Settings(SEED, 1, 14, MONDAY, options), "on", tmp_path)
    with pytest.raises(ValueError, match=f"^With {name} "):
        compare_policies([made, made], labels=["one", "other"])


def test_some_of_the_eight_stores_have_people_who_come_again() -> None:
    shares = [comes_again(SEED, f"store-{number}").share for number in range(STORES)]
    assert min(shares) == 0 < max(shares)
