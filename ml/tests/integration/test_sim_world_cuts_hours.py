"""Owners who pay for fewer hours after a loss, with cuts_hours (ml/docs/world/CUTS-HOURS.md).

Without it a store owes the same wages for ever, whatever it earns. With it some owners lay what the
store earned beside what it owed every few weeks, and send somebody home after a loss. The world
says who looks, when, and what they do then. These tests hold the runtime to its part: the owner is
told what the store's own books say and nothing else, the wages follow from the next day on, nobody
is served differently, and with the setting off nothing moves.
"""

import json
from collections import Counter
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass, fields, replace
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import WrittenView, asked, days_from, rows_of, small_office

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, make_dataset, parse
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.observed import ObservedReturn, ObservedSale
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, read_observed, run_fingerprint
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.cuts_hours import (
    ALL as ALL_HOURS,
)
from jambo_ml.simulate.world.cuts_hours import (
    Books,
    CutsHours,
    cuts_hours,
    hours_from_now_on,
    looks_tonight,
    with_hours,
)
from jambo_ml.simulate.world.fixed_costs import COMES_FIRST, FixedCosts, bills
from jambo_ml.simulate.world.other_costs import OtherCosts, rent_now

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
LONG = 250

OFF = WorldOptions(fixed_costs=True)
ON = replace(OFF, cuts_hours=True)
# Every setting that is wired, but not cuts_hours.
# The audit's list can have cuts_hours in it, so it is switched off here and not left to the list.
# The stores below were chosen by their numbers and by when they run short of money, so none of them
# is drawn again or gets other bills. The last two cannot be on without costs_of_sales.
NOT_AGAIN = {
    "smallest_shop": False,
    "largest_shop": False,
    "costs_of_sales": False,
    "new_openings": False,
    "wrong_boxes": False,
    # looks() below goes by the costs in the catalog, and those are of the first day.
    "price_rises": False,
}
# Nor does an owner take a pay: they were chosen for when they run short of money without it.
ALL_BUT = replace(
    EVERYTHING, **NOT_AGAIN, next_size=True, on_the_wall=True, owner_pay=False, cuts_hours=False
)
ALL = replace(ALL_BUT, cuts_hours=True)
# The same without what makes shoppers go by what the store did to them before.
FORGETFUL = replace(
    ALL,
    lost_shoppers=False,
    patient_shoppers=False,
    comes_again=False,
    baskets=False,
    on_the_wall=False,
    supplier_stock=False,  # it is refused without the wall
)

# With seed 42 and every setting, all small and quick. The owner of store 211 loses money in the
# first month, and gives the hours back later. Store 205 goes on losing until it is at its least.
# Store 101 loses money at every look. The owner of store 138 pays wages and never looks.
COMES_BACK, TO_THE_LEAST, LOSES, NEVER = 211, 205, 101, 138


def source(index: int, options: WorldOptions = ALL, days: int = 1) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, days, options).source


def live(index: int, options: WorldOptions = ALL, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=16)(live)


def wages(result: RunResult) -> dict[date, int]:
    """What the staff were owed on each payday."""
    return {
        row.day: row.cents
        for row in result.observed.postings
        if row.kind == "invoice" and row.reference.startswith("staff/")
    }


@dataclass(frozen=True)
class Look:
    """One evening with the books, worked out again from the tables a store can show."""

    day: date
    books: Books
    hours: int  # from the next day on


def looks(result: RunResult, index: int) -> list[Look]:
    """Every look of this owner, from the lines in the books and nothing hidden but the draw."""
    observed, rule = result.observed, cuts_hours(SEED, f"store-{index}")
    cost = {row.variant_id: row.cost_cents for row in observed.catalog}
    sold = {row.event_id: cost[row.variant_id] for row in observed.sales}
    back = {row.sale_id: cost[row.variant_id] * row.restocked for row in observed.returns}
    earned, owed, paid = Counter(), Counter(), Counter()
    for row in observed.postings:
        if row.kind == "sale":
            earned[row.day] += row.cents - sold[row.reference]
        elif row.kind == "refund":
            earned[row.day] -= row.cents - back[row.reference]
        elif row.kind == "invoice" and row.reference.startswith(COMES_FIRST):
            owed[row.day] += row.cents
            paid[row.day] += row.cents if row.reference.startswith("staff/") else 0
    found, since, hours = [], [], ALL_HOURS
    for day in (row.day for row in observed.cash):
        since.append(day)
        if looks_tonight(rule, MONDAY, day):
            books = Books(*(sum(of[day] for day in since) for of in (earned, owed, paid)))
            hours = hours_from_now_on(rule, hours, books)
            found.append(Look(day, books, hours))
            since = []
    return found


