"""What a shop that opened on the first day does not have yet (ml/docs/world/NEW-OPENINGS.md).

The world says which shops are new, how many people know one on each day, what an owner knows when
they buy the opening stock and when a new one takes money out (world/new_openings.py). These tests
hold the runtime to its part: all that is drawn after the owner's habits goes by the new ones, the
days are counted from the store's own first day and from no other, the money and the stock still add
up, nothing that a store can show says that it is new, and with the setting off nothing moves.
"""

import json
from dataclasses import asdict, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_owner_pay import ONLY_PAY, STEADY, by_hand, taken, the_money_adds_up
from test_sim_world_quarter import days_from, rows_of

from jambo_ml.simulate import assembly, assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store, world_store_id
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.realism.variety import profile_as_run
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.catalog_habits import USUAL as USUAL_CATALOG
from jambo_ml.simulate.world.catalog_habits import CatalogHabits
from jambo_ml.simulate.world.new_openings import (
    NewOpening,
    new_opening,
    share_that_knows,
    what_the_owner_knows,
)
from jambo_ml.simulate.world.owner_pay import opening_cents, shelves_short_cents
from jambo_ml.simulate.world.shop_limits import (
    AGAIN,
    SOLD_OF_ASKED,
    made_to_sell_cents,
    smallest_year_cents,
)
from jambo_ml.simulate.world.shopper import preferences

SEED = 42
MONDAY = date(2026, 1, 5)
# A first day in another season and another year, so that no day can be written into the code.
AUTUMN = date(2027, 9, 13)
DAY = timedelta(days=1)
LONG, SHORT = 150, 60

OFF = WorldOptions(fixed_costs=True, costs_of_sales=True)
ON = replace(OFF, new_openings=True)
# The same with owners who take money out and who have a guess and an eye of their own.
OWNERS_OFF = replace(OFF, owner_pay=True, catalog_habits=True)
OWNERS = replace(OWNERS_OFF, new_openings=True)
# Every setting that is wired. The audit's list can have these in it one day, so they are set here
# and not left to the list. With the shop limits a store can be drawn again and has another number
# then, and these tests ask for stores by their number.
ALL_BUT = replace(
    EVERYTHING,
    one_shipment=True,
    wrong_rings=True,
    costs_of_sales=True,
    new_openings=False,
    smallest_shop=False,
    largest_shop=False,
)
ALL = replace(ALL_BUT, new_openings=True)
# With seed 42 store 37 is a new opening and small, and store 0 is small and exists already.
NEW, EXISTS = 37, 0


def store_at(
    index: int, options: WorldOptions, days: int = 1, first_day: date = MONDAY
) -> StoreScenario:
    return world_store(SEED, index, first_day, days, options)


def says(index: int, options: WorldOptions, first_day: date = MONDAY) -> dict[str, object]:
    return store_at(index, options, 1, first_day).source["resolved"]


def live(index: int, options: WorldOptions, days: int, first_day: date = MONDAY) -> RunResult:
    scenario = store_at(index, options, days, first_day)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=8)(live)


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().new_openings is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD


def test_switched_off_nobody_draws_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked how a new shop begins")

    for name in ("new_opening", "what_the_owner_knows", "share_that_knows"):
        monkeypatch.setattr(assembly, name, never)
    for options in (WorldOptions(), OFF, ALL_BUT):
        for index in (NEW, EXISTS):
            assert "new_openings" not in says(index, options)
    live(NEW, ALL_BUT, 30)


@pytest.mark.parametrize("without", [{}, {"fixed_costs": True}])
def test_it_is_refused_without_the_setting_that_draws_which_shops_are_new(
    without: dict[str, bool],
) -> None:
    with pytest.raises(ValueError, match="new_openings is about .* It needs costs_of_sales"):
        WorldOptions(**without, new_openings=True)


