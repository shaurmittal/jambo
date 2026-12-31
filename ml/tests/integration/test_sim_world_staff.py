"""Staff as people with only so much capacity, in whole stores (ml/docs/realism-rebuild/, WP-05).

Six settings, each with a paper in ml/docs/world/: staff_roster, busy_floor, able_staff,
stretched_mistakes, boxes_wait and owner_evenings. The world has the rules (world/people.py and the
five after it) with tests of their own, and tests/core/test_sim_staff.py holds the runtime to its
part with staff written by hand. Here whole stores live with them: everything still adds up, each
setting moves what it is about and the opposite case does not, what the owner goes by is what an
owner can see, nothing hidden is in anything a store can show, and with all of it off nothing moves.
"""

import json
from collections import Counter
from dataclasses import asdict, fields, replace
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path
from statistics import mean

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import rows_of
from test_sim_world_wrong_boxes import the_money_adds_up

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.assembly_evenings import shoe_of
from jambo_ml.simulate.assembly_staff import WorldStaff
from jambo_ml.simulate.audit import dice
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.clock import BusinessDay, business_days, local_day
from jambo_ml.simulate.core.interfaces import Evening, FloorDay, StoreScenario, Visible
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies, table_markdown
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, make_dataset
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import NOBODY_FREE, NOT_WON
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import (
    read_hidden,
    read_observed,
    run_fingerprint,
    run_to_disk,
    write_run,
)
from jambo_ml.simulate.world.people import OWNER, owner_away

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
SIX = (
    "staff_roster",
    "busy_floor",
    "able_staff",
    "stretched_mistakes",
    "boxes_wait",
    "owner_evenings",
)
NONE = replace(EVERYTHING, **dict.fromkeys(SIX, False))
ALL = replace(NONE, **dict.fromkeys(SIX, True))
# The hidden table of each. The observed shifts are staff_roster's.
TABLES = {
    "staff_roster": ("employees",),
    "busy_floor": ("not_served", "helped"),
    "able_staff": (),
    "stretched_mistakes": (),
    "boxes_wait": ("waiting_boxes",),
    "owner_evenings": ("owner_evenings",),
}
LONG, SHORT = 100, 45
# Three shops of seed 42: one with little to do, one with few hours for all who come, and one with
# many shoes.
SMALL, TIGHT, LARGE = 0, 2, 3


def with_first(count: int) -> WorldOptions:
    return replace(NONE, **dict.fromkeys(SIX[:count], True))


@lru_cache(maxsize=24)
def lived(
    options: WorldOptions, place: int = LARGE, days: int = LONG
) -> tuple[StoreScenario, RunResult]:
    return run(world_store(SEED, place, MONDAY, days, options))


def run(scenario: StoreScenario) -> tuple[StoreScenario, RunResult]:
    result = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    return scenario, result


# --- Everything still adds up ---


@pytest.mark.parametrize("place", [SMALL, LARGE])
def test_it_adds_up_and_a_shorter_run_is_the_start_of_a_longer_one(place: int) -> None:
    scenario, result = lived(ALL, place)
    assert reconcile(result.observed, result.hidden) == ()
    the_money_adds_up(result, scenario.source["resolved"]["opening_cash_cents"])
    hidden = result.hidden
    assert all(getattr(hidden, name) for names in TABLES.values() for name in names)
    assert result.observed.shifts
    one, two = (run(world_store(SEED, place, MONDAY, SHORT, ALL))[1] for _ in range(2))
    assert one == two
    name, last = scenario.store.store_id, MONDAY + (SHORT - 1) * DAY
    rows = [rows_of(short_or_long, name, last) for short_or_long in (one, result)]
    end = max(row.closes_at for row in scenario_days(scenario, last))
    for part in rows:
        # A run can only say who came back, and when a box was opened, while it lasted.
        part["waiting_shoppers"] = [
            replace(row, came_back_day=None) for row in part["waiting_shoppers"]
        ]
        part["waiting_boxes"] = [
            replace(row, on_shelf_at=at if (at := row.on_shelf_at) and at <= end else None)
            for row in part["waiting_boxes"]
        ]
    for table in rows[0]:
        assert rows[0][table] == rows[1][table], table


def scenario_days(scenario: StoreScenario, last: date) -> list[BusinessDay]:
    return list(business_days(scenario.store, MONDAY, (last - MONDAY).days + 1))