def hours_on(found: list[Look], day: date) -> int:
    """The hours the staff worked on this day, of the usual ones."""
    return next((look.hours for look in reversed(found) if look.day < day), ALL_HOURS)


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().cuts_hours is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD


def test_switched_off_nobody_draws_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object) -> None:
        raise AssertionError("somebody asked whether this owner cuts hours")

    for name in ("cuts_hours", "looks_tonight", "hours_from_now_on"):
        monkeypatch.setattr(assembly_back_office, name, never)
    for options in (WorldOptions(), OFF, ALL_BUT):
        assert "cuts_hours" not in source(LOSES, options)["resolved"]
    live(LOSES, ALL_BUT, 80)


def test_it_is_refused_without_rent_and_wages() -> None:
    with pytest.raises(ValueError, match="cuts_hours is about .* It needs fixed_costs"):
        WorldOptions(cuts_hours=True)
    with pytest.raises(ValueError, match="needs the wages"):
        small_office(MONDAY, cuts_hours=True)


def test_without_an_owner_it_changes_nothing() -> None:
    nobody = replace(ALL_BUT, buying=False)
    on = replace(nobody, cuts_hours=True)
    name = f"store-{LOSES}"
    assert rows_of(live(LOSES, on, 90), name) == rows_of(live(LOSES, nobody, 90), name)
    assert source(LOSES, on)["resolved"] == source(LOSES, nobody)["resolved"]


def test_an_owner_who_never_looks_pays_as_before() -> None:
    assert cuts_hours(SEED, f"store-{NEVER}").look_every_days is None
    on, off = lived(NEVER), live(NEVER, ALL_BUT)
    assert sum(wages(on).values()) > 0
    assert on.observed == off.observed
    assert on.hidden == off.hidden


# --- Written down ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_manifest_has_the_draw_and_the_first_day_is_as_it_was(options: WorldOptions) -> None:
    never = 0
    for index in range(16):
        says = dict(source(index, options)["resolved"])
        drawn = asdict(cuts_hours(SEED, f"store-{index}"))
        if drawn["look_every_days"] is None:
            # Who never looks has no use for the other two numbers.
            never += 1
            drawn |= {"step_bps": None, "least_bps": None}
        assert says.pop("cuts_hours") == drawn
        assert len(drawn) == 3
        # The money of the first day, the owner's own and the usual wages stay as they were drawn.
        assert says == source(index, replace(options, cuts_hours=False))["resolved"]
    assert 0 < never < 16
    json.dumps(source(0, options))


# --- By hand ---

RULE = CutsHours(look_every_days=30, step_bps=2000, least_bps=5000)
# 1,000 dollars every Monday, less or more by chance. No rent.
COSTS = FixedCosts(0, 1, 100_000, 7, 6, 0.0, 0.0, 0.0, 90)


@dataclass
class Till(WrittenView):
    """What the owner sees, with sales and returns that somebody entered on a day."""

    entered: Mapping[date, tuple[ObservedSale, ...]] | None = None
    back: Mapping[date, tuple[ObservedReturn, ...]] | None = None
    today: date = MONDAY

    def sales_entered_since(self, moment: datetime) -> tuple[ObservedSale, ...]:
        return (self.entered or {}).get(self.today, ())

    def returns_on(self, day: date) -> tuple[ObservedReturn, ...]:
        return (self.back or {}).get(day, ())


