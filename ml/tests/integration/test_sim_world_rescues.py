"""Owners who try to save a shop that runs out of money, with rescues (ml/docs/world/RESCUES.md).

Without it an owner whose shop loses money goes on as before until the landlord or the staff have
waited too long. With it each owner looks at the bank and the books every so often, and tries a few
things of a list of their own when it is bad. The world says who looks, when, what they try and what
that is. These tests hold the runtime to its part: the owner is told what the store's own records
say and nothing else, what they begin really happens, only the hidden layer says why, and with the
setting off nothing moves.
"""

import json
from collections import Counter
from collections.abc import Mapping
from dataclasses import asdict, fields, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import WrittenView, days_from, rows_of, small_office

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.interfaces import Evening
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.storage.parquet import read_hidden, run_fingerprint
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.finance import Posting
from jambo_ml.simulate.world.fixed_costs import COMES_FIRST, FixedCosts, bills
from jambo_ml.simulate.world.other_costs import OtherCosts
from jambo_ml.simulate.world.owner_types import owner_type
from jambo_ml.simulate.world.rescues import (
    Rescues,
    Trouble,
    look,
    looks_at_the_bank,
    rescues,
    weekly_cents,
    weeks_left,
)

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)

OFF = WorldOptions(fixed_costs=True)
ON = replace(OFF, rescues=True)
# Every setting that is wired, but not rescues. The audit's list can have it in it one day, so it is
# switched off here and not left to the list.
ALL_BUT = replace(EVERYTHING, fair_beliefs=True, rescues=False)
ALL = replace(ALL_BUT, rescues=True)

# 1,000 dollars of wages every Monday, less or more by chance. No rent, and no money of their own.
COSTS = FixedCosts(0, 1, 100_000, 7, 6, 0.0, 0.0, 0.0, 90)
RULE = Rescues(
    temper="early",
    look_every_days=10,
    short_weeks=4.0,
    bad_looks=3,
    at_once=1,
    waits_days=20,
    efforts=("freeze",),
    own_pay=0.5,
    loan_months=2.0,
    loan_payments=3,
    loan_interest=0.12,
    sale_bps=2500,
    sale_days=5,
    clears_after_days=15,
    clearing_bps=5000,
    narrows_by=0.3,
    season_cut=0.5,
    closes_on_purpose=False,
    closing_bps=4000,
    closing_days=28,
)


def source(index: int, options: WorldOptions = ALL, days: int = 1) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, days, options).source


def live(index: int, options: WorldOptions = ALL, days: int = 90, seed: int = SEED) -> RunResult:
    scenario = world_store(seed, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=seed, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=16)(live)

# With seed 42, all small shops whose owners are of the paranoid kind, so they act within weeks and
# mostly without need. The owner of store 316 holds three sales, clears old stock and narrows the
# range. The one of store 214 tries a light season too.
TRIES_A_LOT, BUYS_LESS = 316, 214


def tried(result: RunResult) -> list[tuple[date, str, str]]:
    """What the hidden layer says of this owner's efforts."""
    return [(row.day, row.effort, row.step) for row in result.hidden.rescue_steps]


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().rescues is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    assert not (run_dir / "hidden" / "synthetic_hidden_rescue_steps.parquet").exists()


def test_switched_off_nobody_draws_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked how this owner would save the shop")

    for name in ("rescues", "looks_at_the_bank", "weeks_left", "look"):
        monkeypatch.setattr(assembly_back_office, name, never)
    for options in (WorldOptions(), OFF, ALL_BUT):
        assert "rescues" not in source(0, options)["resolved"]
    live(0, ALL_BUT, 60)


def test_it_is_refused_without_rent_and_wages() -> None:
    with pytest.raises(ValueError, match="rescues is about .* It needs fixed_costs"):
        WorldOptions(rescues=True)
    with pytest.raises(ValueError, match="needs the bills"):
        small_office(MONDAY, rescues=True)


def test_without_an_owner_it_changes_nothing() -> None:
    nobody = replace(ALL_BUT, buying=False)
    on = replace(nobody, rescues=True)
    assert rows_of(live(0, on, 60), "store-0") == rows_of(live(0, nobody, 60), "store-0")
    assert source(0, on)["resolved"] == source(0, nobody)["resolved"]


# --- Written down ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_manifest_has_the_draw_and_the_first_day_is_as_it_was(options: WorldOptions) -> None:
    for index in range(16):
        says = dict(source(index, options)["resolved"])
        name = f"store-{index}"
        # With owner_types a careful owner is more often an early one.
        owner = owner_type(SEED, name) if options.owner_types else None
        drawn = rescues(SEED, name, owner)
        written = says.pop("rescues")
        assert written.keys() == {field.name for field in fields(Rescues)}
        assert written["efforts"] == list(drawn.efforts)
        for number, value in asdict(drawn).items():
            assert written[number] in (value, None) or number == "efforts"
        # What an owner never tries has no number that means something.
        assert (written["loan_months"] is None) == ("loan" not in drawn.efforts)
        assert (written["season_cut"] is None) == ("light season" not in drawn.efforts)
        assert (written["closing_days"] is None) == (not drawn.closes_on_purpose)
        assert says == source(index, replace(options, rescues=False))["resolved"]
    json.dumps(source(0, options))


