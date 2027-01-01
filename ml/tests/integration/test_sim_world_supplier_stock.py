"""Suppliers who have none left, with supplier_stock (ml/docs/world/SUPPLIER-STOCK.md).

Without it a cancelled order is a throw of its own, and every shoe can be ordered for ever. With it
a size is sold out at the supplier for weeks, and some shoes are not made any more. The world says
what a supplier has on which day. These tests hold the runtime to its part: such an order is
refused, the store hears it as a row in its own records, the owner goes by that row and by nothing
else, and people want a stopped shoe less and less.
"""

import json
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import asdict, fields, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD, Taken
from test_sim_world_cartons import lived as watched_run
from test_sim_world_quarter import rows_of, units_that_came

from jambo_ml.simulate import assembly, assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.interfaces import NoneToSend, StoreScenario
from jambo_ml.simulate.core.owner_view import OwnerView
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies
from jambo_ml.simulate.export import EXPORTED, EXPORTED_WITH_ROWS, LEFT_OUT, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST, daily_features
from jambo_ml.simulate.observations.observed import ObservedAnswer, ObservedOrder
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import (
    read_manifest,
    read_observed,
    run_fingerprint,
    run_to_disk,
)
from jambo_ml.simulate.world.cartons import carton_offer
from jambo_ml.simulate.world.catalog import Variant
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.supplier_stock import (
    NoneLeft,
    SupplierStock,
    none_left,
    refused,
    still_wanted,
    stops_on,
    supplier_stock,
)
from jambo_ml.simulate.world.supply import Order

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
LONG = 200
STORES = range(4)
FILE = "synthetic_observed_supplier_answers.parquet"

OFF = WorldOptions(on_the_wall=True)
ON = replace(OFF, supplier_stock=True)
# With every setting beside it that is wired. The audit's list can have supplier_stock in it, so
# it is switched off here and not left to the list.
# The stores below were chosen by their numbers, so none of them is drawn again.
# And what goes out months ahead for a season is made for the order, so nobody refuses it.
NOT_AGAIN = {"smallest_shop": False, "largest_shop": False, "season_orders": False}
ALL_BUT = replace(EVERYTHING, **NOT_AGAIN, next_size=True, on_the_wall=True, supplier_stock=False)
ALL = replace(ALL_BUT, supplier_stock=True)
SEASONS = replace(ON, core_styles=True)
CASES = [(ON, index) for index in STORES] + [(ALL, index) for index in STORES]
IDS = [f"{'alone' if options is ON else 'everything'}-{index}" for options, index in CASES]


@lru_cache(maxsize=32)
def scenario_of(index: int, options: WorldOptions = ON, days: int = LONG) -> StoreScenario:
    return world_store(SEED, index, MONDAY, days, options)


@lru_cache(maxsize=16)
def lived(
    index: int, options: WorldOptions = ON, days: int = LONG
) -> tuple[RunResult, tuple[Taken, ...]]:
    """One store's run, and every carton order its owner placed."""
    return watched_run.__wrapped__(index, options, days)


def run(index: int, options: WorldOptions = ON, days: int = LONG) -> RunResult:
    """The same, made again. For a test that changes something first."""
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def shoe(variant_id: str) -> str:
    return variant_id.rpartition("/")[0]


def first_buys(result: RunResult, store_id: str) -> set[str]:
    """The orders that are the first buy of what came during the run, from what became of them."""
    launch = {row.variant_id: row.launch_day for row in result.observed.catalog}
    came = units_that_came(result, store_id)
    brought = {row.order_id for row in result.observed.receipts if came[row.delivery_id]}
    called_off = {
        row.order_id: row.day
        for row in result.observed.receipts
        if row.cancelled_units and row.order_id not in brought
    }
    first: dict[str, str] = {}
    found = set()
    for order in result.observed.purchase_orders:
        if launch[order.variant_id] <= MONDAY:
            continue
        before = first.get(order.variant_id)
        if before is None or called_off.get(before, date.max) <= order.day:
            first[order.variant_id] = order.order_id
            found.add(order.order_id)
    return found


def answer_day(order_id: str, placed: date) -> date:
    (event,) = refused(SEED, Order(order_id, "s/x", placed, 1, Terms(1000)))
    return event.due