# --- Which shops, and what is written down ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_manifest_says_how_a_new_shop_begins_and_null_for_the_others(
    options: WorldOptions,
) -> None:
    new = set()
    for index in range(40):
        written = says(index, options)
        rule = new_opening(SEED, f"store-{index}")
        assert written["new_openings"] == (None if rule is None else asdict(rule))
        assert written["costs_of_sales"]["new_opening"] is (rule is not None)
        json.dumps(written)
        new |= {index} if rule is not None else set()
    assert {NEW} < new and EXISTS not in new
    assert 4 <= len(new) <= 12


def test_without_an_owner_a_new_shop_is_still_found_little_by_little() -> None:
    nobody = replace(ON, buying=False)
    assert says(NEW, nobody)["new_openings"] == asdict(new_opening(SEED, f"store-{NEW}"))
    today = days_from(MONDAY, 1)[0]
    off = replace(nobody, new_openings=False)
    fewer, usual = (sum(store_at(NEW, options).demand._traffic(today)) for options in (nobody, off))
    assert fewer < usual


# --- What the owner knows ---


def written_habits(habits: CatalogHabits) -> dict[str, object]:
    return assembly._catalog_settings(habits)


@pytest.mark.parametrize("index", range(8))
def test_the_owner_buys_with_what_they_know(index: int) -> None:
    """And everything that goes by the owner's habits takes the same ones."""
    rule = new_opening(SEED, f"store-{index}")
    off, on = store_at(index, ALL_BUT), store_at(index, ALL)
    drawn = off.back_office.catalog_habits
    knows = what_the_owner_knows(rule, drawn)
    assert on.back_office.catalog_habits == knows
    assert on.source["resolved"]["catalog_habits"] == written_habits(knows)
    if rule is None:
        assert knows == replace(drawn, traffic_guess=drawn.traffic_guess**0.35)
    else:
        assert knows.traffic_guess == drawn.traffic_guess
        assert drawn.eye is None or knows.eye == drawn.eye / 2
    # The shop, its shoppers and the suppliers' own ways are the ones they were.
    assert on.store == off.store
    was, now = off.source["resolved"], on.source["resolved"]
    for same in ("demand_habits", "traffic_rules", "shopper_types", "owner_type"):
        assert now.get(same) == was.get(same)