# --- What the owner sees, by hand ---


def by_hand(
    monkeypatch: pytest.MonkeyPatch, rule: Rescues, days: int, **changes: object
) -> tuple[list[tuple[date, float, int]], dict[date, Evening]]:
    """A store that has 50 of its one shoe and sells none of it, so that it only pays.

    Answers with what its owner saw at each look, and with every evening.
    """
    monkeypatch.setattr(assembly_back_office, "rescues", lambda *_: rule)
    seen = []

    def looking(
        rule: Rescues, was: Trouble, day: date, *, weeks: float, left_cents: int
    ) -> tuple[Trouble, tuple[str, ...]]:
        seen.append((day, weeks, left_cents))
        return look(rule, was, day, weeks=weeks, left_cents=left_cents)

    monkeypatch.setattr(assembly_back_office, "look", looking)
    settings = {"fixed_costs": COSTS, "opening_cash": 650_000, **changes}
    office, row = small_office(MONDAY, store=business(SEED, 1), rescues=True, **settings)
    evenings = {}
    for day in days_from(MONDAY, days):
        view = WrittenView({row.variant_id: 50})
        office.morning(day, view)
        evenings[day.day] = office.evening(day, view)
    return seen, evenings


def steps_of(evenings: Mapping[date, Evening]) -> list[tuple[int, str, str]]:
    """What the owner began and stopped, by the number of the day."""
    return [((day - MONDAY).days, *step) for day, e in evenings.items() for step in e.rescue_steps]


def wages(first: int, last: int) -> int:
    """All wages that fell due on these days of the run, both ends included."""
    days = [MONDAY + n * DAY for n in range(first, last + 1)]
    return sum(b.cents for d in days for b in bills(SEED, business(SEED, 1), COSTS, d))


NEVER_BAD = replace(RULE, short_weeks=0.0, bad_looks=None)