def what_the_world_says(
    index: int, options: WorldOptions
) -> dict[str, tuple[ObservedOrder, date, date | None]]:
    """Every order that has to be refused, with the day of the answer and the day that is said.

    From the supplier, the item and the day of the order, and which orders came in one carton.
    """
    result, taken = lived(index, options)
    rows = {row.variant_id: row for row in scenario_of(index, options).demand.rows}
    first = first_buys(result, f"store-{index}")
    none = {}
    for order in result.observed.purchase_orders:
        row = rows[order.variant_id]
        said = none_left(SEED, supplier_stock(SEED, row.supplier_id), row, order.day)
        if said is not None and order.order_id not in first:
            none[order.order_id] = order, answer_day(order.order_id, order.day), said.back
    by_id = {order.order_id: order for order in result.observed.purchase_orders}
    for carton in taken:
        names = [f"{carton.day}/{variant_id}" for variant_id, _ in carton.quote.offer.contents]
        if none.keys() & set(names):
            # One box and one email. What the supplier does have, it had on the day of the order.
            day = answer_day(names[0], carton.day)
            for name in names:
                back = none[name][2] if name in none else carton.day
                none[name] = by_id[name], day, back
    return none


# --- Switched off, and what it cannot do without ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().supplier_stock is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    assert not (run_dir / "observed" / FILE).exists()
    assert f"observed/{FILE}" not in read_manifest(run_dir)["tables"]
    assert read_observed(run_dir).supplier_answers == ()
    assert "refused" not in measure_run(run_dir).to_markdown()