def by_hand(
    monkeypatch: pytest.MonkeyPatch,
    sales: Mapping[int, tuple[int, int]],
    returns: Mapping[int, tuple[int, int, bool]],
    days: int = 62,
    also: Callable[[WorldBackOffice, int], None] | None = None,
) -> list[Books]:
    """What the owner of a store with one shoe reads at each look. The shoe cost 1,000 cents.

    sales has by the number of the day on which it was entered: the day it was made, and what was
    paid. returns has the day of the sale's entry, what was given back, and if it can be sold again.
    also is called with the office after each evening, and the number of the day.
    """
    monkeypatch.setattr(assembly_back_office, "cuts_hours", lambda *_: RULE)
    read = []

    def reading(rule: CutsHours, hours: int, books: Books) -> int:
        read.append(books)
        return hours_from_now_on(rule, hours, books)

    monkeypatch.setattr(assembly_back_office, "hours_from_now_on", reading)
    office, row = small_office(
        MONDAY, fixed_costs=COSTS, store=business(SEED, 1), cuts_hours=True, markdowns=False
    )

    def sale(entered: int, made: int, cents: int) -> ObservedSale:
        at, seen = (days_from(MONDAY + n * DAY, 1)[0].opens_at for n in (made, entered))
        return ObservedSale(
            *("run-1", "store-1", f"sale-{entered}", 1, at, seen, MONDAY + made * DAY),
            *(row.variant_id, 1, cents, business(SEED, 1).currency),
        )

    def refund(day: int, entered: int, cents: int, restocked: bool) -> ObservedReturn:
        at = days_from(MONDAY + day * DAY, 1)[0].opens_at
        return ObservedReturn(
            *("run-1", "store-1", f"back-{day}", 1, at, at, MONDAY + day * DAY),
            *(f"sale-{entered}", row.variant_id, cents, restocked),
        )

    view = Till(
        entered={MONDAY + n * DAY: (sale(n, *what),) for n, what in sales.items()},
        back={MONDAY + n * DAY: (refund(n, *what),) for n, what in returns.items()},
    )
    for number, day in enumerate(days_from(MONDAY, days)):
        view.today = day.day
        office.morning(day, view)
        office.evening(day, view)
        if also is not None:
            also(office, number)
    return read


def test_the_books_have_what_was_entered_less_what_it_cost(monkeypatch: pytest.MonkeyPatch) -> None:
    # The second sale was made on the day of the first look and keyed in the day after it.
    sales = {3: (3, 2600), 31: (30, 5000), 40: (40, 9000)}
    # The first pair goes back on the shelf, and the third is worn.
    returns = {35: (3, 2600, True), 50: (40, 9000, False)}
    first, second = by_hand(monkeypatch, sales, returns)
    assert first.earned_cents == 2600 - 1000
    assert second.earned_cents == (5000 - 1000) + (9000 - 1000) - (2600 - 1000) - 9000


def test_the_books_have_every_bill_since_the_last_look(monkeypatch: pytest.MonkeyPatch) -> None:
    store = business(SEED, 1)
    first, second = by_hand(monkeypatch, {}, {})

    def due(costs: FixedCosts, days: range) -> int:
        return sum(b.cents for n in days for b in bills(SEED, store, costs, MONDAY + n * DAY))

    # The evening of the look is still in it, and all of the hours are too.
    assert first.wages_cents == first.owed_cents == due(COSTS, range(31)) > 0
    # Nothing was sold, so from the next day on a fifth of the hours is gone.
    less = with_hours(COSTS, 8000)
    assert second.wages_cents == second.owed_cents == due(less, range(31, 61)) > 0


