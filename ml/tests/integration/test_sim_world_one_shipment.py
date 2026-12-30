"""What is ordered from a supplier on one evening comes in one box (ml/docs/world/SHIPMENTS.md).

The world has the rule (world/shipments.py, used by world/network.py). These tests hold the runtime
to its part: every order that is placed goes by it, what is ordered on one evening comes together
and a rest in one later box, the luck of a single size stays what it was apart from weekends, the
money and the stock still add up, nothing that a store can show says how a supplier sends its goods,
and with the setting off nothing moves.
"""

import json
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import asdict, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path
from statistics import mean

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import WrittenView, days_from, rows_of

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.interfaces import PlannedDelivery
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world import shipments
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.network import deliveries
from jambo_ml.simulate.world.order_days import OrderDays
from jambo_ml.simulate.world.shipments import APART, NO_BOX_ON, Ships, ships
from jambo_ml.simulate.world.supplier_habits import supplier_habits
from jambo_ml.simulate.world.supply import Order

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
LONG, SHORT = 150, 60
SATURDAY, SUNDAY = 5, 6

# Suppliers with habits of their own, and owners who order from a brand on one evening.
OFF = WorldOptions(supplier_habits=True, owner_habits=True, order_days=True)
ON = replace(OFF, one_shipment=True)
# Every setting that is wired. The audit's list can have this one in it one day, so it is switched
# off here and not left to the list. With the shop limits a store can be drawn again and has
# another number then, and these tests ask for stores by their number.
ALL_BUT = replace(
    EVERYTHING,
    order_days=True,
    one_shipment=False,
    supplier_kinds=False,  # it cannot be on without one_shipment
    smallest_shop=False,
    largest_shop=False,
)
ALL = replace(ALL_BUT, one_shipment=True)
BOTH, IDS = [ON, ALL], ["alone", "with everything"]


def live(index: int, options: WorldOptions = ON, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=32)(live)


# --- Switched off, or with nothing to work on ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().one_shipment is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD


def test_switched_off_nobody_draws_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked how a supplier sends its goods")

    monkeypatch.setattr(shipments, "ships", never)
    monkeypatch.setattr(assembly_back_office, "ships", never)
    for options in (WorldOptions(), OFF, ALL_BUT):
        assert "one_shipment" not in world_store(SEED, 0, MONDAY, 1, options).source["resolved"]
        live(0, options, 30)


def test_without_an_owner_nothing_is_ordered_and_it_changes_nothing() -> None:
    nobody = replace(OFF, buying=False)
    on = replace(nobody, one_shipment=True)
    assert rows_of(live(0, on, SHORT), "store-0") == rows_of(live(0, nobody, SHORT), "store-0")
    assert "one_shipment" not in world_store(SEED, 0, MONDAY, 1, on).source["resolved"]


def test_it_goes_by_the_habits_of_the_suppliers_so_it_needs_them() -> None:
    with pytest.raises(ValueError, match="one_shipment is about .* It needs supplier_habits"):
        WorldOptions(one_shipment=True)


# --- Written down ---


@pytest.mark.parametrize("options", [OFF, ALL_BUT], ids=IDS)
def test_the_manifest_has_the_way_of_each_supplier_and_nothing_else_moves(
    options: WorldOptions,
) -> None:
    apart, no_box = set(), set()
    for index in range(20):
        off = world_store(SEED, index, MONDAY, 1, options).source["resolved"]
        on = world_store(SEED, index, MONDAY, 1, replace(options, one_shipment=True)).source
        drawn = {name: ships(SEED, name) for name in off["supplier_habits"]}
        says = {
            name: {"apart": rule.apart, "no_box_on": list(rule.no_box_on)}
            for name, rule in drawn.items()
        }
        assert on["resolved"] == off | {"one_shipment": says}
        apart |= {rule.apart > 0 for rule in drawn.values()}
        no_box |= {rule.no_box_on for rule in drawn.values()}
    if options == ALL_BUT:  # with many_suppliers there are enough of them to see every way
        assert apart == {True, False} and no_box == NO_BOX_ON.keys()
    assert json.loads(json.dumps(on["resolved"]["one_shipment"])) == says


# --- By hand ---

STORE = business(SEED, 1)
NAMES = [f"brand-{n}" for n in range(200)]


