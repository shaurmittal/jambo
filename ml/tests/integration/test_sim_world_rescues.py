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
from collections.abc import Collection, Mapping
from dataclasses import asdict, dataclass, field, fields, replace
from datetime import date, timedelta
from functools import lru_cache
from math import ceil
from pathlib import Path

import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import WrittenView, days_from, rows_of, small_office

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.interfaces import Evening
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, make_dataset, parse
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, run_fingerprint, write_run
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.buying import Line, Plan
from jambo_ml.simulate.world.catalog import Variant
from jambo_ml.simulate.world.core_styles import CoreRule, SeasonBuy, is_refilled
from jambo_ml.simulate.world.finance import Posting
from jambo_ml.simulate.world.fixed_costs import COMES_FIRST, FixedCosts, bills
from jambo_ml.simulate.world.markdown_steps import Tagged
from jambo_ml.simulate.world.other_costs import OtherCosts
from jambo_ml.simulate.world.owner_types import owner_type
from jambo_ml.simulate.world.range_drops import RangeItem
from jambo_ml.simulate.world.rescues import (
    Rescues,
    Trouble,
    cleared,
    loan,
    look,
    looks_at_the_bank,
    narrowed,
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
# The bank lends to the owner of store 16 on day 9.
BORROWER = 16
# And with seed 23 the bank says no to the owner of store 208, a light season does not help, and
# they close on purpose on day 70, in a world with these settings and no other.
GIVES_UP_SEED, GAVE_UP, LAST_DAY = 23, 208, MONDAY + 70 * DAY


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


# With seed 42 the owner of store 0 begins nothing in 150 days, with every setting on. The one of
# store 5 begins "own pay" on day 120 and nothing else, and that effort waits for owner_pay.
CALM, ONLY_OWN_PAY = 0, 5


@pytest.mark.parametrize("index", [CALM, ONLY_OWN_PAY])
def test_an_owner_who_begins_nothing_that_is_wired_has_the_shop_they_would_have_without_it(
    index: int,
) -> None:
    """The setting moves a shop only through what its owner does, never by being switched on."""
    on, off = live(index, ALL, 150), live(index, ALL_BUT, 150)
    with_it, without = rows_of(on, f"store-{index}"), rows_of(off, f"store-{index}")
    begun = {effort for _, effort, _ in tried(on)}
    assert begun == (set() if index == CALM else {"own pay"})
    assert with_it.keys() == without.keys()
    assert {name for name in with_it if with_it[name] != without[name]} == (
        set() if index == CALM else {"rescue_steps"}
    )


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
        rule: Rescues,
        was: Trouble,
        day: date,
        *,
        weeks: float,
        left_cents: int,
        cannot: Collection[str] = (),
    ) -> tuple[Trouble, tuple[str, ...]]:
        seen.append((day, weeks, left_cents))
        return look(rule, was, day, weeks=weeks, left_cents=left_cents, cannot=cannot)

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


# --- What would do nothing tonight is passed over ---

# Bad at the third look, on day 30, and the money is not short.
LOSES = replace(RULE, short_weeks=0.0)


def test_an_effort_that_is_not_wired_yet_is_passed_over(monkeypatch: pytest.MonkeyPatch) -> None:
    # own pay waits for owner_pay, and nobody is asked for time or written to yet. An owner who
    # began one of them would lose weeks on something that does nothing.
    rule = replace(LOSES, efforts=("own pay", "ask for time", "win back", "freeze"))
    _, evenings = by_hand(monkeypatch, rule, 41, opening_cash=10_000_000)
    assert steps_of(evenings) == [(30, "freeze", "begins")]