def test_another_rule_has_a_last_look_of_its_own(monkeypatch: pytest.MonkeyPatch) -> None:
    """The books are counted from the first day on, and whoever reads them takes what was added
    since their own last look. So a rule that looks on other days is not robbed by this one."""
    store, seen = business(SEED, 1), {}
    sales = {3: (3, 2600), 31: (30, 5000), 40: (40, 9000)}

    def reads(office: WorldBackOffice, day: int) -> None:
        if day in (9, 44):
            seen[day] = office.books_so_far()
        if day == 44:
            seen["between"] = office.books_since(seen[9])

    first, second = by_hand(monkeypatch, sales, {}, also=reads)

    def due(costs: FixedCosts, days: range) -> int:
        return sum(b.cents for n in days for b in bills(SEED, store, costs, MONDAY + n * DAY))

    assert seen[9] == Books(2600 - 1000, due(COSTS, range(10)), due(COSTS, range(10)))
    # The look on day 30 that set the hours is between the two, and took nothing away.
    owed = due(COSTS, range(10, 31)) + due(with_hours(COSTS, 8000), range(31, 45))
    assert seen["between"] == Books((5000 - 1000) + (9000 - 1000), owed, owed)
    assert seen[44].earned_cents == seen[9].earned_cents + seen["between"].earned_cents
    # And the looks that set the hours read what they read before.
    assert (first.earned_cents, second.earned_cents) == (2600 - 1000, 5000 - 1000 + 9000 - 1000)
    assert first.owed_cents == due(COSTS, range(31))


# --- In a whole store ---


@pytest.mark.parametrize("index", [COMES_BACK, TO_THE_LEAST, LOSES])
def test_the_owner_reads_what_the_stores_own_tables_say(
    index: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    told = []

    def reading(rule: CutsHours, hours: int, books: Books) -> int:
        told.append((books, hours_from_now_on(rule, hours, books)))
        return told[-1][1]

    monkeypatch.setattr(assembly_back_office, "hours_from_now_on", reading)
    found = looks(live(index), index)
    assert told == [(look.books, look.hours) for look in found]
    assert len(found) >= 3


@pytest.mark.parametrize("index", [COMES_BACK, TO_THE_LEAST, LOSES, NEVER])
def test_every_bill_goes_by_the_hours_from_the_day_after_the_look(index: int) -> None:
    result, resolved = lived(index), source(index)["resolved"]
    costs = FixedCosts(**resolved["fixed_costs"])
    others = OtherCosts(**resolved["other_costs"])
    store, found = world_store(SEED, index, MONDAY, 1, ALL).store, looks(result, index)
    made = [
        (bill.day, bill.reference, bill.cents)
        for day in (row.day for row in result.observed.cash)
        for bill in bills(
            SEED,
            store,
            replace(
                with_hours(costs, hours_on(found, day)),
                rent_cents=rent_now(others, costs.rent_cents, MONDAY, day),
            ),
            day,
        )
    ]
    ours = ("landlord/", "staff/")
    assert made == [
        (row.day, row.reference, row.cents)
        for row in result.observed.postings
        if row.kind == "invoice" and row.reference.startswith(ours)
    ]


@pytest.mark.parametrize("index", [COMES_BACK, TO_THE_LEAST, LOSES])
def test_a_store_that_loses_money_pays_less_from_the_day_after(index: int) -> None:
    result, rule = lived(index), cuts_hours(SEED, f"store-{index}")
    found = looks(result, index)
    cut = next(look for look in found if look.hours < ALL_HOURS)
    assert cut.books.earned_cents < cut.books.owed_cents
    on, off = wages(result), wages(lived(index, ALL_BUT))
    assert list(on) == list(off)
    for day, cents in on.items():
        hours = hours_on(found, day)
        assert (cents < off[day]) == (day > cut.day and hours < ALL_HOURS)
        assert cents == pytest.approx(off[day] * hours / ALL_HOURS, abs=1.1)
        assert hours >= rule.least_bps


def test_the_three_stores_are_the_kinds_this_file_says_they_are() -> None:
    by_store = {
        index: [look.hours for look in looks(lived(index), index)]
        for index in (COMES_BACK, TO_THE_LEAST, LOSES)
    }
    # Some hours come back when the books allow it.
    path = by_store[COMES_BACK]
    assert any(later > before for before, later in zip(path, path[1:], strict=False))
    least = cuts_hours(SEED, f"store-{TO_THE_LEAST}").least_bps
    assert by_store[TO_THE_LEAST].count(least) > 1
    assert by_store[LOSES] == sorted(by_store[LOSES], reverse=True) != [ALL_HOURS] * 3


def test_what_the_owner_keeps_for_the_next_payday_follows(monkeypatch: pytest.MonkeyPatch) -> None:
    kept = {}
    costs_now = assembly_back_office.WorldBackOffice._costs_now

    def listening(self: object, today: date) -> FixedCosts:
        kept[today] = costs_now(self, today)  # the last to ask is the one who buys
        return kept[today]

    monkeypatch.setattr(assembly_back_office.WorldBackOffice, "_costs_now", listening)
    found, costs = looks(live(LOSES), LOSES), source(LOSES)["resolved"]["fixed_costs"]
    for day, now in kept.items():
        # Tonight's look is about the next payday, so the money for that is less from tonight on.
        assert now.wages_cents == round(costs["wages_cents"] * hours_on(found, day + DAY) / 10_000)


@pytest.mark.parametrize("index", [COMES_BACK, LOSES])
def test_nobody_is_served_differently(index: int) -> None:
    """The doors, who comes in and what they want. Only the money and what it buys can change."""
    on, off = lived(index, FORGETFUL), live(index, replace(FORGETFUL, cuts_hours=False))
    assert wages(on) != wages(off)
    assert on.observed.store_days == off.observed.store_days
    # A row's sequence counts every event of the store before it, and the money can buy another
    # box. So it is left out here, as asked() leaves it out.
    came = [[(row.day, row.visits, row.requests) for row in r.hidden.traffic] for r in (on, off)]
    assert came[0] == came[1]
    assert asked(on) == asked(off)
    # Until the evening on which the hours change nothing is different at all.
    first = next(look.day for look in looks(on, index) if look.hours < ALL_HOURS)
    name = f"store-{index}"
    assert rows_of(on, name, first - DAY) == rows_of(off, name, first - DAY)


@pytest.mark.parametrize("index", [COMES_BACK, TO_THE_LEAST, LOSES])
def test_stock_and_money_add_up(index: int) -> None:
    result = lived(index)
    assert reconcile(result.observed, result.hidden) == ()
    opening = source(index)["resolved"]["opening_cash_cents"]
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0, "clearing": 1}
    signs["loan"] = 1  # what a bank lent an owner in trouble, with rescues
    moved = sum(signs[row.kind] * row.cents for row in result.observed.postings)
    assert result.observed.cash[-1].cash_cents == opening + moved