def test_the_opening_range_is_drawn_with_what_the_owner_knows(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    told = []
    real = assembly.catalog

    def drawing(*about: object, **more: object) -> object:
        told.append(more["habits"])
        return real(*about, **more)

    monkeypatch.setattr(assembly, "catalog", drawing)
    for index in (NEW, EXISTS):
        told.clear()
        habits = store_at(index, ALL).back_office.catalog_habits
        # Once more with steady_start, for the range before a small shop leaves shoes out.
        assert (
            len(told) == 2 + ALL.steady_start
            and set(map(id, told))
            and all(one == habits for one in told)
        )


def test_an_owner_with_the_usual_habits_has_nothing_to_learn() -> None:
    """Without catalog_habits every owner guesses right and has no eye, so nothing changes."""
    for rule in (None, new_opening(SEED, f"store-{NEW}")):
        assert what_the_owner_knows(rule, USUAL_CATALOG) == USUAL_CATALOG
    for index in (NEW, EXISTS):
        off, on = store_at(index, OFF), store_at(index, ON)
        assert on.back_office.rows == off.back_office.rows
        assert on.back_office.fixed_costs == off.back_office.fixed_costs


# --- How many come ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
@pytest.mark.parametrize("first_day", [MONDAY, AUTUMN])
def test_fewer_come_until_the_shop_is_known(options: WorldOptions, first_day: date) -> None:
    off = replace(options, new_openings=False)
    rule = new_opening(SEED, f"store-{NEW}")
    assert (rule.come_at_first < 0.9, rule.known_after_days) == (True, 113)
    for index, share in ((NEW, lambda day: share_that_knows(rule, first_day, day)), (EXISTS, None)):
        with_it, without = (store_at(index, o, 1, first_day) for o in (options, off))
        for day in business_days(with_it.store, first_day, 130)[::3]:
            now, was = with_it.demand._traffic(day), without.demand._traffic(day)
            if share is None:
                assert now == was
            else:
                assert now == pytest.approx([visits * share(day.day) for visits in was])
    # On the first day as few as the rule says, and from the last one on as many as ever.
    assert share_that_knows(rule, first_day, first_day) == rule.come_at_first
    assert share_that_knows(rule, first_day, first_day + 113 * DAY) == 1


# --- The money ---


@pytest.mark.parametrize("first_day", [MONDAY, AUTUMN])
@pytest.mark.parametrize("index", [NEW, 4, 38, EXISTS, 1, 6])
def test_a_new_shop_opens_with_the_cushion_of_its_owner_alone(index: int, first_day: date) -> None:
    scenario = store_at(index, OWNERS, 1, first_day)
    office = scenario.back_office
    is_new = new_opening(SEED, f"store-{index}") is not None
    goods, week = office.planned_goods_cents, office.planned_week_cents
    stock = sum(
        row.opening_units * row.cost_cents for row in office.rows if row.launch <= first_day
    )
    by_world = opening_cents(
        office.owner_pay,
        first_day,
        goods_cents=goods,
        bills_cents=week - goods,
        stock_cents=stock,
        is_new=is_new,
    )
    cash = scenario.source["resolved"]["opening_cash_cents"]
    assert cash == pytest.approx(by_world, abs=1)
    cushion = office.owner_pay.cushion_weeks * week
    if is_new:
        assert cash == pytest.approx(cushion, abs=1)
        return
    # After the holidays the others have 1.7 times as much, and the money for empty shelves.
    short = shelves_short_cents(goods_cents=goods, stock_cents=stock)
    short *= office.owner_pay.kind != "as it comes"
    times = 1.7 if first_day == MONDAY else 1.0
    assert cash == pytest.approx(times * cushion + short, abs=2)


# Half of the people at first, all after 100 days, and no pay for so many days.
def waits(no_pay_days: int) -> NewOpening:
    return NewOpening(0.5, 100, no_pay_days)


def test_a_new_owner_takes_no_pay_at_first() -> None:
    def pays(rule: NewOpening | None) -> list[int]:
        evenings = by_hand(110, owner_pay=ONLY_PAY, new_opening=rule)
        return [day for day, _, _ in taken(evenings)]

    # The pay is on days 15, 46, 74 and 105 of the run.
    assert pays(None) == pays(waits(0)) == pays(waits(15)) == [15, 46, 74, 105]
    assert pays(waits(16)) == [46, 74, 105]
    assert pays(waits(74)) == [74, 105]
    assert pays(waits(75)) == [105]


def test_a_new_owner_takes_nothing_home_in_the_first_year() -> None:
    def homes(month: int, day: int, rule: NewOpening | None) -> list[int]:
        pay = replace(STEADY, pay_cents=0, home_on=((month, day),))
        # A shop with so much in the bank that something is over in the second year too.
        evenings = by_hand(400, owner_pay=pay, new_opening=rule, opening_cash=30_000_000)
        return [number for number, _, _ in taken(evenings)]

    # The first day is the 5th of January, so the 4th of the next one is day 364.
    assert homes(1, 4, None) == [364] and homes(1, 4, waits(0)) == []
    assert homes(1, 5, None) == [0] and homes(1, 5, waits(0)) == [365]
    assert homes(2, 5, None) == [31] and homes(2, 5, waits(0)) == [396]


def test_a_new_owner_who_takes_money_as_it_comes_waits_too() -> None:
    pay = replace(ONLY_PAY, kind="as it comes")
    always = taken(by_hand(200, owner_pay=pay))
    assert always[0][0] < 100 < always[-1][0]
    waited = taken(by_hand(200, owner_pay=pay, new_opening=waits(100)))
    assert waited and min(day for day, _, _ in waited) >= 100


@pytest.mark.parametrize("first_day", [MONDAY, AUTUMN])
def test_in_a_whole_shop_the_waiting_begins_on_its_own_first_day(
    first_day: date, monkeypatch: pytest.MonkeyPatch
) -> None:
    rule = new_opening(SEED, f"store-{NEW}")
    # The same shop with an owner who waits for 40 days only, so that a short run has both.
    monkeypatch.setattr(
        assembly, "new_opening", lambda *_: replace(rule, no_pay_days=40, come_at_first=1.0)
    )
    result = live(NEW, OWNERS, 100, first_day)
    pays = [row.day for row in result.observed.postings if row.reference.startswith("owner/pay")]
    assert pays and min(pays) >= first_day + 40 * DAY
    before = live(NEW, OWNERS_OFF, 40, first_day).observed.postings
    assert any(row.reference.startswith("owner/pay") for row in before)


def test_without_owner_pay_the_money_is_what_it_was(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("nobody is paid here")

    for name in ("takes_a_pay", "takes_home"):
        monkeypatch.setattr(assembly_back_office, name, never)
    assert says(NEW, ON)["opening_cash_cents"] == says(NEW, OFF)["opening_cash_cents"]
    live(NEW, ON, SHORT)


# --- With the limits of a shop ---


LIMITS = {"smallest_shop": True, "largest_shop": True}


def year_dollars(number: int, options: WorldOptions) -> float:
    """What the shop with this number is made to sell in a year, in US dollars."""
    scenario = store_at(number, replace(options, smallest_shop=False, largest_shop=False))
    source = scenario.source
    profile = profile_as_run(SEED, source["index"], source["options"])
    # What came with collections counts for nothing here. Its styles have the numbers after.
    said = source["resolved"]
    opening = said.get("styles_drawn", said["styles"])
    every = scenario.back_office.rows
    rows = [row for row in every if int(row.style_id.rpartition("-")[2]) < opening]
    conversion = preferences(SEED, profile).conversion
    return made_to_sell_cents(profile, conversion, rows) * SOLD_OF_ASKED / 100


def test_with_the_limits_the_new_shops_are_the_ones_that_their_numbers_give() -> None:
    """Which shop a place gets never goes round in a circle.

    A place has a row of numbers, a number has an id, the id says whether the shop is new, that
    gives the habits, the habits give the range, and the range says whether the shop is left out.
    The place and what was drawn for it before say nothing about whether a shop is new.
    """
    on, off = replace(ALL, **LIMITS), replace(ALL_BUT, **LIMITS)
    again = 0
    for index in range(32):
        shop = store_at(index, on)
        number = shop.source["index"]
        again += number != index
        assert number % AGAIN == index
        assert shop.store.store_id == world_store_id(SEED, index, MONDAY, on) == f"store-{number}"
        alone = store_at(number, ALL).source["resolved"]
        limits = shop.source["resolved"]["shop_limits"]
        assert shop.source["resolved"] == alone | {"shop_limits": limits}
        rule = new_opening(SEED, f"store-{number}")
        assert alone["new_openings"] == (None if rule is None else asdict(rule))
        # With shop_sizes the number of styles goes by the kind of shop and not by the guess. What
        # the owner knows moves only the units, so every place has the shop that it had without it.
        assert number == store_at(index, off).source["index"]
    assert again >= 5


@pytest.mark.parametrize(("place", "was", "now"), [(107, 6, 7), (66, 3, 1)])
def test_without_shop_sizes_a_few_places_get_another_shop(place: int, was: int, now: int) -> None:
    """There the number of styles goes by the guess, and with it what a shoe costs on average.

    So a shop that is close to a line can come to lie on the other side of it. Of the first 128
    places of seed 42 these are the two. The first loses the shop it had, and the second gets one
    that had been passed over before.
    """
    on = replace(ALL, **LIMITS, shop_sizes=False)
    off = replace(on, new_openings=False)
    numbers = [store_at(place, options).source["index"] for options in (off, on)]
    assert numbers == [place + was * AGAIN, place + now * AGAIN]
    line = smallest_year_cents(SEED) / 100
    first = place + min(was, now) * AGAIN
    before, after = (year_dollars(first, options) for options in (off, on))
    assert (before >= line, after >= line) == (was < now, was > now)
    # It is a shop near the line, and the change is small.
    assert abs(after - before) < 0.2 * line


def test_how_few_come_at_first_does_not_make_a_shop_too_small(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A shop is made for the people who come once it is known."""
    options = replace(ALL, **LIMITS)
    ids = [world_store_id(SEED, index, MONDAY, options) for index in range(8)]
    monkeypatch.setattr(assembly, "share_that_knows", lambda *_: 0.0)
    # What was worked out before is remembered, and would hide a change.
    assembly._number_of_the_shop.cache_clear()
    assert [world_store_id(SEED, index, MONDAY, options) for index in range(8)] == ids


# --- In whole stores ---


@pytest.mark.parametrize("options", [OWNERS, ALL], ids=["with owners", "with everything"])
@pytest.mark.parametrize("index", [NEW, EXISTS])
def test_stock_and_money_add_up(index: int, options: WorldOptions) -> None:
    result = lived(index, options, LONG)
    assert result.observed.sales
    the_money_adds_up(result, says(index, options)["opening_cash_cents"])


@pytest.mark.parametrize("index", [NEW, EXISTS])
def test_twice_is_the_same_and_a_shorter_run_is_the_start_of_a_longer_one(index: int) -> None:
    last = MONDAY + (SHORT - 1) * DAY
    one, two = (live(index, ALL, SHORT) for _ in range(2))
    assert one == two
    rows = [rows_of(run, f"store-{index}", last) for run in (one, lived(index, ALL, LONG))]
    # A run can only say who came back for a markdown while it lasted.
    for part in rows:
        part["waiting_shoppers"] = [
            replace(row, came_back_day=None) for row in part["waiting_shoppers"]
        ]
    assert rows[0] == rows[1]


def test_fewer_ask_for_something_in_a_new_shop_and_as_many_in_the_others() -> None:
    def asked(index: int, options: WorldOptions) -> int:
        return len(live(index, options, LONG).hidden.outcomes)

    assert asked(NEW, ON) < asked(NEW, OFF)
    # The owners' habits are the usual ones, so a shop that exists already is the same shop.
    assert rows_of(live(EXISTS, ON, SHORT), f"store-{EXISTS}") == rows_of(
        live(EXISTS, OFF, SHORT), f"store-{EXISTS}"
    )


# --- What is hidden ---


def test_nothing_a_store_can_show_says_that_it_is_new(tmp_path: Path) -> None:
    # Of these three the second is new.
    run_dir = make_dataset(Settings(SEED, 3, SHORT, MONDAY, ALL), "saved", tmp_path / "run")
    said = {"new_openings", "new_opening", *asdict(new_opening(SEED, "store-1"))}
    assert {"come_at_first", "known_after_days", "no_pay_days"} < said
    manifest = (run_dir / "manifest.json").read_text(encoding="utf-8")
    assert all(name in manifest for name in said)
    exported = export_run(run_dir, tmp_path / "export-0")
    files = [*(run_dir / "observed").iterdir(), *(p for p in exported.rglob("*") if p.is_file())]
    assert files
    for path in files:
        content = path.read_bytes()
        names = {*said, "new-opening", "new opening"}
        assert not any(name.encode() in content for name in names), path
        if path.suffix == ".parquet":
            assert not set(pl.read_parquet_schema(path)) & said, path
    assert not set(FEATURE_ALLOWLIST) & said


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2027-09-13"]


def test_the_command_takes_it_and_makes_the_same_files_twice(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    both = [*SMALL_RUN, "--fixed-costs", "--costs-of-sales", "--new-openings"]
    on = parse(both)
    assert on.settings.options == ON
    assert on.run_id == default_run_id(on.settings) and "new-openings" in on.run_id
    with pytest.raises(SystemExit):
        parse([*SMALL_RUN, "--fixed-costs", "--new-openings"])
    assert "It needs costs_of_sales" in capsys.readouterr().err
    # --check-repeat makes the second one in a fresh Python.
    assert main([*both, "--check-repeat", "--out", str(tmp_path)]) == 0