def brands(count: int, *, apart: bool, no_box_on: tuple[int, ...]) -> list[str]:
    """The first brands that send a part of the sizes apart or not, and nothing on these days."""
    fit = [
        name
        for name in NAMES
        if bool(ships(SEED, name).apart) == apart and ships(SEED, name).no_box_on == no_box_on
    ]
    assert len(fit) >= count
    return fit[:count]


def shoes(names: Sequence[str]) -> tuple[Variant, ...]:
    """Eight sizes from each of these brands."""
    rows = catalog(SEED, STORE, MONDAY)[: 8 * len(names)]
    assert len(rows) == 8 * len(names)
    return tuple(
        replace(
            row,
            supplier_id=names[n % len(names)],
            launch=MONDAY,
            cost_cents=1000,
            price_cents=2600,
        )
        for n, row in enumerate(rows)
    )


def office_of(rows: Sequence[Variant], **changes: object) -> WorldBackOffice:
    return WorldBackOffice(
        seed=SEED, store_id=STORE.store_id, currency=STORE.currency, first_day=MONDAY, rows=rows,
        opening_cash=10**9, markdowns=False, campaigns=False, supplier_habits=True, **changes,
    )  # fmt: skip


type Plans = dict[str, list[PlannedDelivery]]


def by_hand(
    monkeypatch: pytest.MonkeyPatch, names: Sequence[str], **changes: object
) -> dict[tuple[str, date], Plans]:
    """Of each brand and evening the plan for every size on the order. All brands on one evening.

    Every shelf is empty on every evening and nothing is on its way, so nearly all is ordered.
    """
    rule = OrderDays("one evening", 14)
    monkeypatch.setattr(assembly_back_office, "order_days", lambda *_: rule)
    rows = shoes(names)
    office = office_of(rows, order_days=True, **changes)
    sold = {(row.variant_id, MONDAY + n * DAY): 1 for row in rows for n in range(-28, 140, 7)}
    found: dict[tuple[str, date], Plans] = defaultdict(dict)
    for day in days_from(MONDAY, 140):
        past = {key: units for key, units in sold.items() if key[1] <= day.day}
        evening = office.evening(day, WrittenView({}, past))
        plans: Plans = defaultdict(list)
        for event in evening.planned:
            plans[event.order_id].append(event)
        for order in evening.orders:
            found[order.supplier_id, day.day][order.order_id] = plans[order.order_id]
        # What is on its way would keep the owner from ordering more.
        office.book._outstanding.clear()
    # Now and then the owner's own hand leaves one out.
    assert len(found) >= 9 * len(names) and min(map(len, found.values())) >= 5
    return found


def first_days(plans: Plans) -> set[date]:
    return {events[0].due_day for events in plans.values()}


def rest_days(plans: Plans) -> set[date]:
    return {events[1].due_day for events in plans.values() if len(events) == 2}


