"""Owners who order everything from a brand on one evening (ml/docs/world/ORDER-DAYS.md).

The world has the rule (world/order_days.py, used by world/buying.py). These tests hold the runtime
to its part: every owner gets a way of their own, the buying routine is told whom each size is
bought from, what a store orders falls on the evenings that its owner has, the money and the stock
still add up, nothing that a store can show says what kind of owner it has, and with the setting off
nothing moves.
"""

import json
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import WrittenView, days_from, rows_of

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.buying import Buyer, Line, Plan, buyer
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.order_days import (
    KINDS,
    OrderDays,
    days_until,
    order_days,
    phase_of,
)

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
LONG, SHORT = 150, 60

# First buys that go by what the store sells, new shoes to buy, and owners with habits of their own.
OFF = WorldOptions(first_buys_by_sales=True, collections=True, owner_habits=True)
ON = replace(OFF, order_days=True)
# Every setting that is wired. The audit's list can have this one in it one day, so it is switched
# off here and not left to the list.
# Without season_orders: what goes out months ahead waits for no evening of the owner's.
ALL_BUT = replace(EVERYTHING, order_days=False, season_orders=False)
ALL = replace(ALL_BUT, order_days=True)
# With seed 42 the first store of each kind.
ONE_EVENING, BY_BRAND, AS_THEY_NOTICE = 0, 1, 10


def live(index: int, options: WorldOptions = ON, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=32)(live)


# --- Switched off, or with nothing to work on ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().order_days is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD


def test_switched_off_nobody_draws_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object) -> None:
        raise AssertionError("somebody asked on which evening this owner orders")

    monkeypatch.setattr(assembly_back_office, "order_days", never)
    for options in (WorldOptions(), OFF, ALL_BUT):
        scenario = world_store(SEED, 0, MONDAY, 1, options)
        assert "order_days" not in scenario.source["resolved"]
        assert scenario.back_office.policy.order_days is None


def test_without_an_owner_it_changes_nothing() -> None:
    nobody = replace(OFF, buying=False)
    on = replace(nobody, order_days=True)
    assert rows_of(live(0, on, SHORT), "store-0") == rows_of(live(0, nobody, SHORT), "store-0")


def test_an_owner_who_orders_as_they_notice_goes_on_as_before() -> None:
    name = f"store-{AS_THEY_NOTICE}"
    rows = [rows_of(lived(AS_THEY_NOTICE, options), name) for options in (OFF, ON)]
    assert rows[0] == rows[1]


# --- Written down ---


@pytest.mark.parametrize("options", [OFF, ALL_BUT], ids=["alone", "with everything"])
def test_the_manifest_has_the_way_of_each_owner_and_nothing_else_moves(
    options: WorldOptions,
) -> None:
    kinds, weeks = {}, set()
    for index in range(20):
        off = world_store(SEED, index, MONDAY, 1, options)
        on = world_store(SEED, index, MONDAY, 1, replace(options, order_days=True))
        # By the store's own id: with the shop limits a store can be drawn again as another one.
        drawn = order_days(SEED, on.store.store_id, off.back_office.policy.review_days)
        # How often is no number that somebody could go by for an owner without such evenings.
        fixed = drawn.kind != "as they notice"
        says = {"kind": drawn.kind, "every_days": drawn.every_days if fixed else None}
        assert on.source["resolved"] == off.source["resolved"] | {"order_days": says}
        assert on.back_office.policy == replace(off.back_office.policy, order_days=drawn)
        kinds.setdefault(drawn.kind, index)
        weeks.add(says["every_days"])
    assert kinds.keys() == KINDS.keys()
    assert weeks == {7, 14, 21, None}
    assert kinds == {
        "one evening": ONE_EVENING,
        "by brand": BY_BRAND,
        "as they notice": AS_THEY_NOTICE,
    }
    json.dumps(on.source["resolved"])


# --- By hand ---

STORE = business(SEED, 1)
BRANDS = [f"brand-{n}" for n in range(4)]
# So many days before the last one that is in time an owner begins to think of a first buy.
LAUNCH_BUFFER = buyer(SEED, STORE.store_id).launch_buffer_days


