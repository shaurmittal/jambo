"""Shoppers who come back for a size that was gone, with comes_again (ml/docs/world/COMES-AGAIN.md).

Without it whoever leaves with nothing is lost for good. With it some of them look in again after
some days, and others are called when a box brings their size. The world says who and when. These
tests hold the runtime to its part: the right people come in for what they first wanted, a person
is counted once, and no record of the store shows that somebody was there before.
"""

import json
from collections.abc import Mapping
from dataclasses import asdict, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from sim_fixture import DAY_ONE, DAY_TWO, SIZE_8, SIZE_9, at
from test_sim_comes_again import box, office
from test_sim_demand import WrittenDemand
from test_sim_weekly import boot_store
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_patient_shoppers import ALL as WITH_PATIENT_SHOPPERS
from test_sim_world_patient_shoppers import prices_of
from test_sim_world_quarter import rows_of

from jambo_ml.simulate.assembly import WorldHope, WorldOptions, world_store
from jambo_ml.simulate.core.clock import business_days, local_day
from jambo_ml.simulate.core.interfaces import DayDemand, Request
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, run_fingerprint, run_to_disk
from jambo_ml.simulate.truth import daily_true_demand
from jambo_ml.simulate.world.comes_again import (
    ComesAgain,
    Hoping,
    LetDown,
    comes_again,
    this_morning,
    tonight,
)
from jambo_ml.simulate.world.lost_shoppers import (
    after_a_day,
    first_memory,
    lost_shoppers,
    stays_away,
)

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
RULES = ("owner", "last_month", "weeks_of_stock")

OFF = WorldOptions()
ON = WorldOptions(comes_again=True)
# With everything beside it, also the shoppers who stay at home and those who wait for a markdown.
ALL_BUT = replace(WITH_PATIENT_SHOPPERS, core_styles=True)
ALL = replace(ALL_BUT, comes_again=True)
LONG = 120

# With seed 42. In the first more than half of those who left with nothing want it later, some leave
# a name and some come three times, and its shoppers mind an empty shelf. In the second nobody ever
# comes again.
COMES, NOBODY = 125, 1
# And here some who had waited for a markdown find their size gone when they are back.
WAITS_TOO = 152


def source(index: int, options: WorldOptions = ON) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, 1, options).source