def test_what_is_ordered_on_one_evening_comes_on_one_day_and_the_rest_in_one_later_box(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    names = brands(4, apart=False, no_box_on=(SATURDAY, SUNDAY))
    before = by_hand(monkeypatch, names)
    now = by_hand(monkeypatch, names, one_shipment=True)
    # The owner orders the same on the same evenings. Only what the supplier does is another.
    assert {key: plans.keys() for key, plans in now.items()} == {
        key: plans.keys() for key, plans in before.items()
    }
    for plans in now.values():
        (first,) = first_days(plans)
        rests = rest_days(plans)
        assert len(rests) <= 1 and all(rest > first for rest in rests)
        assert all(day.weekday() not in (SATURDAY, SUNDAY) for day in {first} | rests)
    assert any(rest_days(plans) for plans in now.values())
    # Without it each size has a day of its own: an order comes on more than two days on average.
    assert mean(len(first_days(plans)) for plans in before.values()) > 2
    assert any(len(rest_days(plans)) > 1 for plans in before.values())
    assert {day.weekday() for p in before.values() for day in first_days(p)} == set(range(7))


def test_a_supplier_with_a_second_warehouse_sends_some_sizes_apart(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    names = brands(4, apart=True, no_box_on=(SATURDAY, SUNDAY))
    found = by_hand(monkeypatch, names, one_shipment=True)
    several = [plans for plans in found.values() if len(first_days(plans)) > 1]
    assert 0 < len(several) < len(found)
    # And never more of them than such a supplier does: the others are in the big box.
    boxes = [Counter(events[0].due_day for events in plans.values()) for plans in found.values()]
    in_the_big_one = sum(box.most_common(1)[0][1] for box in boxes)
    share = 1 - in_the_big_one / sum(box.total() for box in boxes)
    assert share < APART[1]


def plans_of(
    monkeypatch: pytest.MonkeyPatch, brand: str, *, one_shipment: bool, evenings: int = 4000
) -> dict[date, list[PlannedDelivery]]:
    """One size, ordered on every evening, from a supplier that is never in trouble.

    A bad fortnight is shared by all the orders in it, so with one the evenings would not each
    have a luck of their own.
    """
    own = replace(supplier_habits(SEED, brand), trouble_probability=0.0)
    monkeypatch.setattr(assembly_back_office, "supplier_habits", lambda *_: own)
    (row, *_) = shoes([brand])
    office = office_of([row], one_shipment=one_shipment)
    terms = office.terms[row.variant_id]
    units = max(terms.pack, terms.minimum) * 4
    found = {}
    for n in range(evenings):
        day = MONDAY + n * DAY
        placed = office._place(Order(f"{row.variant_id}/{day}", row.variant_id, day, units, terms))
        found[day] = placed[1]
    return found


def test_the_luck_of_a_single_size_stays_what_it_was_when_boxes_come_on_every_day(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    (brand,) = brands(1, apart=False, no_box_on=())
    lead = supplier_habits(SEED, brand).lead_days

    def odds(one_shipment: bool) -> dict[str, float]:
        plans = plans_of(monkeypatch, brand, one_shipment=one_shipment)
        late = [(events[0].due_day - day).days - lead for day, events in plans.items()]
        count = len(plans)
        return {
            "late": sum(x > 0 for x in late) / count,
            "more than two days late": sum(x > 2 for x in late) / count,
            "early": sum(x < 0 for x in late) / count,
            "two boxes": sum(len(events) == 2 for events in plans.values()) / count,
            "something never comes": sum(events[-1].cancelled > 0 for events in plans.values())
            / count,
        }

    before, now = odds(False), odds(True)
    assert now == pytest.approx(before, abs=0.03)
    assert now != before and 0 < before["late"] < 1


def test_a_box_that_would_have_come_on_a_weekend_comes_on_the_friday_or_the_monday(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    (brand,) = brands(1, apart=False, no_box_on=())
    every_day = plans_of(monkeypatch, brand, one_shipment=True, evenings=700)
    no_weekends = Ships(0.0, (SATURDAY, SUNDAY))
    monkeypatch.setattr(shipments, "ships", lambda *_: no_weekends)
    working_days = plans_of(monkeypatch, brand, one_shipment=True, evenings=700)
    moved: Counter[int] = Counter()
    for day, events in every_day.items():
        was, now = events[0].due_day, working_days[day][0].due_day
        to = {SATURDAY: was - DAY, SUNDAY: was + DAY}.get(was.weekday(), was)
        # A Friday that is the evening of the order itself is no day for its box.
        assert now == (to if to > day else to + 3 * DAY)
        moved[(now - was).days] += 1
    assert moved[-1] > 50 and moved[1] > 50 and moved[0] > 400


# --- In whole stores ---


def placed_with(result: RunResult) -> dict[tuple[str, date], list[str]]:
    """The orders of each evening from each supplier."""
    found: dict[tuple[str, date], list[str]] = defaultdict(list)
    for row in result.observed.purchase_orders:
        found[row.supplier_id, row.day].append(row.order_id)
    return found


def plans_in(result: RunResult) -> Mapping[str, list[tuple[str, date, int, int]]]:
    found: dict[str, list[tuple[str, date, int, int]]] = defaultdict(list)
    for row in result.hidden.delivery_plans:
        found[row.order_id].append(
            (row.delivery_id, row.arrives_day, row.units_to_receive, row.units_to_cancel)
        )
    return found


@pytest.mark.parametrize("index", [0, 1])
def test_every_order_of_a_store_travels_as_the_world_says(index: int) -> None:
    result, scenario = lived(index), world_store(SEED, index, MONDAY, LONG, ON)
    plans, terms = plans_in(result), scenario.back_office.terms
    assert len(result.observed.purchase_orders) > 100
    for row in result.observed.purchase_orders:
        order = Order(row.order_id, row.variant_id, row.day, row.units, terms[row.variant_id])
        habits = supplier_habits(SEED, row.supplier_id)
        events = deliveries(SEED, row.supplier_id, order, habits=habits, one_shipment=True)
        assert plans[row.order_id] == [(e.event_id, e.due, e.received, e.cancelled) for e in events]


@pytest.mark.parametrize("index", [0, 1])
def test_in_the_receipts_of_a_store_the_sizes_of_an_order_come_together(index: int) -> None:
    """Of orders with four sizes or more that came, by the first day that each brought something."""

    def days(result: RunResult) -> list[int]:
        came: dict[str, date] = {}
        for row in sorted(result.observed.receipts, key=lambda row: row.at):
            if row.received_units:
                came.setdefault(row.order_id, row.day)
        evenings = [[came[o] for o in ids if o in came] for ids in placed_with(result).values()]
        return [len(set(first)) for first in evenings if len(first) >= 4]

    before, now = days(lived(index, OFF)), days(lived(index, ON))
    assert min(len(before), len(now)) >= 5
    assert mean(now) < mean(before) / 1.5


# --- It stays a world that adds up ---


@pytest.mark.parametrize("options", BOTH, ids=IDS)
@pytest.mark.parametrize("index", [0, 1])
def test_stock_and_money_add_up(index: int, options: WorldOptions) -> None:
    result = lived(index, options)
    assert result.observed.receipts
    assert reconcile(result.observed, result.hidden) == ()
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0}
    signs |= {"clearing": 1, "loan": 1, "owner": -1}
    cash: Counter[date] = Counter()
    for row in result.observed.postings:
        cash[row.day] += signs[row.kind] * row.cents
    bank = world_store(SEED, index, MONDAY, 1, options).source["resolved"]["opening_cash_cents"]
    assert result.observed.cash
    for row in result.observed.cash:
        bank += cash[row.day]
        assert row.cash_cents == bank


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_twice_is_the_same_and_a_shorter_run_is_the_start_of_a_longer_one(
    options: WorldOptions,
) -> None:
    last = MONDAY + (SHORT - 1) * DAY
    for index in range(2):
        one, two = (live(index, options, SHORT) for _ in range(2))
        assert one == two
        rows = [rows_of(run, f"store-{index}", last) for run in (one, lived(index, options))]
        # A run can only say who came back for a markdown while it lasted.
        for part in rows:
            part["waiting_shoppers"] = [
                replace(row, came_back_day=None) for row in part["waiting_shoppers"]
            ]
        assert rows[0] == rows[1]


# --- What is hidden ---


def test_nothing_of_it_is_in_an_observed_row_an_export_or_a_feature(tmp_path: Path) -> None:
    run_dir = make_dataset(Settings(SEED, 3, SHORT, MONDAY, ALL), "saved", tmp_path / "run")
    said = {"one_shipment", *asdict(ships(SEED, "supplier-1"))}
    assert said == {"one_shipment", "apart", "no_box_on"}
    manifest = (run_dir / "manifest.json").read_text(encoding="utf-8")
    assert all(name in manifest for name in said)
    exported = export_run(run_dir, tmp_path / "export")
    files = [*(run_dir / "observed").iterdir(), *(p for p in exported.rglob("*") if p.is_file())]
    assert files
    for path in files:
        content = path.read_bytes()
        assert not any(name.encode() in content for name in said), path
        if path.suffix == ".parquet":
            assert not set(pl.read_parquet_schema(path)) & said, path
    assert not set(FEATURE_ALLOWLIST) & said


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_makes_the_same_files_twice(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    both = [*SMALL_RUN, "--supplier-habits", "--one-shipment"]
    on = parse(both)
    assert on.settings.options == WorldOptions(supplier_habits=True, one_shipment=True)
    assert on.run_id == default_run_id(on.settings) and "one-shipment" in on.run_id
    with pytest.raises(SystemExit):
        parse([*SMALL_RUN, "--one-shipment"])
    assert "It needs supplier_habits" in capsys.readouterr().err
    # --check-repeat makes the second one in a fresh Python.
    assert main([*both, "--check-repeat", "--out", str(tmp_path)]) == 0