def shoes(launch: date = MONDAY) -> tuple[Variant, ...]:
    """Six sizes from each of four brands, all at 10 dollars."""
    rows = catalog(SEED, STORE, MONDAY)[:24]
    assert len(rows) == 24
    return tuple(
        replace(row, supplier_id=BRANDS[n % 4], launch=launch, cost_cents=1000, price_cents=2600)
        for n, row in enumerate(rows)
    )


def by_hand(
    rows: Sequence[Variant], days: int, *, sold: int = 1, **changes: object
) -> dict[str, dict[str, list[int]]]:
    """The numbers of the days on which each size of each brand is ordered.

    On every evening every shelf is empty and nothing is on its way, and each size sold once a week,
    or as often as sold says.
    """
    office = WorldBackOffice(
        seed=SEED, store_id=STORE.store_id, currency=STORE.currency, first_day=MONDAY, rows=rows,
        opening_cash=10**9, markdowns=False, campaigns=False, **changes,
    )  # fmt: skip
    ordered: dict[str, dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))
    till = {
        (row.variant_id, MONDAY + n * DAY): sold
        for row in rows
        if row.launch <= MONDAY
        for n in range(-28, days, 7)
    }
    for number, day in enumerate(days_from(MONDAY, days)):
        view = WrittenView({}, {key: units for key, units in till.items() if key[1] <= day.day})
        for order in office.evening(day, view).orders:
            ordered[order.supplier_id][order.variant_id].append(number)
        # What is on its way would keep the owner from ordering more.
        office.book._outstanding.clear()
    return ordered


def a_way(monkeypatch: pytest.MonkeyPatch, kind: str, every_days: int = 14) -> OrderDays:
    rule = OrderDays(kind, every_days)
    monkeypatch.setattr(assembly_back_office, "order_days", lambda *_: rule)
    return rule


def evenings(rule: OrderDays, brand: str, days: int) -> set[int]:
    phase = phase_of(rule, SEED, STORE.store_id, brand)
    return {n for n in range(days) if days_until(rule, phase, MONDAY + n * DAY) == 0}


def days_of(ordered: Mapping[str, Mapping[str, list[int]]]) -> dict[str, set[int]]:
    return {brand: {n for ns in sizes.values() for n in ns} for brand, sizes in ordered.items()}