# --- The same again ---


def test_one_scenario_run_twice_is_the_same_both_times() -> None:
    scenario = world_store(SEED, LOSES, MONDAY, 160, ALL)
    one, two = (
        run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
        for _ in range(2)
    )
    assert looks(one, LOSES)[-1].hours < ALL_HOURS
    assert one == two


@pytest.mark.parametrize("index", [COMES_BACK, LOSES])
def test_a_shorter_run_is_the_start_of_a_longer_one(index: int) -> None:
    """Except that a run can only say who came back for a markdown while it lasted."""
    name, last = f"store-{index}", MONDAY + 159 * DAY
    begun, whole = (rows_of(result, name, last) for result in (live(index, ALL, 160), lived(index)))
    whole["waiting_shoppers"] = [
        replace(row, came_back_day=None) if (row.came_back_day or last) > last else row
        for row in whole["waiting_shoppers"]
    ]
    assert begun == whole


# --- With every other setting, on disk ---

STORES, DAYS = 4, 200


@pytest.fixture(scope="module")
def run_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    settings = Settings(SEED, STORES, DAYS, MONDAY, ALL)
    return make_dataset(settings, "every", tmp_path_factory.mktemp("runs"))


@pytest.mark.parametrize("index", [1, 3])
def test_a_store_alone_is_the_one_in_a_bigger_run(index: int, run_dir: Path) -> None:
    name = f"store-{index}"
    whole = SimpleNamespace(observed=read_observed(run_dir), hidden=read_hidden(run_dir))
    alone = live(index, ALL, DAYS)
    assert rows_of(alone, name) == rows_of(whole, name)
    assert reconcile(alone.observed, alone.hidden) == ()