@lru_cache(maxsize=16)
def lived(index: int, options: WorldOptions = ALL, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def asks_again(result: RunResult) -> list:
    """The rows of those who came again, told by the id alone."""
    return [row for row in result.hidden.outcomes if "/again-" in row.event_id]


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.comes_again is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    assert not [r for r in read_hidden(run_dir).outcomes if not r.first_ask]
    assert "Came again" not in measure_run(run_dir).to_markdown()


@pytest.mark.parametrize("options", [OFF, ALL_BUT], ids=["alone", "with everything"])
def test_where_nobody_comes_again_the_store_is_the_same_as_without(options: WorldOptions) -> None:
    assert comes_again(SEED, f"store-{NOBODY}").share == 0
    on = lived(NOBODY, replace(options, comes_again=True))
    off = lived(NOBODY, options)
    assert any(row.walked_away for row in off.hidden.outcomes)
    assert (on.observed, on.hidden) == (off.observed, off.hidden)


# --- Written down ---


def test_the_manifest_has_the_five_numbers_the_store_drew() -> None:
    kinds = set()
    for index in range(20):
        says, rule = source(index)["resolved"], comes_again(SEED, f"store-{index}")
        assert says == source(index, OFF)["resolved"] | {"comes_again": asdict(rule)}
        assert len(says["comes_again"]) == 5
        kinds.add(rule.share > 0)
    assert kinds == {True, False}
    json.dumps(says)


# --- Who comes, when and for what ---


@pytest.mark.parametrize("options", [ON, *(replace(ALL, buying_rule=rule) for rule in RULES)])
def test_the_world_says_who_comes_again(options: WorldOptions) -> None:
    """Work out every day again, from the rows of the run and the world's functions."""
    result, name = lived(COMES, options), f"store-{COMES}"
    rule, mind = comes_again(SEED, name), lost_shoppers(SEED, name)
    scenario = world_store(SEED, COMES, MONDAY, LONG, options)
    memory = first_memory(mind, scenario.store.weekly_visits * scenario.demand.policy.conversion)
    offers = prices_of(result)

    outcomes: dict[date, dict] = {}
    for row in result.hidden.outcomes:
        day = local_day(row.at, scenario.store.timezone)
        outcomes.setdefault(day, {})[row.event_id] = row
    # What really came, and not what somebody typed in.
    typed_wrong = {row.observed_event_id: row.true_units for row in result.hidden.receipt_errors}
    boxes: dict[date, set[str]] = {}
    for row in result.observed.receipts:
        if typed_wrong.get(row.event_id, row.received_units) > 0:
            boxes.setdefault(row.day, set()).add(row.variant_id)
    traffic = {row.day: row for row in result.hidden.traffic}
    home = {row.day: row for row in result.hidden.stayed_home}
    assert (home.keys() == traffic.keys()) is options.lost_shoppers

    waiting: tuple[Hoping, ...] = ()
    first: dict[str, tuple] = {}  # what each person first asked for, and the opening of that day
    came_in: set[str] = set()
    times, called, on_a_closed_day = set(), 0, 0
    open_days = {row.day for row in result.observed.store_days if row.is_open}
    for day in business_days(scenario.store, MONDAY, len(offers)):
        asked = outcomes.get(day.day, {})
        came_in |= boxes.get(day.day, set())
        made = scenario.demand.requests_for(day, offers[day.day])
        lost = set()
        if options.lost_shoppers:
            visits = (f"{day.day}/visit-{n:05d}" for n in range(1, made.visits + 1))
            lost = {visit for visit in visits if stays_away(SEED, name, visit, mind, memory)}
        usual = {r.request_id: r for r in made.requests if r.request_id not in lost}
        came: tuple[Hoping, ...] = ()
        if day.day in open_days:
            came, waiting = this_morning(waiting, day.day)

        # Everybody else is as they were made, and nobody is there whom the world did not name.
        assert asked.keys() == usual.keys() | {one.ask_id for one in came}
        assert all(asked[key].at == request.at for key, request in usual.items())
        for one in came:
            row, (then, opened) = asked[one.ask_id], first[one.visit_id]
            assert then.fulfilled_variant is None
            assert row.first_choice == then.first_choice == one.variant_id
            assert (row.alternatives, row.return_after_days) == (
                then.alternatives,
                then.return_after_days,
            )
            assert row.at - day.opens_at == then.at - opened
            assert day.opens_at <= row.at < day.closes_at
            times.add(one.times)
        visits = made.visits - len(lost) + len(came)
        assert (traffic[day.day].visits, traffic[day.day].requests) == (visits, len(asked))

        # The memory of the shoppers hears of each person once, or tomorrow others stay at home.
        news = [row for key, row in asked.items() if key in usual]
        stayed = len(made.requests) - len(usual)
        if options.lost_shoppers:
            assert (home[day.day].visits, home[day.day].requests) == (len(lost), stayed)
        disappointed = sum(row.walked_away for row in news)
        memory = after_a_day(
            mind, memory, asked=len(news), disappointed=disappointed, stayed_away=stayed
        )

        if day.day not in open_days:
            assert not asked
            on_a_closed_day += len(came_in)
            continue
        first |= {row.event_id: (row, day.opens_at) for row in news}
        names = sum(one.comes is None for one in waiting)
        waiting = tonight(
            SEED,
            name,
            rule,
            waiting,
            came,
            [LetDown(key, row.first_choice) for key, row in asked.items() if row.walked_away],
            came_in,
            day.day,
        )
        called += names > 0 and bool(came_in)
        came_in = set()
    assert times == {1, 2, 3}
    assert called and on_a_closed_day
    assert result.hidden.waiting_shoppers == ()  # nobody in this store waits for a markdown


def test_who_first_waited_for_a_markdown_can_come_again_too() -> None:
    """The id then says both, and it is still one person who asked once before."""
    store = world_store(SEED, COMES, MONDAY, 1, ON).store
    monday, tuesday = business_days(store, MONDAY, 2)
    always = ComesAgain(share=1.0, names=0.0, gap_days=1, longest_days=30, most_times=3)
    hope = WorldHope(SEED, store.store_id, always)
    name = f"{MONDAY}/waited/2026-01-01/visit-00007"
    asks = Request(name, monday.opens_at + timedelta(hours=1), "8", (), 3, "easy")
    others = DayDemand(4, (Request("other", tuesday.opens_at, "9"),))

    assert hope.who_comes_again(monday, others).demand == others
    hope.after_close(monday, let_down=[asks], came_in=frozenset())
    said = hope.who_comes_again(tuesday, others)
    later = replace(asks, request_id=f"{name}/again-1", at=tuesday.opens_at + timedelta(hours=1))
    assert said.again == {f"{name}/again-1": name}
    assert said.demand == DayDemand(5, (*others.requests, later))
    # A run can be made twice from one scenario. The second one begins with nobody.
    assert hope.fresh().waiting == () and hope.fresh().wanted == {}


def test_somebody_who_waited_for_a_markdown_comes_again_in_a_real_run() -> None:
    options = replace(ON, patient_shoppers=True)
    result = lived(WAITS_TOO, options, 60)
    asks: dict[str, list] = {}
    for row in result.hidden.outcomes:
        if "/waited/" in row.event_id:
            person, _, time = row.event_id.partition("/again-")
            asks.setdefault(person, []).append((time, row))
    came = {person: rows for person, rows in asks.items() if len(rows) > 1}
    assert max(len(rows) for rows in came.values()) == 4
    for person, rows in came.items():
        assert [time for time, _ in rows] == ["", "1", "2", "3"][: len(rows)]
        assert len({row.first_choice for _, row in rows}) == 1
        assert all(row.walked_away for _, row in rows[:-1])
        # The row of the one who waited names the visit before the markdown, and only once.
        visit = person.partition("/waited/")[2]
        (home,) = [row for row in result.hidden.waiting_shoppers if row.visit_id == visit]
        assert home.came_back_day == date.fromisoformat(person[:10])
    assert reconcile(result.observed, result.hidden) == ()


class SeenHope(WorldHope):
    """The world's own, and a test can look into it after the run."""

    def fresh(self) -> "SeenHope":
        return self


def test_who_comes_again_and_takes_something_else_hopes_no_longer(tmp_path: Path) -> None:
    """Both sizes are gone on the first day. On the second there is a box of the other one."""
    always = ComesAgain(share=1.0, names=0.0, gap_days=1, longest_days=60, most_times=3)
    hope = SeenHope(SEED, "store-0", always)
    asks = Request("one", at(DAY_ONE, 11), SIZE_8, alternatives=(SIZE_9,))
    scenario = replace(
        boot_store(days=7, units=(0, 0), requests=()),
        demand=WrittenDemand({DAY_ONE: DayDemand(1, (asks,))}),
        hope=hope,
        back_office=office({DAY_TWO: (box(DAY_TWO, 5, SIZE_9),)}),
    )
    run_dir = run_to_disk(run_id="other", seed=SEED, scenarios=[scenario], root=tmp_path)
    rows = [(row.event_id, row.fulfilled_variant) for row in read_hidden(run_dir).outcomes]
    assert rows == [("one", None), ("one/again-1", SIZE_9)]
    assert (hope.waiting, hope.wanted) == ((), {})
    hidden = measure_run(run_dir).hidden
    assert (hidden.people_who_came_again, hidden.people_who_then_bought) == (1, 1)
    assert (hidden.requests, hidden.walk_aways, hidden.substitutions) == (1, 1, 0)


def test_who_comes_again_on_a_shorter_day_is_there_a_minute_before_the_close() -> None:
    store = world_store(SEED, COMES, MONDAY, 1, ON).store
    monday, tuesday = business_days(store, MONDAY, 2)
    always = ComesAgain(share=1.0, names=0.0, gap_days=1, longest_days=30, most_times=3)
    shorter = replace(tuesday, closes_at=tuesday.closes_at - timedelta(hours=2))
    late = Request("late", monday.closes_at - timedelta(seconds=1), "8", ("9",))
    for today, expected in (
        (shorter, shorter.closes_at - timedelta(minutes=1)),
        (tuesday, tuesday.closes_at - timedelta(seconds=1)),
    ):
        hope = WorldHope(SEED, store.store_id, always)
        hope.after_close(monday, let_down=[late], came_in=frozenset())
        (back,) = hope.who_comes_again(today, DayDemand(0)).demand.requests
        assert back == replace(late, request_id="late/again-1", at=expected)


def test_it_works_without_an_owner_and_then_nobody_is_called() -> None:
    result = lived(COMES, replace(ALL, buying=False))
    rows = asks_again(result)
    assert rows and not result.observed.receipts
    assert reconcile(result.observed, result.hidden) == ()


@pytest.mark.parametrize("options", [ON, *(replace(ALL, buying_rule=rule) for rule in RULES)])
def test_stock_adds_up(options: WorldOptions) -> None:
    result = lived(COMES, options)
    assert reconcile(result.observed, result.hidden) == ()


@pytest.mark.parametrize("index", [COMES, NOBODY])
@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_a_shorter_run_is_the_start_of_a_longer_one(options: WorldOptions, index: int) -> None:
    short, long = lived.__wrapped__(index, options, 60), lived(index, options)
    last = MONDAY + 59 * DAY
    begun, whole = (rows_of(result, f"store-{index}", last) for result in (short, long))
    # A run can only say who came back for a markdown while it lasted.
    for rows in (begun, whole):
        rows["waiting_shoppers"] = [
            replace(row, came_back_day=None) for row in rows["waiting_shoppers"]
        ]
    assert begun == whole
    assert bool(asks_again(short)) is (index == COMES)


def test_a_scenario_can_be_run_twice() -> None:
    """The second run begins with nobody who hopes for anything."""
    scenario = world_store(SEED, COMES, MONDAY, LONG, ON)
    first, second = (
        run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
        for _ in range(2)
    )
    assert asks_again(first)
    assert (first.observed, first.hidden) == (second.observed, second.hidden)


# --- What is hidden and what is not ---


def test_nothing_of_it_is_in_an_observed_row_an_export_or_a_feature(tmp_path: Path) -> None:
    scenario = world_store(SEED, COMES, MONDAY, LONG, ALL)
    run_dir = run_to_disk(run_id="on", seed=SEED, scenarios=[scenario], root=tmp_path)
    assert [row for row in read_hidden(run_dir).outcomes if not row.first_ask]
    exported = export_run(run_dir, tmp_path / "export")
    own = {"comes_again", *asdict(comes_again(SEED, f"store-{COMES}"))}
    given = [path for path in exported.rglob("*") if path.is_file()]
    for path in (*(run_dir / "observed").iterdir(), *given):
        if path.suffix != ".parquet":
            text = path.read_text(encoding="utf-8")
            assert not [name for name in (*own, "again-") if name in text], path
            continue
        table = pl.read_parquet(path)
        assert not own & set(table.columns), path
        for column in table.select(pl.col(pl.String)):
            assert not column.str.contains("again-").any(), (path, column.name)
    for table, columns in EXPORTED.items():
        path = exported / "observed" / f"synthetic_observed_{table}.parquet"
        assert pl.read_parquet(path).columns == list(columns)
    assert not own & set(FEATURE_ALLOWLIST)


def test_a_sale_to_somebody_who_came_again_looks_like_any_other() -> None:
    result = lived(COMES)
    sales = {row.event_id: row for row in result.observed.sales}
    bought = [sales[row.sale_event_id] for row in asks_again(result) if row.sale_event_id]
    assert bought
    numbers = [row.sequence for row in result.observed.sales]
    assert len(set(numbers)) == len(numbers)
    for sale in bought:
        assert sale.event_id == f"obs-{sale.sequence:06d}"
        assert sale.units == 1


# --- The command and those who read the run ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--comes-again"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-comes-again"


def test_the_same_seed_makes_the_same_files_twice_and_the_report_counts_persons(
    tmp_path: Path,
) -> None:
    # --check-repeat makes the second one in a fresh Python.
    small = ["--seed", "42", "--stores", "8", "--days", "60", "--first-day", "2026-01-05"]
    arguments = [*small, "--comes-again", "--check-repeat", "--out", str(tmp_path / "runs")]
    assert main(arguments) == 0
    (run_dir,) = (tmp_path / "runs").iterdir()
    rows = read_hidden(run_dir).outcomes
    first = [row for row in rows if "/again-" not in row.event_id]
    again = [row for row in rows if "/again-" in row.event_id]
    people = {(row.store_id, row.event_id.rpartition("/")[0]) for row in again}
    assert 0 < len(people) < len(again)
    assert people <= {(row.store_id, row.event_id) for row in first if row.walked_away}

    measures = measure_run(run_dir)
    hidden = measures.hidden
    assert hidden.people_who_came_again == len(people)
    assert hidden.people_who_then_bought == sum(not row.walked_away for row in again) > 0
    assert (hidden.requests, hidden.walk_aways) == (len(first), sum(r.walked_away for r in first))
    assert hidden.requests == sum(month.requests for month in hidden.months)
    assert hidden.requests == sum(group.requests for group in hidden.demand_groups)
    assert "| Came again for what was gone |" in measures.to_markdown()
    wanted = daily_true_demand(run_dir, level="variant")["first_choice_requests"].sum()
    assert wanted == len(first)


def test_the_policy_table_has_each_of_them_once(tmp_path: Path) -> None:
    run_dir = make_dataset(Settings(SEED, 8, 60, MONDAY, ON), "on", tmp_path)
    table = compare_policies([run_dir, run_dir], labels=["one", "other"])
    ones = [one for one, _ in table.currencies.values()]
    rows = read_hidden(run_dir).outcomes
    later = [(row.store_id, row.event_id) for row in rows if "/again-" in row.event_id]
    people = {(store_id, name.split("/again-")[0]) for store_id, name in later}
    assert sum(money.came_again_requests for money in ones) == len(people) > 0
    assert sum(money.requests for money in ones) == len(rows) - len(later)