@pytest.mark.parametrize("count", range(7))
def test_each_setting_brings_its_own_tables_and_no_other(count: int) -> None:
    _, result = lived(with_first(count), SMALL, SHORT)
    assert reconcile(result.observed, result.hidden) == ()
    for number, name in enumerate(SIX):
        for table in TABLES[name]:
            assert bool(getattr(result.hidden, table)) is (number < count), table
    assert bool(result.observed.shifts) is (count > 0)


@pytest.mark.parametrize(
    ("mine", "other"), [("busy_floor", "floor_staff"), ("owner_evenings", "owner_time")]
)
def test_two_rules_for_one_thing_are_not_on_together(mine: str, other: str) -> None:
    with pytest.raises(ValueError, match=f"{mine} and {other} are two rules"):
        replace(ALL, **{other: True})


def test_a_run_with_all_of_it_survives_the_disk(tmp_path: Path) -> None:
    scenario, result = lived(ALL, SMALL, SHORT)
    streamed = run_to_disk(
        run_id="run-1", seed=SEED, scenarios=[scenario], root=tmp_path / "a", code_revision="test"
    )
    assert read_hidden(streamed) == result.hidden
    assert read_observed(streamed) == result.observed
    assert run_fingerprint(streamed) == run_fingerprint(write_run(result, tmp_path / "b"))


def test_a_small_world_without_any_is_the_one_it_was(tmp_path: Path) -> None:
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD


def test_no_two_stores_and_no_two_effects_share_their_dice() -> None:
    made = dice.dice_of_stores(SEED, 2, SHORT, MONDAY, ALL)
    assert dice.shared_by_stores(made, SEED) == {}
    assert dice.used_in_two_places(made) == {}
    for stream in ("people", "busy-floor", "able-staff", "stretched", "boxes-wait"):
        assert any(name.startswith(f"{stream}-v1/") for names in made for name in names), stream


# --- 1 and 2: people, and a floor that can be full ---


def test_the_people_alone_change_nothing_but_who_was_there() -> None:
    _, without = lived(NONE)
    _, people = lived(with_first(1))
    for old, new in ((without.observed, people.observed), (without.hidden, people.hidden)):
        for field in fields(old):
            if field.name not in ("shifts", "employees"):
                rows = [[plain(row) for row in getattr(log, field.name)] for log in (old, new)]
                assert rows[0] == rows[1], field.name


def plain(row: object) -> dict[str, object]:
    """A row without the numbers that count all rows of a store, which the shifts move along."""
    return {
        name: value
        for name, value in asdict(row).items()
        if name != "sequence"
        and not (isinstance(value, str) and value.startswith(("obs-", "hid-")))
    }


def test_the_shifts_are_the_hours_the_wages_pay_for() -> None:
    scenario, result = lived(with_first(1))
    team = scenario.crew.team
    hours = sum(
        (row.ends_at - row.starts_at).total_seconds() / 3600
        for row in result.observed.shifts
        if row.person_id != OWNER
    )
    # Some are sick, and a place can be empty for a while. Nobody is paid for more.
    assert 0.6 * team.hours < hours / LONG * 7 < 1.1 * team.hours


def test_whom_nobody_helped_is_on_no_till_and_no_list() -> None:
    _, result = lived(ALL)
    gone = {row.event_id for row in result.hidden.not_served}
    assert {row.why for row in result.hidden.not_served} == {NOBODY_FREE, NOT_WON}
    assert not gone & {row.event_id for row in result.hidden.outcomes}
    came = {row.day: row.visits for row in result.hidden.traffic}
    zone = lived(ALL)[0].store.timezone
    met = Counter(
        local_day(row.at, zone)
        for row in (*result.hidden.helped, *result.hidden.not_served)
        if not row.event_id.endswith(("/2", "/exchange"))
    )
    # Whoever was helped or left alone had come in. The others only looked.
    assert all(count <= came[day] for day, count in met.items())


def left_alone(scenario: StoreScenario) -> int:
    _, result = run(scenario)
    return sum(row.why == NOBODY_FREE for row in result.hidden.not_served)


def test_one_more_person_all_day_loses_fewer() -> None:
    scenario = world_store(SEED, TIGHT, MONDAY, SHORT, with_first(2))
    hours = scenario.store.close_hour - scenario.store.open_hour
    days = [MONDAY + n * DAY for n in range(SHORT)]
    more = replace(scenario.crew, extra=dict.fromkeys(days, ((0, hours),)))
    before = left_alone(scenario)
    assert before > 20
    assert left_alone(replace(scenario, crew=more)) < 0.8 * before


# --- 3 and 4: ability and mistakes ---


