"""Shoppers who go home to wait for a markdown, with patient_shoppers.

ml/docs/world/PATIENT-SHOPPERS.md. Without it a markdown only ever brings more people. With it some
who would ask at the full price go home instead, and some of them come back once their shoe is
marked down. The world says who. These tests hold the runtime to its part: the right people are
taken out and brought in, a hidden table says so, and no record of the store does.
"""

import json
from collections.abc import Mapping
from dataclasses import asdict, fields, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_lost_shoppers import ALL as WITH_LOST_SHOPPERS
from test_sim_world_quarter import rows_of

from jambo_ml.simulate.assembly import WorldOptions, _back_for_it, world_store
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.interfaces import DayDemand, Request
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import WaitingShopper
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import (
    read_hidden,
    read_manifest,
    run_fingerprint,
    run_to_disk,
)
from jambo_ml.simulate.world.choice import moved_by_a_discount
from jambo_ml.simulate.world.lost_shoppers import (
    after_a_day,
    first_memory,
    lost_shoppers,
    stays_away,
)
from jambo_ml.simulate.world.patient_shoppers import Prices, Wish, one_day, patient_shoppers

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
RULES = ("owner", "last_month", "weeks_of_stock")
FILE = "synthetic_hidden_waiting_shoppers.parquet"

OFF = WorldOptions()
ON = WorldOptions(patient_shoppers=True)
# With everything beside it, also the shoppers who stay at home and those of several kinds.
ALL_BUT = replace(WITH_LOST_SHOPPERS, shopper_types=True)
ALL = replace(ALL_BUT, patient_shoppers=True)
LONG = 120

# With seed 42. In the first 61 people go home to wait with this setting alone and 17 of them come
# back, 12 and 2 with everything beside it, and its shoppers mind an empty shelf too. In the second
# nobody ever waits.
WAITS, NOBODY = 388, 202


def source(index: int, options: WorldOptions = ON) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, 1, options).source