def test_a_smaller_range_that_would_drop_nothing_is_passed_over(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # One shoe is the whole range, and the last few always stay.
    rule = replace(LOSES, efforts=("narrow", "freeze"))
    _, evenings = by_hand(monkeypatch, rule, 41, opening_cash=10_000_000)
    assert steps_of(evenings) == [(30, "freeze", "begins")]


@pytest.mark.parametrize(("effort", "needs"), [("clear", "markdowns"), ("sale", "campaigns")])
def test_what_a_run_has_no_way_to_do_is_passed_over(
    monkeypatch: pytest.MonkeyPatch, effort: str, needs: str
) -> None:
    rule = replace(LOSES, efforts=(effort, "freeze"))
    ways = {"markdowns": True, "campaigns": True, "opening_cash": 10_000_000}
    _, evenings = by_hand(monkeypatch, rule, 41, **ways)
    assert steps_of(evenings)[0] == (30, effort, "begins")
    _, evenings = by_hand(monkeypatch, rule, 41, **ways | {needs: False})
    assert steps_of(evenings) == [(30, "freeze", "begins")]


# --- A loan, by hand ---

# The first look is bad enough, and a loan is all this owner thinks of. Day 10 is January 15.
BORROWS = replace(RULE, bad_looks=1, efforts=("loan",))
A_MONTH_CENTS = 100_000 * 365 / 12 / 7


def from_the_bank(evenings: Mapping[date, Evening]) -> list[tuple[date, str, str, int]]:
    """Every line of the books about a bank."""
    return [
        (day, line.kind, line.reference, line.cents)
        for day, evening in evenings.items()
        for line in evening.postings
        if line.reference.startswith("bank/")
    ]


def test_a_loan_comes_in_tonight_and_is_paid_back_every_month(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(assembly_back_office, "bank_says_yes", lambda *_, **__: True)
    seen, evenings = by_hand(monkeypatch, BORROWS, 140, opening_cash=10_000_000)
    lent, a_month = loan(BORROWS, A_MONTH_CENTS)
    paid = [date(2026, month, 15) for month in (2, 3, 4)]
    assert from_the_bank(evenings) == [
        (date(2026, 1, 15), "loan", "bank/new-loan/2026-01-15", lent),
        *(
            (day, kind, f"bank/new-loan/{day}", a_month)
            for day in paid
            for kind in ("invoice", "payment")
        ),
    ]
    # It is money in the bank, and no sale: the books that the owner reads do not call it earned.
    assert not [line for e in evenings.values() for line in e.postings if line.kind == "sale"]
    assert seen[1][2] == -wages(11, 20)
    assert seen[1][1] == pytest.approx(
        (10_000_000 + lent - wages(0, 20)) / weekly_cents(COSTS, a_month)
    )
    # The bills of the bank are owed like rent, and gone from the usual week with the last of them.
    assert seen[3][2] == -wages(31, 40)
    assert seen[4][2] == -wages(41, 50) - a_month
    left = 10_000_000 + lent - 3 * a_month - wages(0, 100)
    assert seen[9][1] == pytest.approx(left / weekly_cents(COSTS))


def test_a_loan_of_the_last_days_of_a_month_is_paid_on_a_day_that_every_month_has(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(assembly_back_office, "bank_says_yes", lambda *_, **__: True)
    rule = replace(BORROWS, look_every_days=26)  # January 31
    _, evenings = by_hand(monkeypatch, rule, 120)
    bills = [day for day, kind, *_ in from_the_bank(evenings) if kind == "invoice"]
    assert bills == [date(2026, 2, 28), date(2026, 3, 28), date(2026, 4, 28)]


def test_what_is_late_is_paid_with_the_loan_the_same_evening(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Or a landlord who has waited too long would close a shop that has the money for the rent."""
    asked = []

    def says_yes(*about: object, late: bool) -> bool:
        asked.append((*about, late))
        return True

    monkeypatch.setattr(assembly_back_office, "bank_says_yes", says_yes)
    # The wages of day 7 are not paid, and on day 10 the staff have waited for the three days that
    # they do.
    costs = replace(COSTS, patience_days=3)
    cash = wages(0, 0) + 500
    _, evenings = by_hand(monkeypatch, BORROWS, 12, opening_cash=cash, fixed_costs=costs)
    lent, _ = loan(BORROWS, A_MONTH_CENTS)
    evening = evenings[MONDAY + 10 * DAY]
    assert asked == [(SEED, "store-1", MONDAY + 10 * DAY, True)]
    assert (evening.cash_cents, evening.payable_cents) == (500 + lent - wages(7, 7), 0)
    assert not evening.closes_for_good


def test_a_bank_that_says_no_leaves_no_line(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(assembly_back_office, "bank_says_yes", lambda *_, **__: False)
    _, evenings = by_hand(monkeypatch, BORROWS, 60)
    assert steps_of(evenings) == [(10, "loan", "begins")]
    assert from_the_bank(evenings) == []


# --- A sale and the end on purpose, by hand ---


@dataclass
class Lived:
    """What became of a shop with one shoe, by the number of the day."""

    off: dict[int, int] = field(default_factory=dict)  # what was off the shoe, when anything was
    steps: list[tuple[int, str, str]] = field(default_factory=list)
    closed: int | None = None


def lives(monkeypatch: pytest.MonkeyPatch, rule: Rescues, days: int, **changes: object) -> Lived:
    """The same shop with offers, but for those the owner thinks of on any other day."""
    monkeypatch.setattr(assembly_back_office, "campaign", lambda *_, **__: None)
    monkeypatch.setattr(assembly_back_office, "rescues", lambda *_: rule)
    settings = {"fixed_costs": COSTS, "campaigns": True, **changes}
    office, row = small_office(MONDAY, store=business(SEED, 1), rescues=True, **settings)
    found = Lived()
    for number, day in enumerate(days_from(MONDAY, days)):
        view = WrittenView({row.variant_id: 50})
        if off := office.morning(day, view).discount_bps:
            found.off[number] = off[row.variant_id]
        evening = office.evening(day, view)
        found.steps += [(number, *step) for step in evening.rescue_steps]
        if evening.closes_for_good:
            found.closed = number
            break
    return found


def test_a_sale_on_everything_begins_the_next_morning_and_ends_by_itself(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rule = replace(RULE, bad_looks=1, efforts=("sale",), waits_days=100)
    found = lives(monkeypatch, rule, 60, markdowns=False)
    assert found.steps == [(10, "sale", "begins")]
    assert found.off == dict.fromkeys(range(11, 16), 2500)


def test_a_run_without_offers_has_none_of_these_either(monkeypatch: pytest.MonkeyPatch) -> None:
    rule = replace(RULE, bad_looks=1, efforts=("sale",), closes_on_purpose=True, waits_days=100)
    assert lives(monkeypatch, rule, 60, markdowns=False, campaigns=False).off == {}


# A loan is all they think of, and then nothing is left to try.
GIVES_UP = replace(BORROWS, closes_on_purpose=True)


def test_an_owner_who_gives_up_sells_out_and_closes_on_the_evening_they_said(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(assembly_back_office, "bank_says_yes", lambda *_, **__: False)
    found = lives(monkeypatch, GIVES_UP, 90, markdowns=False)
    assert found.steps == [(10, "loan", "begins"), (30, "close", "begins"), (58, "close", "ends")]
    assert found.off == dict.fromkeys(range(31, 59), 4000)
    assert found.closed == 58


def test_a_shop_that_its_landlord_closes_first_did_not_close_on_purpose(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(assembly_back_office, "bank_says_yes", lambda *_, **__: False)
    # The first wages that nobody can pay are those of day 28, and the staff wait for 20 days.
    late = {"fixed_costs": replace(COSTS, patience_days=20), "opening_cash": wages(0, 27)}
    found = lives(monkeypatch, GIVES_UP, 90, markdowns=False, **late)
    assert found.closed == 48
    assert found.steps == [(10, "loan", "begins"), (30, "close", "begins")]


# --- Old stock marked down, by hand ---


def clears(monkeypatch: pytest.MonkeyPatch, **changes: object) -> Lived:
    """The owner clears old stock from day 10 until day 40, when two looks in a row were good.

    Their own way with a shoe that does not sell is 25% off, and they think of it every evening.
    """
    rule = replace(RULE, bad_looks=1, efforts=("clear",))
    owed = assembly_back_office.bills

    def until_day_20(seed: int, store: object, costs: FixedCosts, day: date) -> tuple:
        return owed(seed, store, costs, day) if day <= MONDAY + 20 * DAY else ()

    def a_quarter_off(
        seed: int, store_id: str, day: date, lines: list[Line], *_: object, **__: int
    ) -> Plan:
        return Plan(0, 0, (), (), (), ((lines[0].visible.variant_id, 2500),))

    monkeypatch.setattr(assembly_back_office, "bills", until_day_20)
    monkeypatch.setattr(assembly_back_office, "plan", a_quarter_off)
    return lives(monkeypatch, rule, 60, opening_cash=10_000_000, **changes)


def test_what_is_quiet_is_marked_down_and_the_tag_stays_when_it_ends(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    found = clears(monkeypatch)
    assert found.steps == [(10, "clear", "begins"), (40, "clear", "ends")]
    # The shoe has not sold for 15 days on day 15, and its tag is changed the next morning.
    assert found.off == dict.fromkeys(range(1, 16), 2500) | dict.fromkeys(range(16, 60), 5000)


def test_an_owner_who_marks_nothing_down_clears_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    assert clears(monkeypatch, markdowns=False).off == {}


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


def off_each_day(result: RunResult) -> dict[date, dict[str, int]]:
    """What was off the price of every variant on sale, by day, from the price tags."""
    changes = {}
    for row in result.observed.price_changes:
        changes.setdefault(row.day, []).append(row)
    now, by_day = {}, {}
    for row in result.observed.cash:
        now |= {change.variant_id: change.discount_bps for change in changes.get(row.day, ())}
        by_day[row.day] = dict(now)
    return by_day


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_a_loan_is_in_the_books_and_is_no_sale(options: WorldOptions) -> None:
    result = lived(BORROWER, options, 120)
    postings, rule = result.observed.postings, source(BORROWER, options)["resolved"]["rescues"]
    ((lent_on, cents),) = [(row.day, row.cents) for row in postings if row.kind == "loan"]
    assert (lent_on, "loan", "begins") in tried(result)
    back = [r for r in postings if r.kind == "invoice" and r.reference.startswith("bank/new-loan/")]
    # Three months of the run are left, and the money came on the 14th.
    assert [row.day for row in back] == [date(2026, month, 14) for month in (2, 3, 4)]
    with_interest = cents * (1 + rule["loan_interest"] * rule["loan_payments"] / 12)
    assert {row.cents for row in back} == {ceil(with_interest / rule["loan_payments"])}
    paid = {row.reference for row in postings if row.kind == "payment"}
    assert {row.reference for row in back} <= paid
    # Every sale in the books is one of the till, and all of them together are its takings.
    sales = {row.event_id: row.paid_cents for row in result.observed.sales}
    assert {row.reference: row.cents for row in postings if row.kind == "sale"} == sales


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_a_sale_on_everything_is_on_every_price_tag_on_its_days(options: WorldOptions) -> None:
    result = lived(TRIES_A_LOT, options, 90)
    rule = source(TRIES_A_LOT, options)["resolved"]["rescues"]
    begun = [day for day, effort, _ in tried(result) if effort == "sale"]
    assert len(begun) >= 2
    off = off_each_day(result)
    for evening in begun:
        days = [evening + n * DAY for n in range(1, rule["sale_days"] + 1)]
        for day in days:
            if day in off:
                assert min(off[day].values()) >= rule["sale_bps"]
        # The evening before it nobody had thought of it, and afterwards the tags are as they were.
        for day in (evening, days[-1] + DAY):
            if day in off:
                assert min(off[day].values()) < rule["sale_bps"]


def test_a_shop_that_closes_on_purpose_sells_nothing_after_that_day() -> None:
    result = live(GAVE_UP, ON, 100, seed=GIVES_UP_SEED)
    observed, hidden = result.observed, result.hidden
    rule = rescues(GIVES_UP_SEED, f"store-{GAVE_UP}")
    assert [row.day for row in hidden.closings] == [LAST_DAY]
    said = LAST_DAY - rule.closing_days * DAY
    assert tried(result)[-2:] == [(said, "close", "begins"), (LAST_DAY, "close", "ends")]
    # It has customers until the last days, all of it is on sale, and nothing comes after.
    assert LAST_DAY - 7 * DAY < max(row.day for row in observed.sales) <= LAST_DAY
    for table in (observed.sales, observed.cash, observed.snapshots, hidden.traffic):
        assert max(row.day for row in table) <= LAST_DAY
    for day, off in off_each_day(result).items():
        if day > said:
            assert min(off.values()) >= rule.closing_bps
    # Every bill of the landlord and the staff was paid, so nobody closed it but the owner.
    owed = [r for r in observed.postings if r.kind == "invoice" and r.due_day <= LAST_DAY]
    paid = {r.reference for r in observed.postings if r.kind in ("payment", "credit")}
    assert {r.reference for r in owed if r.reference.startswith(COMES_FIRST)} <= paid


def test_the_report_tells_the_two_ways_to_close_apart(tmp_path: Path) -> None:
    result = live(GAVE_UP, ON, 100, seed=GIVES_UP_SEED)
    on_purpose = write_run(result, tmp_path)
    (store,) = measure_run(on_purpose).by_store
    assert (store.closed_for_good, store.closed_on_purpose) == (True, True)
    text = measure_run(on_purpose).to_markdown()
    assert f"Closed for good on purpose: store-{GAVE_UP} on day 71." in text
    assert "stayed unpaid" not in text
    # The same shop, had its landlord closed it on that day.
    steps = tuple(row for row in result.hidden.rescue_steps if row.step == "begins")
    other = replace(result, hidden=replace(result.hidden, rescue_steps=steps))
    measures = measure_run(write_run(other, tmp_path / "other"))
    assert (measures.by_store[0].closed_for_good, measures.by_store[0].closed_on_purpose) == (
        True,
        False,
    )
    assert f"because rent or wages stayed unpaid: store-{GAVE_UP} on day 71." in (
        measures.to_markdown()
    )


def test_without_the_setting_the_report_says_nothing_of_it(tmp_path: Path) -> None:
    measures = measure_run(make_dataset(Settings(SEED, 1, 30, MONDAY, OFF), "off", tmp_path))
    assert measures.by_store[0].closed_on_purpose is None
    assert "purpose" not in measures.to_json() + measures.to_markdown()


def ordered(result: RunResult, days: Collection[date]) -> dict[date, set[str]]:
    """What was ordered on the evenings of these days, by day."""
    found = {}
    for row in result.observed.purchase_orders:
        if row.day in days:
            found.setdefault(row.day, set()).add(row.variant_id)
    return found


def nights_of(result: RunResult, effort: str) -> list[date]:
    """The evenings on which this lasting effort was on, from the one on which it began."""
    began = None
    nights = []
    steps = {(day, name, step) for day, name, step in tried(result)}
    for row in result.observed.cash:
        if (row.day, effort, "begins") in steps:
            began = row.day
        if (row.day, effort, "ends") in steps:
            began = None
        if began is not None:
            nights.append(row.day)
    return nights


# With seed 42 the owner of store 65 freezes the buying from day 60 until day 80.
FREEZES = 65


def test_who_froze_the_buying_orders_only_what_sold_lately() -> None:
    on, off = lived(FREEZES, ON, 100), lived(FREEZES, OFF, 100)
    nights = nights_of(on, "freeze")
    assert len(nights) == 20

    def not_sold_lately(result: RunResult) -> list[tuple[date, str]]:
        sold = {(row.variant_id, row.day) for row in result.observed.sales}
        return [
            (day, name)
            for day, names in ordered(result, nights).items()
            for name in names
            if not any((name, day - n * DAY) in sold for n in range(28))
        ]

    assert ordered(on, nights)
    assert not_sold_lately(on) == []
    # The same owner without it does order such a thing on those evenings.
    assert not_sold_lately(off)


def test_who_closes_buys_nothing_from_the_evening_they_say_so() -> None:
    on, off = (live(GAVE_UP, options, 71, seed=GIVES_UP_SEED) for options in (ON, OFF))
    ((said, *_),) = [step for step in tried(on) if step[1:] == ("close", "begins")]
    last_weeks = {said + n * DAY for n in range((LAST_DAY - said).days + 1)}
    assert ordered(on, last_weeks) == {}
    assert ordered(off, last_weeks)


def test_a_light_season_is_bought_for_and_what_sells_fast_is_refilled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rule = source(BUYS_LESS)["resolved"]["rescues"]
    asked, wants, refilled = {}, {}, set()
    seasons, may = WorldBackOffice._season_buy, WorldBackOffice._is_refilled_now
    planned = assembly_back_office.plan

    def season_buy(self: WorldBackOffice, row: Variant, today: date) -> SeasonBuy | None:
        asked[today, row.variant_id] = seasons(self, row, today)
        return asked[today, row.variant_id]

    def is_refilled_now(self: WorldBackOffice, core: CoreRule, row: Variant, today: date) -> bool:
        if (answer := may(self, core, row, today)) and not is_refilled(
            SEED, self.store_id, core, row.style_id, row.color
        ):
            refilled.add(today)
        return answer

    def plan(
        seed: int, name: str, day: date, lines: list[Line], *rest: object, **cents: int
    ) -> Plan:
        wants.update({(day, line.visible.variant_id): line.season for line in lines})
        return planned(seed, name, day, lines, *rest, **cents)

    monkeypatch.setattr(WorldBackOffice, "_season_buy", season_buy)
    monkeypatch.setattr(WorldBackOffice, "_is_refilled_now", is_refilled_now)
    monkeypatch.setattr(assembly_back_office, "plan", plan)
    result = live(BUYS_LESS, ALL, 150)
    nights = set(nights_of(result, "light season"))
    due = {key: season for key, season in asked.items() if season is not None}
    assert {day in nights for day, _ in due} == {True, False}
    for (day, name), season in due.items():
        less = rule["season_cut"] if day in nights else 1
        assert wants[day, name] == replace(season, depth=season.depth * less)
    # Shoes that this owner lets run out at any other time.
    assert refilled
    assert refilled <= nights


# A shoe has to be on the records for eight weeks before anybody drops it, so a range that is made
# smaller before that stays as it is. The owner of store 145 of seed 11 does it on day 56, and the
# one of store 16 for the second time on day 234. The first of the two clears old stock as well.
@pytest.mark.parametrize(
    ("options", "seed", "index", "days"),
    [(ON, 11, 145, 105), (ALL, SEED, BORROWER, 260)],
    ids=["alone", "with everything"],
)
def test_a_smaller_range_drops_what_sells_least(
    options: WorldOptions, seed: int, index: int, days: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    told = []

    def listening(rule: Rescues, items: list[RangeItem]) -> tuple[tuple[str, str], ...]:
        told.append((items, narrowed(rule, items)))
        return told[-1][1]

    monkeypatch.setattr(assembly_back_office, "narrowed", listening)
    result = live(index, options, days, seed=seed)
    items, gone = told[-1]
    evenings = [day for day, effort, _ in tried(result) if effort == "narrow"]
    assert len(evenings) == len(told)
    evening = evenings[-1]
    dropped = {(row.style_id, row.color): row.day for row in result.hidden.range_drops}
    assert gone
    assert {dropped[item] for item in gone} == {evening}
    # Who drops items anyway may have dropped more that evening, and never the same one again.
    before = {item for item, day in dropped.items() if day <= evening and item not in gone}
    assert not before & {(item.style_id, item.color) for item in items}
    item_of = {row.variant_id: (row.style_id, row.color) for row in result.observed.catalog}
    if options == ON:
        assert dropped.keys() == set(gone)
        sold = Counter(item_of[r.variant_id] for r in result.observed.sales if r.day <= evening)
        on_sale = {r.day: set() for r in result.observed.snapshots}
        for row in result.observed.snapshots:
            on_sale[row.day].add(item_of[row.variant_id])
        assert {(i.style_id, i.color): i.units_sold for i in items} == {
            item: sold[item] for item in on_sale[evening]
        }
    # From that evening on nobody orders any of it.
    later = [row for row in result.observed.purchase_orders if row.day >= evening]
    assert later
    assert not {item_of[row.variant_id] for row in later} & set(gone)


@pytest.mark.parametrize(
    ("options", "seed", "index"),
    [(ON, 11, 145), (ALL, SEED, TRIES_A_LOT)],
    ids=["alone", "with everything"],
)
def test_what_an_owner_clears_is_at_least_that_cheap(
    options: WorldOptions, seed: int, index: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    named = []

    def listening(rule: Rescues, sizes: list[Tagged]) -> dict[str, int]:
        named.append((sizes[0].seen.as_of, cleared(rule, sizes)))
        return named[-1][1]

    monkeypatch.setattr(assembly_back_office, "cleared", listening)
    result = live(index, options, 90, seed=seed)
    nights = nights_of(result, "clear")
    assert [day for day, _ in named] == nights
    assert sum(len(names) for _, names in named) > 5
    off = off_each_day(result)
    for day, names in named:
        for name, bps in names.items():
            if day + DAY in off:
                assert off[day + DAY][name] >= bps


@pytest.mark.parametrize("index", [TRIES_A_LOT, BUYS_LESS, BORROWER, FREEZES])
@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_stock_and_money_add_up(index: int, options: WorldOptions) -> None:
    result = lived(index, options, 120)
    assert reconcile(result.observed, result.hidden) == ()
    opening = source(index, options)["resolved"]["opening_cash_cents"]
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0}
    signs |= {"clearing": 1, "loan": 1}
    cash = Counter()
    for row in result.observed.postings:
        cash[row.day] += signs[row.kind] * row.cents
    for row in result.observed.cash:
        opening += cash[row.day]
        assert row.cash_cents == opening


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