def test_with_one_evening_for_all_brands_nothing_is_ordered_on_another(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rule = a_way(monkeypatch, "one evening")
    found = days_of(by_hand(shoes(), 70, order_days=True))
    wanted = evenings(rule, "any brand", 70)
    assert len(wanted) == 5
    assert found == dict.fromkeys(BRANDS, wanted)
    # Without the setting there is an order on nearly every evening.
    assert len(set().union(*days_of(by_hand(shoes(), 70)).values())) > 40


def test_with_an_evening_for_each_brand_each_gets_its_own(monkeypatch: pytest.MonkeyPatch) -> None:
    rule = a_way(monkeypatch, "by brand")
    found = days_of(by_hand(shoes(), 70, order_days=True))
    assert found == {brand: evenings(rule, brand, 70) for brand in BRANDS}
    assert len({frozenset(days) for days in found.values()}) > 1


def test_who_orders_as_they_notice_orders_as_before(monkeypatch: pytest.MonkeyPatch) -> None:
    before = by_hand(shoes(), 70)
    a_way(monkeypatch, "as they notice")
    assert by_hand(shoes(), 70, order_days=True) == before


def test_what_sells_fast_is_ordered_every_week_on_the_same_weekday(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rule = a_way(monkeypatch, "one evening")
    found = days_of(by_hand(shoes(), 70, sold=20, order_days=True))
    slow = evenings(rule, "any brand", 70)
    for days in found.values():
        assert slow < days and {n % 7 for n in days} == {min(slow) % 7}


def test_a_new_shoe_goes_on_the_next_order_of_its_brand_when_it_still_comes_in_time(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rule = a_way(monkeypatch, "by brand", 21)
    waited = at_once = 0
    for later in range(50, 71):
        new = shoes(MONDAY + later * DAY)[:4]
        before = days_of(by_hand(new, 72))
        now = days_of(by_hand(new, 72, order_days=True))
        for row in new:
            brand = row.supplier_id
            first = min(before[brand])
            # The owner thinks of it this many days before the last evening that is in time.
            phase = phase_of(rule, SEED, STORE.store_id, brand)
            until = days_until(rule, phase, MONDAY + first * DAY)
            in_time = until <= LAUNCH_BUFFER
            assert min(now[brand]) == first + (until if in_time else 0)
            waited += in_time and until > 0
            at_once += not in_time
    assert waited and at_once


def test_a_simple_rule_refills_on_its_own_days_and_its_first_buys_wait(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """How much to order again is the rule's. The first buy stays the owner's under every rule."""
    simple = {"buying_rule": "weeks_of_stock"}
    before = by_hand(shoes(), 40, **simple)
    rule = a_way(monkeypatch, "one evening", 7)
    assert by_hand(shoes(), 40, order_days=True, **simple) == before
    new = shoes(MONDAY + 60 * DAY)[:4]
    off, on = (
        [min(days) for days in days_of(by_hand(new, 62, order_days=way, **simple)).values()]
        for way in (False, True)
    )
    wanted = evenings(rule, "any brand", 62)
    assert len(on) == 4 and set(on) <= wanted
    assert not set(off) <= wanted


# --- In whole stores ---


def orders_by_brand(result: RunResult) -> Counter[tuple[date, str]]:
    """Units ordered on each day from each brand."""
    found: Counter[tuple[date, str]] = Counter()
    for row in result.observed.purchase_orders:
        found[row.day, row.supplier_id] += row.units
    return found


@pytest.mark.parametrize("index", [ONE_EVENING, BY_BRAND, 3, 4, 5])
def test_every_order_is_on_an_evening_of_its_brand_or_is_a_new_shoe_that_could_not_wait(
    index: int,
) -> None:
    """Worked out from the tables that a store can show and from what its owner drew."""
    scenario = world_store(SEED, index, MONDAY, LONG, ON)
    office = scenario.back_office
    rule, name = office.policy.order_days, f"store-{index}"
    assert rule.on_fixed_days
    log = lived(index).observed
    launch = {row.variant_id: row.launch_day for row in log.catalog}
    # A first buy of which nothing came is made again, as if there had been none.
    units = {row.order_id: row.units for row in log.purchase_orders}
    nothing_came = [row for row in log.receipts if row.cancelled_units == units[row.order_id]]
    seen, on_evening, new_in_time = set(), 0, 0
    for row in log.purchase_orders:
        while nothing_came and nothing_came[0].day <= row.day:
            seen.discard(nothing_came.pop(0).variant_id)
        phase = phase_of(rule, SEED, name, row.supplier_id)
        until = days_until(rule, phase, row.day)
        # Between two evenings only what sells fast, on the same weekday.
        on_evening += until == 0
        if until % 7:
            assert launch[row.variant_id] > MONDAY, row
            assert row.variant_id not in seen, row
            slack = (launch[row.variant_id] - row.day).days - office.terms[row.variant_id].lead_days
            assert until > slack, row
        elif launch[row.variant_id] > row.day:
            new_in_time += 1
        seen.add(row.variant_id)
    assert on_evening > len(log.purchase_orders) / 2
    assert new_in_time


def test_a_shoe_that_comes_back_waits_for_the_evening_and_is_bought_on_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    planned = assembly_back_office.plan
    waited, bought = set(), set()

    def plan(
        seed: int, name: str, day: date, lines: list[Line], policy: Buyer, **cents: object
    ) -> Plan:
        answer = planned(seed, name, day, lines, policy, **cents)
        orders = {order.variant_id for order in answer.orders}
        wants = dict(answer.season_wants)
        for line in lines:
            what, season = line.visible.variant_id, line.season
            if season is None or line.launch_ordered or line.announced_launch is not None:
                continue
            until = days_until(
                policy.order_days, phase_of(policy.order_days, seed, name, line.supplier_id), day
            )
            slack = (season.starts - day).days - line.terms.lead_days
            if 0 < until <= slack:
                assert what not in wants
                waited.add((what, season.starts))
            elif wants.get(what) and what in orders:
                bought.add((what, season.starts))
        return answer

    monkeypatch.setattr(assembly_back_office, "plan", plan)
    for index in (ONE_EVENING, BY_BRAND):
        live(index, ALL)
    assert waited & bought


def test_orders_are_fewer_and_larger() -> None:
    for options, stores in ((ON, 4), (ALL, 2)):
        off, on = (
            [orders_by_brand(lived(n, one)) for n in range(stores)]
            for one in (replace(options, order_days=False), options)
        )
        days = [sum(len({day for day, _ in store}) for store in run) for run in (off, on)]
        assert days[1] < days[0]
        size = [
            sum(sum(store.values()) for store in run) / sum(len(store) for store in run)
            for run in (off, on)
        ]
        assert size[1] > size[0]


def test_the_same_people_come_and_ask_for_the_same() -> None:
    """Without prices that go down, which make more people ask."""
    quiet = {"markdowns": False, "campaigns": False}
    for index in (ONE_EVENING, BY_BRAND):
        came, asked = [], []
        for options in (OFF, ON):
            hidden = lived(index, replace(options, **quiet)).hidden
            came.append([(row.day, row.visits, row.requests) for row in hidden.traffic])
            asked.append([(row.event_id, row.at, row.first_choice) for row in hidden.outcomes])
        assert came[0] == came[1]
        assert asked[0] == asked[1] and asked[0]


# --- It stays a world that adds up ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
@pytest.mark.parametrize("index", [ONE_EVENING, BY_BRAND])
def test_stock_and_money_add_up(index: int, options: WorldOptions) -> None:
    result = lived(index, options)
    assert reconcile(result.observed, result.hidden) == ()
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0}
    signs |= {"clearing": 1, "loan": 1, "owner": -1}
    cash: Counter[date] = Counter()
    for row in result.observed.postings:
        cash[row.day] += signs[row.kind] * row.cents
    source = world_store(SEED, index, MONDAY, 1, options).source
    bank = source["resolved"]["opening_cash_cents"]
    assert result.observed.cash
    for row in result.observed.cash:
        bank += cash[row.day]
        assert row.cash_cents == bank


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_twice_is_the_same_and_a_shorter_run_is_the_start_of_a_longer_one(
    options: WorldOptions,
) -> None:
    last = MONDAY + (SHORT - 1) * DAY
    for index in (ONE_EVENING, BY_BRAND):
        scenario = world_store(SEED, index, MONDAY, SHORT, options)
        one, two = (
            run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
            for _ in range(2)
        )
        assert one == two
        rows = [rows_of(run, f"store-{index}", last) for run in (one, lived(index, options))]
        # A run can only say who came back for a markdown while it lasted.
        for part in rows:
            part["waiting_shoppers"] = [
                replace(row, came_back_day=None) for row in part["waiting_shoppers"]
            ]
        assert rows[0] == rows[1]


def test_the_policy_table_compares_rules_in_it(tmp_path: Path) -> None:
    """It changes what no row of the table means, so the table has no line about it."""
    runs = [
        make_dataset(
            Settings(SEED, 2, SHORT, MONDAY, replace(ON, buying_rule=rule)), rule, tmp_path
        )
        for rule in ("owner", "last_month", "weeks_of_stock")
    ]
    assert compare_policies(runs).settings == ()


# --- What is hidden ---


def test_nothing_of_it_is_in_an_observed_row_an_export_or_a_feature(tmp_path: Path) -> None:
    run_dir = make_dataset(Settings(SEED, 3, SHORT, MONDAY, ALL), "saved", tmp_path / "run")
    said = ("order_days", "every_days", "one evening", "by brand")
    manifest = (run_dir / "manifest.json").read_text(encoding="utf-8")
    assert all(name in manifest for name in said)
    exported = export_run(run_dir, tmp_path / "export")
    files = [*(run_dir / "observed").iterdir(), *(p for p in exported.rglob("*") if p.is_file())]
    assert files
    for path in files:
        content = path.read_bytes()
        assert not any(name.encode() in content for name in said), path
        if path.suffix == ".parquet":
            assert not set(pl.read_parquet_schema(path)) & set(said), path
    assert not set(FEATURE_ALLOWLIST) & set(said)


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_makes_the_same_files_twice(tmp_path: Path) -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--order-days"])
    assert on.settings.options == WorldOptions(order_days=True)
    assert on.run_id == f"{default_run_id(usual.settings)}-with-order-days"
    flags = ["--first-buys-by-sales", "--collections", "--owner-habits", "--order-days"]
    # --check-repeat makes the second one in a fresh Python.
    assert main([*SMALL_RUN, *flags, "--check-repeat", "--out", str(tmp_path)]) == 0