def test_the_report_counts_who_cut_and_what_the_staff_were_owed(run_dir: Path) -> None:
    observed, measures = read_observed(run_dir), measure_run(run_dir)
    owed = Counter()
    cut = back = 0
    for index in range(STORES):
        store = SimpleNamespace(observed=observed.for_store(f"store-{index}"))
        paydays = wages(store)
        owed[business(SEED, index).currency] += sum(paydays.values())
        hours = [hours_on(looks(store, index), day) for day in paydays]
        cut += any(n < ALL_HOURS for n in hours)
        back += any(b > a for a, b in zip(hours, hours[1:], strict=False))
    assert cut > 0
    assert measures.observed.wages_cents == {c: cents for c, cents in owed.items() if cents}
    assert measures.hidden.stores_that_cut_hours == cut
    assert measures.hidden.stores_that_gave_hours_back == back
    text = measures.to_markdown()
    assert f"| Stores that cut the hours of their staff | {cut} |" in text
    assert f"| Stores that gave hours back | {back} |" in text
    assert "| Wages, " in text.split("### What really happened (hidden)")[0]


def test_without_the_setting_the_report_says_nothing_of_it(tmp_path: Path) -> None:
    run = make_dataset(Settings(SEED, 2, 40, MONDAY, OFF), "off", tmp_path)
    measures = measure_run(run)
    assert measures.observed.wages_cents is None
    assert measures.hidden.stores_that_cut_hours is None
    assert measures.hidden.stores_that_gave_hours_back is None
    assert "Wages" not in measures.to_markdown()
    assert "hours" not in measures.to_markdown()


def test_nothing_the_store_can_show_has_what_the_owner_drew(run_dir: Path, tmp_path: Path) -> None:
    names = {field.name for field in fields(CutsHours)} | {"cuts_hours", "hours_bps"}
    columns = {column for table in EXPORTED.values() for column in table} | set(FEATURE_ALLOWLIST)
    assert not columns & names
    assert "look_every_days" in (run_dir / "manifest.json").read_text(encoding="utf-8")
    files = [f for f in export_run(run_dir, tmp_path / "export").rglob("*") if f.is_file()]
    assert files
    for file in files:
        content = file.read_bytes()
        for name in (*names, "cuts-hours"):
            assert name.encode() not in content, file.name


# --- Two buying rules side by side ---


def test_the_policy_table_has_the_wages_of_each_rule(tmp_path: Path) -> None:
    """A rule that earns more pays its staff more, so the wages stand beside the margin."""

    def run(options: WorldOptions, rule: str) -> Path:
        settings = Settings(SEED, 2, 60, MONDAY, replace(options, buying_rule=rule))
        return make_dataset(settings, f"{rule}-{options.cuts_hours}", tmp_path)

    owner, last_month = run(OFF, "owner"), run(OFF, "last_month")
    assert "wages_cents" not in compare_policies([owner, last_month]).to_json()
    with_it = [run(ON, "owner"), run(ON, "last_month")]
    table = compare_policies(with_it)
    for at, run_dir in enumerate(with_it):
        in_the_books = sum(
            row.cents
            for row in read_observed(run_dir).postings
            if row.kind == "invoice" and row.reference.startswith("staff/")
        )
        rows = [money[at] for money in table.currencies.values()]
        assert sum(row.wages_cents for row in rows) == in_the_books > 0
    with pytest.raises(ValueError, match="same world.*cuts_hours is on in"):
        compare_policies([owner, with_it[1]])


# --- The command ---


def test_the_command_takes_it_and_names_the_run_after_it(
    capsys: pytest.CaptureFixture[str],
) -> None:
    small = ["--seed", "42", "--stores", "3", "--days", "100", "--first-day", "2026-01-05"]
    on = parse([*small, "--fixed-costs", "--cuts-hours"])
    assert on.settings.options == ON
    assert on.run_id == default_run_id(on.settings)
    assert "cuts-hours" in on.run_id
    assert "cuts-hours" not in parse([*small, "--fixed-costs"]).run_id
    with pytest.raises(SystemExit):
        parse([*small, "--cuts-hours"])
    assert "It needs fixed_costs" in capsys.readouterr().err