def test_a_team_that_sells_better_sells_more() -> None:
    def sold(starts_at: float) -> int:
        scenario = world_store(SEED, LARGE, MONDAY, SHORT, with_first(3))
        able = replace(scenario.crew.able, spread=0.0, starts_at=starts_at, half_learned_days=9999)
        new = tuple(replace(one, begins=MONDAY) for one in scenario.crew.everybody)
        staff = replace(scenario.crew, able=able, everybody=new)
        return len(run(replace(scenario, crew=staff))[1].observed.sales)

    assert sold(0.4) < 0.9 * sold(1.0)


def test_a_mistake_is_likelier_in_a_full_hour_and_as_likely_as_before_on_average(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    said: list[tuple[int, float]] = []
    day_of = WorldStaff.day

    def watched(staff: WorldStaff, *given: object, **more: object) -> FloorDay:
        today = day_of(staff, *given, **more)
        hours = Counter(local_hour(name, today) for name in today.served)
        said.extend(
            (hours[local_hour(name, today)], one.mistakes) for name, one in today.served.items()
        )
        return today

    def local_hour(name: str, today: FloorDay) -> int:
        return at[name].hour

    at: dict[str, datetime] = {}
    scenario = world_store(SEED, TIGHT, MONDAY, LONG, ALL)
    _, result = run(scenario)
    at |= {row.event_id: row.at for row in (*result.hidden.helped, *result.hidden.not_served)}
    monkeypatch.setattr(WorldStaff, "day", watched)
    run(scenario)
    middle = sorted(count for count, _ in said)[len(said) // 2]
    full = mean(times for count, times in said if count > middle)
    empty = mean(times for count, times in said if count <= middle)
    assert full > 1.1 * empty
    assert 0.7 < mean(times for _, times in said) < 1.4


# --- 5: boxes ---


def test_a_box_that_waits_is_not_sold_and_not_ordered_again(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """What the owner takes for unopened every evening is what stands there unopened."""
    kept: dict[date, set[str]] = {}
    evening = WorldBackOffice.evening

    def watched(office: WorldBackOffice, day: BusinessDay, visible: Visible) -> Evening:
        said = evening(office, day, visible)
        kept[day.day] = set(office._unopened)
        for name, _ in office._unopened.values():
            assert office._on_order(name) > office.book.on_order(name)
        return said

    monkeypatch.setattr(WorldBackOffice, "evening", watched)
    later = next(
        scenario
        for place in range(8)
        if (scenario := world_store(SEED, place, MONDAY, LONG, ALL)).crew.books_boxes
        == "when unpacked"
    )
    _, result = run(later)
    zone = later.store.timezone
    waited = 0
    for day, boxes in kept.items():
        there = {
            row.event_id
            for row in result.hidden.waiting_boxes
            if local_day(row.at, zone) <= day
            and (row.on_shelf_at is None or local_day(row.on_shelf_at, zone) > day)
        }
        assert boxes == there, day
        waited += len(there)
    assert waited


def test_a_box_booked_at_the_door_is_on_the_record_before_it_is_for_sale() -> None:
    scenario = next(
        one
        for place in range(8)
        if (one := world_store(SEED, place, MONDAY, LONG, ALL)).crew.books_boxes == "at the door"
    )
    _, result = run(scenario)
    assert not scenario.back_office.typed_in_later
    booked = {row.delivery_id: row.at for row in result.observed.receipts}
    rows = [row for row in result.hidden.waiting_boxes if row.on_shelf_at is not None]
    assert rows and all(row.booked_at_the_door for row in rows)
    assert all(booked[row.event_id] <= row.on_shelf_at for row in rows if row.event_id in booked)


# --- 6: the owner's evening ---


def test_an_owner_does_not_look_at_everything_every_evening() -> None:
    scenario, result = lived(ALL)
    shoes = {shoe_of(row.variant_id) for row in scenario.variants}
    rows = result.hidden.owner_evenings
    assert len(rows) == LONG
    assert max(row.shoes_seen for row in rows) < len(shoes) / 2
    assert all(row.minutes_used <= row.minutes + 1e-6 for row in rows)
    assert any(row.shoes_seen < row.shoes_due for row in rows)
    # Longer days in the shop leave shorter evenings.
    assert len({row.minutes for row in rows}) > 5


def test_nothing_that_needs_the_owner_happens_while_they_are_away() -> None:
    scenario, result = lived(ALL, SMALL)
    name = scenario.store.store_id
    away = {MONDAY + n * DAY for n in range(LONG) if owner_away(SEED, name, MONDAY + n * DAY)}
    rows = {row.day: row for row in result.hidden.owner_evenings}
    assert away == {day for day, row in rows.items() if row.away}
    assert away
    assert all(rows[day].minutes == rows[day].shoes_seen == 0 for day in away)
    goods = [
        row
        for row in result.observed.postings
        if row.kind == "payment" and "/receipt/" in row.reference
    ]
    assert goods and not {row.day for row in goods} & away


def test_bills_are_late_for_want_of_time_and_all_are_paid_on_the_day_without_it() -> None:
    def on_the_day(options: WorldOptions) -> float:
        _, result = lived(options)
        due = {
            row.reference: row.due_day
            for row in result.observed.postings
            if row.kind == "invoice" and "/receipt/" in row.reference
        }
        paid = [
            row.day == due[row.reference]
            for row in result.observed.postings
            if row.kind == "payment" and row.reference in due
        ]
        return mean(paid)

    assert on_the_day(ALL) < on_the_day(with_first(5))


# --- Fewer hours ---


def test_fewer_hours_lose_shoppers_where_they_were_tight_and_none_where_nobody_came(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def sold(count: int, place: int, *, least: bool) -> int:
        with monkeypatch.context() as patch:
            if least:
                patch.setattr(assembly_back_office, "looks_tonight", lambda *_: True)
                patch.setattr(
                    assembly_back_office, "hours_from_now_on", lambda rule, *_: rule.least_bps
                )
            _, result = run(world_store(SEED, place, MONDAY, SHORT, with_first(count)))
        return len(result.observed.sales)

    assert sold(2, TIGHT, least=True) < 0.95 * sold(2, TIGHT, least=False)
    assert sold(2, SMALL, least=True) == pytest.approx(sold(2, SMALL, least=False), rel=0.03)
    # With a floor that is never full, only the wages change.
    assert sold(1, TIGHT, least=True) == sold(1, TIGHT, least=False)


def test_the_policy_table_counts_who_left_because_nobody_was_free(tmp_path: Path) -> None:
    run_dir = make_dataset(Settings(SEED, 3, 30, MONDAY, ALL), "one", tmp_path)
    table = compare_policies([run_dir, run_dir], labels=["one", "other"])
    ones = [one for one, _ in table.currencies.values()]
    why = Counter(row.why for row in read_hidden(run_dir).not_served)
    assert why[NOT_WON] > 0
    # They wanted something, so they are among the requests. Whom nobody won over is not.
    assert sum(money.nobody_free_requests for money in ones) == why[NOBODY_FREE] > 0
    for money in ones:
        assert money.nobody_free_requests <= money.lost_requests < money.requests
        assert money.nobody_free_cents <= money.lost_sales_cents
        assert (money.nobody_free_cents > 0) is (money.nobody_free_requests > 0)
    assert "| Left because nobody was free |" in table_markdown(table)
    off = make_dataset(Settings(SEED, 1, 30, MONDAY, NONE), "off", tmp_path)
    (money, _), *_ = compare_policies([off, off], labels=["one", "other"]).currencies.values()
    assert money.nobody_free_requests is None


# --- What stays hidden ---

SECRET = {"ability", "why", "waited_minutes", "rush", "offered", "on_shelf_at", "minutes_used"}


def test_nothing_a_store_can_show_tells_of_the_hidden_part(tmp_path: Path) -> None:
    run_dir = make_dataset(Settings(SEED, 1, LONG, MONDAY, ALL), "one", tmp_path)
    secret_ids = {row.event_id for row in read_hidden(run_dir).not_served}
    assert secret_ids
    exported = export_run(run_dir, tmp_path / "export")
    files = [p for top in (run_dir / "observed", exported) for p in top.rglob("*") if p.is_file()]
    assert files
    for path in files:
        assert not any(table in path.name for names in TABLES.values() for table in names), path
        if path.suffix != ".parquet":
            text = path.read_text(encoding="utf-8")
            assert not [name for name in (*SIX, *SECRET - {"why"}) if name in text], path
            continue
        table = pl.read_parquet(path)
        assert not SECRET & set(table.columns), path
        for column in table.select(pl.col(pl.String)).columns:
            assert not secret_ids & set(table[column].to_list()), (path, column)
    # The shifts are the shop's own. Nobody has decided yet that they leave it.
    assert list((run_dir / "observed").rglob("*shifts*"))
    assert not list(exported.rglob("*shifts*"))
    assert not [name for name in FEATURE_ALLOWLIST if any(word in name for word in SECRET)]
    manifest = json.loads((run_dir / "manifest.json").read_text("utf-8"))
    (store,) = manifest["scenario"]["stores"]
    assert all(store["source"]["options"][name] for name in SIX)