def test_the_owner_sees_the_bank_and_the_books_since_their_own_last_look(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen, evenings = by_hand(monkeypatch, NEVER_BAD, 31)
    a_week = weekly_cents(COSTS)
    assert seen == [
        (MONDAY + 10 * DAY, (650_000 - wages(0, 10)) / a_week, -wages(0, 10)),
        (MONDAY + 20 * DAY, (650_000 - wages(0, 20)) / a_week, -wages(11, 20)),
        (MONDAY + 30 * DAY, (650_000 - wages(0, 30)) / a_week, -wages(21, 30)),
    ]
    assert steps_of(evenings) == []


def test_a_bill_whose_day_has_come_is_off_what_the_owner_has(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Two paydays are paid and the third is not, so its bill waits beside what is in the bank.
    cash = wages(0, 7) + 5000
    seen, evenings = by_hand(monkeypatch, NEVER_BAD, 21, opening_cash=cash)
    assert evenings[MONDAY + 20 * DAY].cash_cents == 5000
    assert seen[1][1] == (5000 - wages(14, 20)) / weekly_cents(COSTS) < 0


def test_the_owner_with_other_costs_has_the_loan_in_a_usual_week(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    others = OtherCosts(0, 0, 40_000, 20, 1, 0, 1)  # one payment is left, on the 20th
    seen, _ = by_hand(monkeypatch, NEVER_BAD, 21, other_costs=others)
    assert seen[0][1] == (650_000 - wages(0, 10)) / weekly_cents(COSTS, 40_000)
    # Ten days later it is paid back.
    assert seen[1][1] == (650_000 - 40_000 - wages(0, 20)) / weekly_cents(COSTS)


def test_what_the_owner_begins_and_stops_is_told_that_evening(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Bad from the third look on, and the money comes back later: from day 50 on nothing is owed.
    rule = replace(RULE, short_weeks=0.0, efforts=("freeze", "clear"))
    short = replace(COSTS, wages_cents=100_000)
    owed = assembly_back_office.bills

    def until_then(seed: int, store: object, costs: FixedCosts, day: date) -> tuple[Posting, ...]:
        return owed(seed, store, short, day) if day < MONDAY + 51 * DAY else ()

    monkeypatch.setattr(assembly_back_office, "bills", until_then)
    _, evenings = by_hand(monkeypatch, rule, 81, opening_cash=10_000_000)
    # Three bad looks, then one effort, and the next one after 20 days. Two good looks end both.
    assert steps_of(evenings) == [
        (30, "freeze", "begins"),
        (50, "clear", "begins"),
        (70, "clear", "ends"),
        (70, "freeze", "ends"),
    ]


# --- In whole stores ---


def owed_and_late(result: RunResult, day: date) -> tuple[int, int]:
    """What had fallen due of rent, wages and the like by an evening, and all that was late then."""
    postings = [row for row in result.observed.postings if row.day <= day]
    left = Counter()
    for row in postings:
        if row.kind in ("invoice", "payment", "credit"):
            left[row.reference] += row.cents if row.kind == "invoice" else -row.cents
    bills_of = [row for row in postings if row.kind == "invoice"]
    owed = sum(row.cents for row in bills_of if row.reference.startswith(COMES_FIRST))
    return owed, sum(left[row.reference] for row in bills_of if row.due_day <= day)


def earned_until(result: RunResult, day: date) -> int:
    """Sales less refunds, and less what the goods had cost, by what was in the books by then."""
    cost = {row.variant_id: row.cost_cents for row in result.observed.catalog}
    sold = {row.event_id: cost[row.variant_id] for row in result.observed.sales}
    back = {row.sale_id: cost[row.variant_id] * row.restocked for row in result.observed.returns}
    earned = 0
    for row in result.observed.postings:
        if row.day <= day and row.kind == "sale":
            earned += row.cents - sold[row.reference]
        elif row.day <= day and row.kind == "refund":
            earned -= row.cents - back[row.reference]
    return earned


@pytest.mark.parametrize("index", [TRIES_A_LOT, BUYS_LESS])
def test_an_owner_acts_on_what_the_stores_own_tables_say(index: int) -> None:
    """The looks, worked out again from the tables a store can show, give the same efforts."""
    result, rule = lived(index, ON, 120), rescues(SEED, f"store-{index}")
    costs = FixedCosts(**source(index, ON)["resolved"]["fixed_costs"])
    cash = {row.day: row.cash_cents for row in result.observed.cash}
    trouble, steps, before = Trouble(), [], 0
    for day in cash:
        if not looks_at_the_bank(rule, MONDAY, day):
            continue
        owed, late = owed_and_late(result, day)
        left = earned_until(result, day) - owed
        weeks = weeks_left(cash_cents=cash[day], late_cents=late, a_week_cents=weekly_cents(costs))
        now, begins = look(rule, trouble, day, weeks=weeks, left_cents=left - before)
        steps += [(day, effort, "begins") for effort in begins]
        steps += [(day, effort, "ends") for effort in sorted(trouble.on - now.on)]
        trouble, before = now, left
    assert steps == tried(result)
    assert len([step for _, _, step in steps if step == "begins"]) >= 3
    assert "ends" in [step for _, _, step in steps]


def test_one_scenario_run_twice_is_the_same_both_times() -> None:
    scenario = world_store(SEED, TRIES_A_LOT, MONDAY, 90, ALL)
    one, two = (
        run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
        for _ in range(2)
    )
    assert len(tried(one)) >= 5
    assert one == two


@pytest.fixture(scope="module")
def run_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Four stores with rescues. The owner of store 1 tries three things within the 120 days."""
    settings = Settings(SEED, 4, 120, MONDAY, ON)
    return make_dataset(settings, "tries", tmp_path_factory.mktemp("runs"))


def test_nothing_the_store_can_show_says_what_the_owner_thinks(
    run_dir: Path, tmp_path: Path
) -> None:
    names = {field.name for kind in (Rescues, Trouble) for field in fields(kind)}
    names -= {"on", "closes"}  # in many words, and in when a shop closes for the night
    columns = {column for table in EXPORTED.values() for column in table} | set(FEATURE_ALLOWLIST)
    assert not columns & (names | {"effort", "step"})
    assert read_hidden(run_dir).rescue_steps
    assert "short_weeks" in (run_dir / "manifest.json").read_text(encoding="utf-8")
    observed = [file for file in (run_dir / "observed").rglob("*") if file.is_file()]
    exported = [f for f in export_run(run_dir, tmp_path / "export").rglob("*") if f.is_file()]
    said = {*names, "rescue", "trouble", "paranoid", "when they must", "on purpose"}
    for file in [*observed, *exported]:
        content = file.read_bytes()
        for name in said:
            assert name.encode() not in content, (file.name, name)


# --- The command ---


def test_the_command_takes_it_and_names_the_run_after_it(
    capsys: pytest.CaptureFixture[str],
) -> None:
    small = ["--seed", "42", "--stores", "3", "--days", "100", "--first-day", "2026-01-05"]
    on = parse([*small, "--fixed-costs", "--rescues"])
    assert on.settings.options == ON
    assert on.run_id == default_run_id(on.settings)
    assert "rescues" in on.run_id
    with pytest.raises(SystemExit):
        parse([*small, "--rescues"])
    assert "It needs fixed_costs" in capsys.readouterr().err