@lru_cache(maxsize=16)
def lived(index: int, options: WorldOptions = ALL, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.patient_shoppers is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    assert not (run_dir / "hidden" / FILE).exists()
    assert read_hidden(run_dir).waiting_shoppers == ()
    assert "wait for a markdown" not in measure_run(run_dir).to_markdown()


@pytest.mark.parametrize("options", [OFF, ALL_BUT], ids=["alone", "with everything"])
def test_where_nobody_waits_the_store_is_the_same_as_without(options: WorldOptions) -> None:
    assert patient_shoppers(SEED, f"store-{NOBODY}").strength == 0
    on = lived(NOBODY, replace(options, patient_shoppers=True))
    off = lived(NOBODY, options)
    assert (on.observed, on.hidden) == (off.observed, off.hidden)


# --- Written down ---


def test_the_manifest_has_what_the_store_drew_and_no_other_place_does() -> None:
    kinds = set()
    for index in range(20):
        says, rule = source(index)["resolved"], patient_shoppers(SEED, f"store-{index}")
        assert says == source(index, OFF)["resolved"] | {"patient_shoppers": asdict(rule)}
        assert len(says["patient_shoppers"]) == 5
        kinds.add(rule.strength > 0)
    assert kinds == {True, False}
    json.dumps(says)


# --- Who goes home and who comes back ---


def prices_of(result: RunResult) -> dict[date, dict[str, int]]:
    """What was off each price on every day, from the store's own records."""
    changes: dict[date, list] = {}
    for row in result.observed.price_changes:
        changes.setdefault(row.day, []).append(row)
    offers, by_day = {}, {}
    for row in result.observed.store_days:
        offers |= {change.variant_id: change.discount_bps for change in changes.get(row.day, ())}
        by_day[row.day] = {variant: bps for variant, bps in offers.items() if bps}
    return by_day


@pytest.mark.parametrize("options", [ON, *(replace(ALL, buying_rule=rule) for rule in RULES)])
def test_the_world_says_who_waits_and_who_comes_back(options: WorldOptions) -> None:
    """Work out every day again, from the rows of the run and the world's functions."""
    result, name = lived(WAITS, options), f"store-{WAITS}"
    rule, mind = patient_shoppers(SEED, name), lost_shoppers(SEED, name)
    scenario = world_store(SEED, WAITS, MONDAY, LONG, options)
    demand = scenario.demand
    kinds = {None: demand.policy}
    if demand.types is not None:
        kinds = demand.types.policies(demand.policy)
    moved = {kind: moved_by_a_discount(policy, demand.products) for kind, policy in kinds.items()}
    memory = first_memory(mind, scenario.store.weekly_visits * demand.policy.conversion)
    launches = [row.launch_day for row in scenario.variants]
    offers, known = prices_of(result), Prices()

    outcomes: dict[date, dict] = {}
    for row in result.hidden.outcomes:
        outcomes.setdefault(date.fromisoformat(row.event_id[:10]), {})[row.event_id] = row
    waiting: dict[date, dict] = {}
    for row in result.hidden.waiting_shoppers:
        waiting.setdefault(row.day, {})[row.visit_id] = row
    traffic = {row.day: row for row in result.hidden.traffic}
    home, wanted, back = {}, {}, 0
    if options.lost_shoppers:
        home = {row.day: row for row in result.hidden.stayed_home}

    open_days = {row.day for row in result.observed.store_days if row.is_open}
    days = business_days(scenario.store, MONDAY, len(result.observed.store_days))
    for day in days:
        made = demand.requests_for(day, offers[day.day])
        lost = set()
        if options.lost_shoppers:
            visits = (f"{day.day}/visit-{n:05d}" for n in range(1, made.visits + 1))
            lost = {visit for visit in visits if stays_away(SEED, name, visit, mind, memory)}
        left = [r for r in made.requests if r.request_id not in lost]
        waits, comes = set(), {}
        if day.day in open_days:
            today = one_day(
                SEED,
                name,
                rule,
                known,
                day.day,
                [Wish(r.request_id, r.first_choice, moved[r.kind]) for r in left],
                offers[day.day],
                sum(launch <= day.day for launch in launches),
            )
            known = today.tonight
            waits = {one.visit_id for one in today.waits}
            comes = {one.visit_id: one for one in today.comes}
        # Nobody is counted as lost and as waiting. The table names just those who went home.
        table = waiting.get(day.day, {})
        assert set(table) == waits
        assert not waits & lost
        wanted |= {r.request_id: (r, day) for r in left if r.request_id in waits}
        for visit, row in table.items():
            assert row.variant_id == wanted[visit][0].first_choice
            assert row.at == day.closes_at

        # They are out of the day's requests, and everybody else is as they were made.
        asked = outcomes.get(day.day, {})
        usual = {r.request_id: r for r in left if r.request_id not in waits}
        assert not waits & set(asked)
        returned = {key: row for key, row in asked.items() if key not in usual}
        assert {key: asked[key].first_choice for key in usual} == {
            key: request.first_choice for key, request in usual.items()
        }
        assert all(asked[key].at == usual[key].at for key in usual)

        # Whoever comes back asks for that one shoe, at the time of day they first came.
        assert len(returned) == len(comes)
        for visit, one in comes.items():
            first, went = wanted[visit]
            ((key, row),) = [(k, r) for k, r in returned.items() if k.endswith(f"/{visit}")]
            assert key.startswith(f"{day.day}/")
            assert (row.first_choice, row.alternatives) == (one.variant_id, ())
            assert row.return_after_days == first.return_after_days
            assert row.at - day.opens_at == first.at - went.opens_at
            assert day.opens_at <= row.at < day.closes_at
            assert waiting[went.day][visit].came_back_day == day.day
            back += 1

        visits = made.visits - len(lost) - len(waits) + len(comes)
        assert (traffic[day.day].visits, traffic[day.day].requests) == (visits, len(asked))
        gone = sum(r.request_id in lost for r in made.requests)
        if options.lost_shoppers:
            assert (home[day.day].visits, home[day.day].requests) == (len(lost), gone)
        memory = after_a_day(
            mind,
            memory,
            asked=len(asked),
            disappointed=sum(row.fulfilled_variant is None for row in asked.values()),
            stayed_away=gone,
        )
    rows = result.hidden.waiting_shoppers
    assert back == sum(row.came_back_day is not None for row in rows)
    assert 0 < back < len(rows)


def test_who_comes_back_on_a_shorter_day_is_there_a_minute_before_the_close() -> None:
    store = world_store(SEED, WAITS, MONDAY, 1, ON).store
    (day,) = business_days(store, MONDAY + 9 * DAY, 1)
    first = Request(f"{MONDAY}/visit-00007", day.opens_at, "8", ("9",), 3, "easy")
    late = _back_for_it(first, day.closes_at - day.opens_at, day)
    assert late == replace(
        first,
        request_id=f"{day.day}/waited/{MONDAY}/visit-00007",
        at=day.closes_at - timedelta(minutes=1),
        alternatives=(),
    )
    # The last second of a day of the same length is still that second.
    second = day.closes_at - day.opens_at - timedelta(seconds=1)
    assert _back_for_it(first, second, day).at == day.closes_at - timedelta(seconds=1)


def test_a_request_keeps_its_kind_when_it_comes_back() -> None:
    hidden = lived(WAITS).hidden
    assert [row.event_id for row in hidden.shopper_kinds] == [r.event_id for r in hidden.outcomes]
    assert len({row.event_id for row in hidden.outcomes}) == len(hidden.outcomes)


def test_it_works_without_an_owner_and_then_nobody_waits() -> None:
    """Without an owner nothing is ever marked down."""
    off = lived(WAITS, replace(ALL_BUT, buying=False))
    on = lived(WAITS, replace(ALL, buying=False))
    assert (on.observed, on.hidden) == (off.observed, off.hidden)


@pytest.mark.parametrize("options", [ON, *(replace(ALL, buying_rule=rule) for rule in RULES)])
def test_stock_adds_up(options: WorldOptions) -> None:
    result = lived(WAITS, options)
    assert reconcile(result.observed, result.hidden) == ()


@pytest.mark.parametrize(("options", "days"), [(ON, 90), (ALL, 35)])
def test_a_shorter_run_is_the_start_of_a_longer_one(options: WorldOptions, days: int) -> None:
    """Except that a run can only say who came back while it lasted."""
    short, long = lived.__wrapped__(WAITS, options, days), lived(WAITS, options)
    name, last = f"store-{WAITS}", MONDAY + (days - 1) * DAY
    begun, whole = rows_of(short, name, last), rows_of(long, name, last)
    later = [row.came_back_day and row.came_back_day > last for row in whole["waiting_shoppers"]]
    assert any(later)
    whole["waiting_shoppers"] = [
        replace(row, came_back_day=None) if after else row
        for row, after in zip(whole["waiting_shoppers"], later, strict=True)
    ]
    assert begun == whole


def test_a_scenario_can_be_run_twice() -> None:
    """The second run begins with nobody waiting."""
    scenario = world_store(SEED, WAITS, MONDAY, LONG, ON)
    first, second = (
        run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
        for _ in range(2)
    )
    assert first.hidden.waiting_shoppers
    assert (first.observed, first.hidden) == (second.observed, second.hidden)


# --- What is hidden and what is not ---


def test_the_hidden_table_says_the_day_the_variant_and_the_day_they_came_back() -> None:
    assert [field.name for field in fields(WaitingShopper)] == [
        *("run_id", "store_id", "event_id", "sequence", "at"),
        *("day", "visit_id", "variant_id", "came_back_day"),
    ]


def test_nothing_of_it_is_in_an_observed_row_an_export_or_a_feature(tmp_path: Path) -> None:
    scenario = world_store(SEED, WAITS, MONDAY, LONG, ALL)
    run_dir = run_to_disk(run_id="on", seed=SEED, scenarios=[scenario], root=tmp_path)
    rows = [replace(row, run_id="run-1") for row in read_hidden(run_dir).waiting_shoppers]
    assert rows and rows == list(lived(WAITS).hidden.waiting_shoppers)
    exported = export_run(run_dir, tmp_path / "export")

    # Neither the store's own files nor an export name the table, its people or the five numbers.
    drawn = asdict(patient_shoppers(SEED, f"store-{WAITS}"))
    own = {"visit_id", "came_back_day", "waiting_shoppers", "patient_shoppers", *drawn}
    ids = {row.visit_id for row in rows}
    comers = {r.event_id for r in read_hidden(run_dir).outcomes if r.event_id[11:16] != "visit"}
    assert comers
    given = [path for path in exported.rglob("*") if path.is_file()]
    for path in (*(run_dir / "observed").iterdir(), *given):
        assert "wait" not in path.name
        if path.suffix != ".parquet":
            text = path.read_text(encoding="utf-8")
            assert not [name for name in own if name in text], path
            continue
        table = pl.read_parquet(path)
        assert not own & set(table.columns), path
        for column in table.select(pl.col(pl.String)):
            assert not (ids | comers) & set(column), (path, column.name)
    for table, columns in EXPORTED.items():
        path = exported / "observed" / f"synthetic_observed_{table}.parquet"
        assert pl.read_parquet(path).columns == list(columns)
    assert not own & set(FEATURE_ALLOWLIST)


def test_a_sale_to_somebody_who_came_back_looks_like_any_other() -> None:
    result = lived(WAITS)
    sales = {row.event_id: row for row in result.observed.sales}
    back = {row.visit_id for row in result.hidden.waiting_shoppers if row.came_back_day}
    bought = [
        sales[row.sale_event_id]
        for row in result.hidden.outcomes
        if row.event_id[11:].partition("/")[2] in back and row.sale_event_id
    ]
    assert bought
    numbers = [row.sequence for row in result.observed.sales]
    assert len(set(numbers)) == len(numbers)
    for sale in bought:
        assert sale.event_id == f"obs-{sale.sequence:06d}"
        assert (sale.units, sale.discount_bps > 0) == (1, True)


# --- The command and those who read the run ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--patient-shoppers"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-patient-shoppers"


def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path) -> None:
    # --check-repeat makes the second one in a fresh Python.
    small = ["--seed", "42", "--stores", "8", "--days", "120", "--first-day", "2026-01-05"]
    arguments = [*small, "--patient-shoppers", "--check-repeat", "--out", str(tmp_path / "runs")]
    assert main(arguments) == 0
    (run_dir,) = (tmp_path / "runs").iterdir()
    rows = read_hidden(run_dir).waiting_shoppers
    assert read_manifest(run_dir)["tables"][f"hidden/{FILE}"] == len(rows) > 0
    measures = measure_run(run_dir)
    assert measures.hidden.requests_that_wait == len(rows)
    came = sum(row.came_back_day is not None for row in rows)
    assert measures.hidden.requests_that_came_back == came
    assert "| Went home to wait for a markdown |" in measures.to_markdown()


def test_the_policy_table_has_those_who_waited_in_lines_of_their_own(tmp_path: Path) -> None:
    run_dir = make_dataset(Settings(SEED, 8, 120, MONDAY, ON), "on", tmp_path)
    table = compare_policies([run_dir, run_dir], labels=["one", "other"])
    waited = read_hidden(run_dir).waiting_shoppers
    ones = [one for one, _ in table.currencies.values()]
    assert sum(money.waited_requests for money in ones) == len(waited) > 0
    back = [row for row in waited if row.came_back_day is not None]
    assert sum(money.waited_back_requests for money in ones) == len(back) > 0


def test_a_day_without_waiting_is_a_day_of_the_demand_source() -> None:
    """The five numbers and the queue are nowhere in the demand, which is made as before."""
    on, off = (world_store(SEED, WAITS, MONDAY, 30, options).demand for options in (ALL, ALL_BUT))
    store = world_store(SEED, WAITS, MONDAY, 1, ALL).store
    for day in business_days(store, MONDAY, 30):
        made = on.requests_for(day, {})
        assert isinstance(made, DayDemand)
        assert made == off.requests_for(day, {})