def test_without_it_nobody_is_asked_what_a_supplier_has(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked what a supplier has")

    for name in ("none_left", "refused"):
        monkeypatch.setattr(assembly_back_office, name, never)
    result = run(0, OFF, 60)
    assert result.observed.purchase_orders
    assert result.observed.supplier_answers == ()


def test_it_is_refused_without_on_the_wall() -> None:
    with pytest.raises(ValueError, match=r"^supplier_stock is about .*on_the_wall"):
        WorldOptions(supplier_stock=True)
    with pytest.raises(ValueError, match="on_the_wall"):
        replace(ON, on_the_wall=False)


# --- Written down ---


@pytest.mark.parametrize(("off", "on"), [(OFF, ON), (ALL_BUT, ALL)], ids=["alone", "everything"])
def test_the_manifest_has_the_suppliers_numbers_and_what_was_stopped(
    off: WorldOptions, on: WorldOptions
) -> None:
    stopped = 0
    for index in range(8):
        scenario = scenario_of(index, on)
        says = scenario.source["resolved"]
        without = scenario_of(index, off).source["resolved"]
        assert says == without | {"supplier_stock": says["supplier_stock"]}
        rows = scenario.demand.rows
        assert says["supplier_stock"]["suppliers"] == {
            name: asdict(supplier_stock(SEED, name)) for name in {row.supplier_id for row in rows}
        }
        days = {
            (row.style_id, row.color): stops_on(SEED, supplier_stock(SEED, row.supplier_id), row)
            for row in rows
        }
        last = MONDAY + (LONG - 1) * DAY
        assert says["supplier_stock"]["stopped"] == [
            [*item, day.isoformat()]
            for item, day in sorted(days.items())
            if day is not None and day <= last
        ]
        stopped += len(says["supplier_stock"]["stopped"])
    assert stopped > 8
    json.dumps(says)


def test_a_supplier_is_the_same_in_every_store() -> None:
    seen: dict[str, list[dict[str, float]]] = defaultdict(list)
    for index in STORES:
        says = scenario_of(index).source["resolved"]["supplier_stock"]["suppliers"]
        for name, numbers in says.items():
            seen[name].append(numbers)
    shared = [numbers for numbers in seen.values() if len(numbers) > 1]
    assert shared
    assert all(numbers == [numbers[0]] * len(numbers) for numbers in shared)


# --- Which orders are refused ---


@pytest.mark.parametrize(("options", "index"), CASES, ids=IDS)
def test_every_refusal_goes_by_the_supplier_the_item_and_the_day(
    options: WorldOptions, index: int
) -> None:
    result, _ = lived(index, options)
    last = result.observed.cash[-1].day
    expected = {
        name: (order.variant_id, day, back)
        for name, (order, day, back) in what_the_world_says(index, options).items()
        if day <= last
    }
    assert expected
    answers = result.observed.supplier_answers
    assert len({row.order_id for row in answers}) == len(answers)
    assert {
        row.order_id: (row.variant_id, row.day, row.more_from_day) for row in answers
    } == expected


@pytest.mark.parametrize(("options", "index"), CASES, ids=IDS)
def test_a_refused_order_is_called_off_within_five_days_and_nothing_ever_comes(
    options: WorldOptions, index: int
) -> None:
    result, _ = lived(index, options)
    orders = {row.order_id: row for row in result.observed.purchase_orders}
    receipts = defaultdict(list)
    for row in result.observed.receipts:
        receipts[row.order_id].append(row)
    billed = " ".join(row.reference for row in result.observed.postings)
    for answer in result.observed.supplier_answers:
        order = orders[answer.order_id]
        (seen,) = receipts[answer.order_id]
        assert DAY <= answer.day - order.day <= 5 * DAY
        assert (seen.received_units, seen.cancelled_units) == (0, order.units)
        # It is the same message as the cancellation, so it has the number of that row. A number of
        # its own would leave a gap in an export, which does not have this table.
        shared = ("run_id", "store_id", "event_id", "sequence", "at", "available_at", "day")
        assert all(getattr(answer, name) == getattr(seen, name) for name in shared)
        assert answer.variant_id == seen.variant_id == order.variant_id
        assert f"/receipt/{seen.delivery_id}" not in billed
    assert reconcile(result.observed, result.hidden) == ()


def test_a_first_buy_is_never_refused_but_in_a_carton() -> None:
    seen = 0
    for options, index in CASES:
        result, taken = lived(index, options)
        first = first_buys(result, f"store-{index}")
        in_cartons = {f"{one.day}/{name}" for one in taken for name in one.quote.quantities}
        assert not first & {r.order_id for r in result.observed.supplier_answers} - in_cartons
        seen += len(first)
    assert seen > 50


def test_when_there_is_never_any_only_the_first_buys_come(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(assembly_back_office, "none_left", lambda *_: NoneLeft(None))
    result = run(2, ON, 120)
    first = first_buys(result, "store-2")
    refused_ids = {row.order_id for row in result.observed.supplier_answers}
    others = [r for r in result.observed.purchase_orders if r.order_id not in first]
    assert first and refused_ids
    assert {row.order_id for row in result.observed.receipts if row.received_units} <= first
    assert refused_ids == {
        row.order_id
        for row in others
        if answer_day(row.order_id, row.day) <= result.observed.cash[-1].day
    }


# --- What the owner does with the answer ---


@pytest.mark.parametrize(("options", "index"), CASES, ids=IDS)
def test_the_owner_goes_by_the_answer(options: WorldOptions, index: int) -> None:
    """From the store's own records alone: nothing here reads a hidden row."""
    observed = lived(index, options)[0].observed
    until: dict[str, date] = {}
    never: set[str] = set()
    answers = defaultdict(list)
    for row in observed.supplier_answers:
        answers[row.day].append(row)
    orders = defaultdict(list)
    for row in observed.purchase_orders:
        orders[row.day].append(row)
    for day in (row.day for row in observed.cash):
        for row in answers[day]:
            if row.more_from_day is None:
                never.add(shoe(row.variant_id))
            else:
                until[row.variant_id] = max(row.more_from_day, until.get(row.variant_id, day))
        for order in orders[day]:
            assert shoe(order.variant_id) not in never
            assert until.get(order.variant_id, day) <= day
    assert until


def test_the_owner_orders_again_from_the_day_that_was_said() -> None:
    again = on_the_day = 0
    for index in STORES:
        observed = lived(index)[0].observed
        for answer in observed.supplier_answers:
            days = [
                row.day
                for row in observed.purchase_orders
                if row.variant_id == answer.variant_id and row.day >= answer.day
            ]
            if answer.more_from_day is not None and days:
                again += 1
                on_the_day += min(days) == answer.more_from_day
    assert again > 10
    assert on_the_day


def with_answers(monkeypatch: pytest.MonkeyPatch, change: object) -> None:
    """Let the owner read something else than what is in the records."""
    really = OwnerView.answers_on
    monkeypatch.setattr(OwnerView, "answers_on", lambda view, day: tuple(change(really(view, day))))


def test_an_owner_who_reads_no_answer_asks_again_at_once(monkeypatch: pytest.MonkeyPatch) -> None:
    """So nothing but the row holds the owner back."""
    with_answers(monkeypatch, lambda rows: ())
    observed = run(1).observed
    in_vain = [
        (answer, order)
        for answer in observed.supplier_answers
        for order in observed.purchase_orders
        if order.variant_id == answer.variant_id
        and answer.day <= order.day < (answer.more_from_day or date.max)
    ]
    assert in_vain


def test_an_owner_believes_the_row_and_not_the_supplier(monkeypatch: pytest.MonkeyPatch) -> None:
    def later(rows: tuple[ObservedAnswer, ...]) -> list[ObservedAnswer]:
        return [
            row if row.more_from_day is None else replace(row, more_from_day=row.day + 60 * DAY)
            for row in rows
        ]

    with_answers(monkeypatch, later)
    observed = run(1).observed
    told = [row for row in observed.supplier_answers if row.more_from_day is not None]
    assert told
    for answer in told:
        for order in observed.purchase_orders:
            if order.variant_id == answer.variant_id:
                assert not answer.day <= order.day < answer.day + 60 * DAY


def test_until_the_answer_is_there_nobody_can_tell_what_it_will_be(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    result, _ = lived(1)
    first = min(row.day for row in result.observed.supplier_answers)
    assert first > MONDAY + DAY

    def never(*about: object) -> NoneLeft | None:
        return None if none_left(*about) is None else NoneLeft(None)

    monkeypatch.setattr(assembly_back_office, "none_left", never)
    other = run(1)
    eve = first - DAY
    # The hidden plans too: what the supplier will say is in no table before it says it.
    assert rows_of(other, "store-1", eve) == rows_of(result, "store-1", eve)
    assert rows_of(other, "store-1", None) != rows_of(result, "store-1", None)


@pytest.mark.parametrize("rule", ["last_month", "weeks_of_stock"])
def test_a_simple_rule_goes_by_the_answer_too(rule: str) -> None:
    observed = run(1, replace(ON, buying_rule=rule)).observed
    assert observed.supplier_answers
    for answer in observed.supplier_answers:
        for order in observed.purchase_orders:
            if order.day < answer.day:
                continue
            if answer.more_from_day is None:
                assert shoe(order.variant_id) != shoe(answer.variant_id)
            elif order.variant_id == answer.variant_id:
                assert order.day >= answer.more_from_day


# --- Cartons ---


def a_carton(monkeypatch: pytest.MonkeyPatch, launched: date) -> tuple[WorldBackOffice, list, date]:
    """An owner who orders one carton tonight. The supplier has none of its first size."""
    office = scenario_of(0, replace(ON, cartons=True)).back_office.fresh()
    offer = next(
        offer
        for name, offer in sorted(office.carton_offers.items())
        if len(offer.contents) > 2 and (office._row[name].launch > MONDAY) == (launched > MONDAY)
    )
    gone, back = offer.contents[0][0], MONDAY + 40 * DAY

    def says(seed: int, rule: SupplierStock, row: Variant, day: date) -> NoneLeft | None:
        return NoneLeft(back) if row.variant_id == gone else None

    monkeypatch.setattr(assembly_back_office, "none_left", says)
    if launched > MONDAY:
        # The other sizes were never bought, and this one was.
        office._first_buy[gone] = "before"
    quote = offer.quote(offer.minimum_cartons)
    placed = office._place_cartons(quote, MONDAY, quote.total_cents)
    return office, placed, back


@pytest.mark.parametrize("launched", [MONDAY, MONDAY + 30 * DAY], ids=["refills", "first buys"])
def test_a_carton_with_one_such_size_is_refused_whole(
    monkeypatch: pytest.MonkeyPatch, launched: date
) -> None:
    office, placed, back = a_carton(monkeypatch, launched)
    assert len(placed) > 2
    days = set()
    for order, schedule in placed:
        (event,) = schedule
        assert (event.event_id, event.received) == (f"{order.order_id}/final", 0)
        assert event.cancelled == order.units
        days.add(event.due_day)
    (day,) = days  # one email
    assert DAY <= day - MONDAY <= 5 * DAY
    said = {
        event.variant_id: office._settle(order, event_, day)
        for order, event_ in office._coming.pop(day)
        for event in [order]
    }
    gone = placed[0][0].variant_id
    assert said.pop(gone).answer == NoneToSend(back)
    # What the supplier does have can be ordered by itself at once.
    assert {delivery.answer for delivery in said.values()} == {NoneToSend(MONDAY)}
    if launched > MONDAY:
        # Nothing came of these first buys, so each is still to be made.
        assert not office._first_buy.keys() & said.keys()


def test_in_a_run_a_refused_carton_is_one_answer_for_all_its_sizes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Almost every carton is a first buy. So here they are cheap, and no run lasts to the next."""
    always = SupplierStock(runs_out=1.0, stops_a_year=0.0, half_life_days=100.0)
    monkeypatch.setattr(assembly, "supplier_stock", lambda *_: always)
    monkeypatch.setattr(
        assembly_back_office,
        "carton_offer",
        lambda *about: replace(offer := carton_offer(*about), unit_cents=offer.unit_cents // 2),
    )
    whole = part = 0
    for index in (0, 6, 10):
        result, taken = watched_run.__wrapped__(index, replace(ON, cartons=True), LONG)
        answers = {row.order_id: row for row in result.observed.supplier_answers}
        assert reconcile(result.observed, result.hidden) == ()
        for carton in taken:
            names = [f"{carton.day}/{variant}" for variant in carton.quote.quantities]
            said = [answers[name] for name in names if name in answers]
            if said:
                whole += 1
                assert len(said) == len(names)
                assert len({row.day for row in said}) == 1
                assert max(row.more_from_day for row in said) > carton.day
                part += min(row.more_from_day for row in said) == carton.day
            # Nobody orders a carton with a size in it of which they have heard that it is gone.
            for row in answers.values():
                if row.variant_id in carton.quote.quantities and row.day <= carton.day:
                    assert row.more_from_day <= carton.day
    assert whole and part


def test_an_ordinary_carton_comes_as_ever(monkeypatch: pytest.MonkeyPatch) -> None:
    placed = []
    for options in (replace(OFF, cartons=True), replace(ON, cartons=True)):
        office = scenario_of(0, options).back_office.fresh()
        monkeypatch.setattr(assembly_back_office, "none_left", lambda *_: None)
        offer = next(o for _, o in sorted(office.carton_offers.items()) if len(o.contents) > 2)
        quote = offer.quote(offer.minimum_cartons)
        placed.append(office._place_cartons(quote, MONDAY, quote.total_cents))
    assert placed[0] == placed[1]


# --- With core styles ---


def test_a_refused_buy_for_a_season_is_made_again_on_the_day_that_was_said(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    back = MONDAY + 50 * DAY
    for_a_season: set[str] = set()
    due: dict[date, set[str]] = {}
    expect, ask = WorldBackOffice._expect, WorldBackOffice._ask_the_world

    def expects(office: WorldBackOffice, order: Order, schedule: object) -> object:
        if order.variant_id in office._season_due:
            for_a_season.add(order.order_id)
        return expect(office, order, schedule)

    def asks(office: WorldBackOffice, today: date, lines: list, *rest: object) -> object:
        decided = ask(office, today, lines, *rest)
        wanted = {name for name, units in decided.season_wants if units}
        due[today] = wanted & {line.visible.variant_id for line in lines if line.season}
        return decided

    def none_before(seed: int, rule: SupplierStock, row: Variant, day: date) -> NoneLeft | None:
        return NoneLeft(back) if day < back else None

    monkeypatch.setattr(WorldBackOffice, "_expect", expects)
    monkeypatch.setattr(WorldBackOffice, "_ask_the_world", asks)
    monkeypatch.setattr(assembly_back_office, "none_left", none_before)
    made_again = 0
    for index in STORES:
        for_a_season.clear()
        due.clear()
        result = run(index, SEASONS, 60)
        heard = {row.order_id: row for row in result.observed.supplier_answers}
        orders = {row.order_id: row for row in result.observed.purchase_orders}
        no_money = {row.variant_id for row in result.hidden.deferred_orders if row.day == back}
        for name in for_a_season & heard.keys():
            variant = heard[name].variant_id
            # Not in between, and on that day if the season is long enough and the money is there.
            assert not any(variant in due[day] for day in due if heard[name].day <= day < back)
            if variant in due[back] - no_money:
                assert f"{back}/{variant}" in orders
                made_again += 1
    assert made_again


# --- What people want ---


@pytest.mark.parametrize("seasons", [False, True], ids=["no seasons", "core styles"])
def test_a_stopped_shoe_is_wanted_less_from_that_day_on_and_nothing_else_is(seasons: bool) -> None:
    on, off = (replace(options, core_styles=seasons, price_replay=True) for options in (ON, OFF))
    lower = 0
    for index in STORES:
        now, was = (scenario_of(index, options).demand for options in (on, off))
        rows = {row.variant_id: row for row in now.rows}
        for number in range(0, LONG, 20):
            day = MONDAY + number * DAY
            for menu, before in zip(
                now._prepare(day, {}).menus, was._prepare(day, {}).menus, strict=True
            ):
                # As many people ask for something. They want something else.
                assert menu.conversion == pytest.approx(before.conversion)
                assert [name for name, _ in menu.wanted()] == [name for name, _ in before.wanted()]
                for (name, wanted), (_, usual) in zip(menu.wanted(), before.wanted(), strict=True):
                    row = rows[name]
                    rule = supplier_stock(SEED, row.supplier_id)
                    share = still_wanted(SEED, rule, row, day)
                    stops = stops_on(SEED, rule, row)
                    assert (share < 1) == (stops is not None and day > stops)
                    assert wanted == pytest.approx(share * usual)
                    lower += share < 1
    assert lower


def test_what_people_want_does_not_go_by_what_the_owner_buys() -> None:
    owner, simple, nobody = (
        scenario_of(1, options, 60)
        for options in (ON, replace(ON, buying_rule="last_month"), replace(ON, buying=False))
    )
    for day in business_days(owner.store, MONDAY, 60):
        wanted = owner.demand.requests_for(day, {})
        assert simple.demand.requests_for(day, {}) == wanted
        assert nobody.demand.requests_for(day, {}) == wanted


# --- The same world every time ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "everything"])
def test_a_shorter_run_is_the_start_of_a_longer_one(options: WorldOptions) -> None:
    long, short = lived(1, options)[0], run(1, options, 120)
    last = MONDAY + 119 * DAY
    assert short.observed.supplier_answers
    assert rows_of(short, "store-1", last) == rows_of(long, "store-1", last)


def test_fewer_stores_are_those_stores_of_a_bigger_run_and_two_runs_are_the_same(
    tmp_path: Path,
) -> None:
    few, many = (
        read_observed(make_dataset(Settings(SEED, stores, 100, MONDAY, ON), "run", tmp_path / name))
        for name, stores in (("few", 2), ("many", 4))
    )
    assert few.supplier_answers
    for index in range(2):
        assert few.for_store(f"store-{index}") == many.for_store(f"store-{index}")
    again = make_dataset(Settings(SEED, 2, 100, MONDAY, ON), "run", tmp_path / "again")
    assert run_fingerprint(again) == run_fingerprint(tmp_path / "few" / "run")


# --- Who is told, and who is not ---


@pytest.fixture(scope="module")
def run_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Two stores with every setting on, saved."""
    scenarios = [scenario_of(index, ALL) for index in (0, 1)]
    root = tmp_path_factory.mktemp("runs")
    return run_to_disk(run_id="on", seed=SEED, scenarios=scenarios, root=root)


def test_the_answers_are_saved_and_read_back(run_dir: Path) -> None:
    rows = read_observed(run_dir).supplier_answers
    expected = [r for index in (0, 1) for r in lived(index, ALL)[0].observed.supplier_answers]
    assert [replace(row, run_id="run-1") for row in rows] == expected
    assert read_manifest(run_dir)["tables"][f"observed/{FILE}"] == len(rows) > 0
    assert {field.name for field in fields(ObservedAnswer)} == {
        *("run_id", "store_id", "event_id", "sequence", "at", "available_at", "day"),
        *("order_id", "variant_id", "more_from_day"),
    }


def numbers_in(value: object) -> set[float]:
    if isinstance(value, Mapping):
        value = list(value.values())
    if isinstance(value, list):
        return set().union(*map(numbers_in, value))
    return {value} if isinstance(value, float) else set()


def test_an_export_has_the_answers_and_no_feature_does(run_dir: Path, tmp_path: Path) -> None:
    exported = export_run(run_dir, tmp_path / "export")
    columns = {field.name for field in fields(ObservedAnswer)}
    assert set(EXPORTED_WITH_ROWS["supplier_answers"]) == columns - set(
        LEFT_OUT["supplier_answers"]
    )
    assert LEFT_OUT["supplier_answers"] == ("run_id",)
    told = pl.read_parquet(exported / "observed" / FILE)
    boxes = pl.read_parquet(exported / "observed" / "synthetic_observed_receipts.parquet")
    assert told.height == len(read_observed(run_dir).supplier_answers) > 0
    # An answer and the line that takes the order off are one piece of news with one number.
    assert told.join(boxes, on=["store_id", "event_id", "sequence"], how="anti").is_empty()
    for table, columns in EXPORTED.items():
        assert "more_from_day" not in columns
        path = exported / "observed" / f"synthetic_observed_{table}.parquet"
        assert pl.read_parquet(path).columns == list(columns)
    # The numbers of the rows have no gap where an answer was.
    there = {path.stem.removeprefix("synthetic_observed_") for path in exported.rglob("*.parquet")}
    listed = [*EXPORTED, *(table for table in EXPORTED_WITH_ROWS if table in there)]
    unnumbered = ("opening_stock", "stores", "store_days", "supplier_answers")
    numbered = [t for t in listed if t not in unnumbered]
    for store_id in ("store-0", "store-1"):
        found = []
        for table in numbered:
            rows = pl.read_parquet(exported / "observed" / f"synthetic_observed_{table}.parquet")
            found += rows.filter(pl.col("store_id") == store_id)["sequence"].to_list()
        assert sorted(found) == list(range(1, len(found) + 1))
    # A forecast has the four columns it had, and the answers do not change one of them.
    assert FEATURE_ALLOWLIST == ("units_sold", "paid_cents", "adjustment_units", "recorded_units")
    log = lived(1, ALL)[0].observed
    cutoff = log.cash[-1].at
    assert daily_features(log, cutoff) == daily_features(replace(log, supplier_answers=()), cutoff)


def test_nothing_of_the_draw_is_in_an_observed_row(run_dir: Path) -> None:
    drawn = set()
    for store in read_manifest(run_dir)["scenario"]["stores"]:
        drawn |= numbers_in(store["source"]["resolved"]["supplier_stock"])
    assert len(drawn) >= 3
    own = {"runs_out", "stops_a_year", "half_life_days", "stopped", "stops"}
    for path in (run_dir / "observed").iterdir():
        table = pl.read_parquet(path)
        assert not own & set(table.columns), path
        for column in table.select(pl.col(pl.Float64)).columns:
            assert not drawn & set(table[column].to_list()), path


def test_the_report_counts_what_was_refused_and_stopped(run_dir: Path) -> None:
    measured = measure_run(run_dir)
    answers = read_observed(run_dir).supplier_answers
    never = [row for row in answers if row.more_from_day is None]
    assert measured.observed.orders_refused == len(answers)
    assert measured.observed.orders_refused_for_good == len(never) > 0
    assert measured.observed.shoes_not_made_any_more == len(
        {(row.store_id, shoe(row.variant_id)) for row in never}
    )
    stopped = sum(
        len(store["source"]["resolved"]["supplier_stock"]["stopped"])
        for store in read_manifest(run_dir)["scenario"]["stores"]
    )
    assert measured.hidden.shoes_stopped == stopped
    text = measured.to_markdown()
    for name in ("Order lines refused", "Refused for good", "Shoes that a supplier stopped"):
        assert f"| {name}" in text


# --- The command and those who read the run ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it(tmp_path: Path) -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--on-the-wall", "--supplier-stock"])
    assert on.settings.options == ON
    name = f"{default_run_id(usual.settings)}-with-on-the-wall-with-supplier-stock"
    assert sorted(on.run_id.split("-")) == sorted(name.split("-"))
    flags = ["--on-the-wall", "--supplier-stock", "--check-repeat", "--out", str(tmp_path)]
    assert main([*SMALL_RUN, *flags]) == 0


def test_the_policy_table_takes_such_runs(tmp_path: Path) -> None:
    """What each supplier has stays equal between two owners, and so does who sets out."""
    runs = []
    for rule in ("owner", "last_month"):
        scenario = scenario_of(1, replace(ON, buying_rule=rule), 90)
        runs.append(run_to_disk(run_id=rule, seed=SEED, scenarios=[scenario], root=tmp_path))
    table = compare_policies(runs)
    assert table.settings == ("on_the_wall",)
    assert table.stores_with_other_products == 0
    ((owner, last_month),) = table.currencies.values()
    assert min(owner.requests, last_month.requests) > 0
