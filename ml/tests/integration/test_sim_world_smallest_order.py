"""Brands that send nothing below some sum or number of pairs (ml/docs/world/SMALLEST-ORDER.md).

The world has the rule (world/smallest_order.py) and tests of its own. These tests hold the runtime
to its part: a brand wants the same of every store, the rule is told only what the store's own
records say, an order that is too small is filled up or waits, what waits is neither lost nor
ordered twice, the money and the stock still add up, nothing that a store can show carries what was
drawn, and with the setting off nothing moves.
"""

import json
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import WrittenView, days_from, rows_of

from jambo_ml.simulate import assembly, assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.assembly_buying_rules import CartonChoice
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.interfaces import Evening, StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.buying import Plan
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.smallest_order import (
    SmallestOrder,
    TakesMore,
    large_enough,
    smallest_order,
    takes_more,
)
from jambo_ml.simulate.world.supply import Order

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
LONG, SHORT = 150, 60

# Stores with many brands, owners who order from a brand on one evening, and new shoes to buy.
OFF = WorldOptions(
    owner_habits=True,
    order_days=True,
    first_buys_by_sales=True,
    collections=True,
    core_styles=True,
    catalog_habits=True,
    many_suppliers=True,
)
ON = replace(OFF, smallest_order=True)
# Every setting that is wired. The audit's list can have this one in it one day, so it is switched
# off here and not left to the list. These tests ask a store for its id: with the shop limits it can
# be drawn again as another one.
ALL_BUT = replace(EVERYTHING, new_openings=True, wrong_boxes=True, smallest_order=False)
ALL = replace(ALL_BUT, smallest_order=True)
BOTH, IDS = [ON, ALL], ["alone", "with everything"]
# Among them a store of clothes and a busy one with 23 brands.
STORES = (1, 2, 3)


@dataclass(frozen=True)
class Asked:
    """One evening on which the rule was asked, and its answer."""

    day: date
    orders: tuple[Order, ...]
    brand_of: Mapping[str, str]
    rules: Mapping[str, SmallestOrder]
    told: Mapping[str, object]
    sent: tuple[Order, ...]
    waits: tuple[str, ...]


@dataclass(frozen=True)
class Life:
    """A store that lived, with every time that the rule was asked."""

    scenario: StoreScenario
    result: RunResult
    asked: tuple[Asked, ...]


@lru_cache(maxsize=32)
def lived(index: int, options: WorldOptions = ON, days: int = LONG) -> Life:
    asked = []

    def listens(
        day: date,
        orders: Sequence[Order],
        brand_of: Mapping[str, str],
        rules: Mapping[str, SmallestOrder],
        **told: object,
    ) -> tuple[tuple[Order, ...], tuple[str, ...]]:
        sent, waits = large_enough(day, orders, brand_of, rules, **told)
        asked.append(Asked(day, tuple(orders), brand_of, rules, told, sent, waits))
        return sent, waits

    scenario = world_store(SEED, index, MONDAY, days, options)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(assembly_back_office, "large_enough", listens)
        result = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    return Life(scenario, result, tuple(asked))


def cents_of(orders: Sequence[Order]) -> int:
    return sum(order.units * order.terms.unit_cents for order in orders)


# --- Switched off, or with nothing to work on ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().smallest_order is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD


def test_switched_off_nobody_draws_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked what a brand wants at least")

    monkeypatch.setattr(assembly, "smallest_order", never)
    monkeypatch.setattr(assembly_back_office, "takes_more", never)
    monkeypatch.setattr(assembly_back_office, "large_enough", never)
    for options in (WorldOptions(), OFF, ALL_BUT):
        scenario = world_store(SEED, 0, MONDAY, 20, options)
        assert "smallest_order" not in scenario.source["resolved"]
        run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def test_without_an_owner_it_changes_nothing() -> None:
    nobody = replace(OFF, buying=False)
    off, on = (
        lived(0, options, SHORT) for options in (nobody, replace(nobody, smallest_order=True))
    )
    assert on.asked == ()
    assert "smallest_order" not in on.scenario.source["resolved"]
    assert rows_of(on.result, "store-0") == rows_of(off.result, "store-0")


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_with_brands_that_send_any_order_a_store_lives_the_days_it_did_without_it(
    options: WorldOptions, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(assembly, "smallest_order", lambda *_, **__: SmallestOrder(0, 0))
    lives = [
        lived.__wrapped__(0, one, SHORT)
        for one in (options, replace(options, smallest_order=False))
    ]
    name = lives[0].scenario.store.store_id
    assert lives[0].asked and not lives[1].asked
    assert rows_of(lives[0].result, name) == rows_of(lives[1].result, name)


# --- Written down ---


@pytest.mark.parametrize("options", [OFF, ALL_BUT], ids=IDS)
def test_the_manifest_has_what_each_brand_wants_and_nothing_else_moves(
    options: WorldOptions,
) -> None:
    brands: dict[tuple[str, bool], dict[str, int]] = {}
    stores_of: Counter[tuple[str, bool]] = Counter()
    for index in range(12):
        off = world_store(SEED, index, MONDAY, 1, options)
        on = world_store(SEED, index, MONDAY, 1, replace(options, smallest_order=True))
        name, shoes = on.store.store_id, on.store.segment != "apparel"
        now = dict(on.source["resolved"])
        said = now.pop("smallest_order")
        assert now == off.source["resolved"]
        assert on.source.get("interim") == off.source.get("interim")
        assert said["takes_more"] == asdict(takes_more(SEED, name))
        assert said["brands"].keys() == {row.supplier_id for row in on.demand.rows}
        for brand, wants in said["brands"].items():
            assert wants == asdict(smallest_order(SEED, brand, shoes=shoes))
            assert brands.setdefault((brand, shoes), wants) == wants
            stores_of[brand, shoes] += 1
    # A brand wants the same of every store that sells its shoes.
    assert max(stores_of.values()) > 1
    assert {shoes for _, shoes in brands} == {True, False}
    assert min(wants["cents"] for wants in brands.values()) == 0
    json.dumps(on.source["resolved"])


# --- By hand ---

STORE = business(SEED, 1)
WANTS = SmallestOrder(8_000, 0)
TAKES_NO_MORE = TakesMore(0, 0)


def sizes(count: int, launch: date = MONDAY, brands: int = 1) -> tuple[Variant, ...]:
    """So many sizes at 10 dollars, in turn from so many brands."""
    rows = catalog(SEED, STORE, MONDAY)[:count]
    return tuple(
        replace(
            row,
            supplier_id=f"brand-{n % brands}",
            launch=launch,
            cost_cents=1000,
            price_cents=2600,
        )
        for n, row in enumerate(rows)
    )


def an_office(
    monkeypatch: pytest.MonkeyPatch,
    rows: Sequence[Variant],
    wants: SmallestOrder = WANTS,
    more: TakesMore = TAKES_NO_MORE,
    **changes: object,
) -> WorldBackOffice:
    """An owner who looks at every size on every evening, and forgets none."""
    monkeypatch.setattr(assembly_back_office, "takes_more", lambda *_: more)
    changes = {"opening_cash": 10**7, "pack_limit": 1} | changes
    office = WorldBackOffice(
        seed=SEED, store_id=STORE.store_id, currency=STORE.currency, first_day=MONDAY, rows=rows,
        markdowns=False, campaigns=False,
        smallest_orders={row.supplier_id: wants for row in rows}, **changes,
    )  # fmt: skip
    office.policy = replace(office.policy, review_days=1, skip_probability=0)
    return office


def sold(rows: Sequence[Variant], units: int, days: int = 28) -> dict[tuple[str, date], int]:
    return {(row.variant_id, MONDAY - n * DAY): units for row in rows for n in range(0, days, 7)}


def units_of(evening: Evening) -> dict[str, int]:
    return {order.variant_id: order.units for order in evening.orders}


def test_an_order_that_is_too_small_waits_and_is_asked_again(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """It is not in the books, and every evening it is wanted again. Once it is enough, it goes."""
    rows = sizes(3)
    names = [row.variant_id for row in rows]
    office = an_office(monkeypatch, rows, SmallestOrder(20_000, 0))
    free = an_office(monkeypatch, rows, SmallestOrder(0, 0))
    one_a_week, shelf = sold(rows, 1), dict.fromkeys(names, 0)
    before = office.book.cash_cents
    days = days_from(MONDAY, 4)
    for day in days[:3]:
        wanted = units_of(free.evening(day, WrittenView(shelf, one_a_week)))
        free.book._outstanding.clear()
        assert 0 < sum(wanted.values()) < 20
        evening = office.evening(day, WrittenView(shelf, one_a_week))
        assert (evening.orders, evening.planned) == ((), ())
        assert sorted(evening.deferred) == sorted(wanted)
        assert all(office.book.on_order(name) == 0 for name in names)
        assert (office.book.cash_cents, office.book.reserved_cents) == (before, 0)
    three_a_week = sold(rows, 3)
    wanted = units_of(free.evening(days[3], WrittenView(shelf, three_a_week)))
    evening = office.evening(days[3], WrittenView(shelf, three_a_week))
    # The whole of it goes, once, and is as large as if nothing had ever waited.
    assert units_of(evening) == wanted and sum(wanted.values()) >= 20
    assert evening.deferred == ()
    assert {name: office.book.on_order(name) for name in names} == wanted
    assert office.book.reserved_cents == 1000 * sum(wanted.values())


def test_an_order_is_filled_up_with_what_sells_and_runs_out_first(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The first size is empty. Of the others there is enough, and of the third the least."""
    rows = sizes(4)
    first, second, third, quiet = (row.variant_id for row in rows)
    view = WrittenView({first: 0, second: 30, third: 20, quiet: 9}, sold(rows[:3], 1))
    alone = an_office(monkeypatch, rows, SmallestOrder(0, 0))
    ((name, units),) = units_of(alone.evening(days_from(MONDAY, 1)[0], view)).items()
    assert name == first and units < 8
    office = an_office(monkeypatch, rows, more=TakesMore(weeks=26, share=0))
    evening = office.evening(days_from(MONDAY, 1)[0], view)
    # With at most eight pairs of the first there are still fewer weeks of it than of the others.
    assert units_of(evening) == {first: 8}
    assert evening.deferred == ()
    office = an_office(monkeypatch, rows, SmallestOrder(24_000, 0), TakesMore(weeks=26, share=0))
    found = units_of(office.evening(days_from(MONDAY, 1)[0], view))
    assert sum(found.values()) == 24
    assert found.keys() == {first, third}  # the quiet one never sold, and of the second is most


def test_what_is_on_its_way_counts_as_there(monkeypatch: pytest.MonkeyPatch) -> None:
    rows = sizes(3)
    first, second, third = (row.variant_id for row in rows)
    office = an_office(monkeypatch, rows, SmallestOrder(20_000, 0), TakesMore(weeks=26, share=0))
    office.book.accept(
        Order("early", second, MONDAY - DAY, 40, office.terms[second]), "brand-0", net_days=30
    )
    view = WrittenView({first: 0, second: 0, third: 12}, sold(rows, 1))
    assert units_of(office.evening(days_from(MONDAY, 1)[0], view)).keys() == {first, third}


def test_a_new_style_needs_its_pairs_and_the_refills_go_without_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    old = sizes(3)
    launch = MONDAY + 10 * DAY
    others = [row for row in catalog(SEED, STORE, MONDAY) if row.style_id != old[0].style_id]
    new = tuple(
        replace(
            row, supplier_id="brand-0", launch=launch, cost_cents=1000, price_cents=2600,
            opening_units=0,
        )
        for row in others[:3]
    )  # fmt: skip
    assert len({row.style_id for row in new}) == 1
    view = WrittenView({}, sold(old, 1))
    today = days_from(MONDAY, 1)[0]
    refills, pairs = {row.variant_id for row in old}, {row.variant_id for row in new}
    free = units_of(an_office(monkeypatch, old + new, SmallestOrder(0, 0)).evening(today, view))
    assert free.keys() == refills | pairs
    too_few = 1 + sum(free[name] for name in pairs)
    office = an_office(monkeypatch, old + new, SmallestOrder(0, too_few))
    evening = office.evening(today, view)
    assert units_of(evening) == {name: free[name] for name in refills}
    assert set(evening.deferred) == pairs
    # No first buy was made, so the owner still wants one on the next evening.
    assert not office._first_buy
    evening = office.evening(days_from(MONDAY, 2)[1], view)
    assert set(evening.deferred) == pairs
    # Whoever takes a pair more gets the shoe, and it is a first buy from then on.
    office = an_office(monkeypatch, old + new, SmallestOrder(0, too_few), TakesMore(0, 1))
    evening = office.evening(today, view)
    assert sum(units_of(evening)[name] for name in pairs) == too_few
    assert office._first_buy.keys() == pairs
    assert units_of(office.evening(days_from(MONDAY, 2)[1], view)).keys() & pairs == set()


def test_what_sells_goes_by_the_evenings_on_which_it_was_there(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Four pairs in two weeks on the shelf are two a week, and not one."""
    told: dict[str, object] = {}

    def listens(*given: object, **more: object) -> tuple[tuple[Order, ...], tuple[str, ...]]:
        told.update(more)
        return large_enough(*given, **more)

    monkeypatch.setattr(assembly_back_office, "large_enough", listens)
    rows = sizes(2)
    office = an_office(monkeypatch, rows)
    first, second = (row.variant_id for row in rows)
    names = frozenset({first, second})
    before = [(MONDAY - n * DAY, names if n <= 13 else {second}) for n in range(27, 0, -1)]
    office._in_stock.extend(before)
    office.evening(days_from(MONDAY, 1)[0], WrittenView({first: 2, second: 5}, sold(rows, 1)))
    found = {item.variant_id: (item.a_week, item.there) for item in told["sells"]}
    assert found == {first: (pytest.approx(2.0), 2), second: (pytest.approx(1.0), 5)}


@pytest.mark.parametrize("why", ["dropped", "marked down", "out of season", "stopped"])
def test_what_an_owner_does_not_buy_again_fills_no_order(
    why: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Of the third size there is the least but for the first, which is what is needed."""
    rows = sizes(3, brands=1)
    first, second, third = (row.variant_id for row in rows)
    view = WrittenView({first: 0, second: 20, third: 12}, sold(rows, 1))
    today = days_from(MONDAY, 1)[0]
    more = TakesMore(weeks=100, share=0)
    usual = an_office(monkeypatch, rows, SmallestOrder(24_000, 0), more)
    assert third in units_of(usual.evening(today, view))
    office = an_office(monkeypatch, rows, SmallestOrder(24_000, 0), more)
    line = office._line
    gone = {
        "dropped": {"dropped": True},
        "marked down": {"marked_bps": 2000},
        "out of season": {"out_of_season": True},
        "stopped": {},
    }[why]
    if why == "stopped":
        # A brand that sends nothing gets no order at all, however large.
        office._standing["brand-0"] = "stopped"
        assert office.evening(today, view).orders == ()
        return
    monkeypatch.setattr(
        office,
        "_line",
        lambda row, *about: replace(line(row, *about), **(gone if row.variant_id == third else {})),
    )
    found = units_of(office.evening(today, view))
    assert third not in found and sum(found.values()) == 24


def test_nobody_spends_more_than_is_free(monkeypatch: pytest.MonkeyPatch) -> None:
    """The bank has enough for what is needed. For what the brand wants on top it may not have."""
    rows = sizes(1)
    ((name, units),) = units_of(
        an_office(monkeypatch, rows, SmallestOrder(0, 0)).evening(
            days_from(MONDAY, 1)[0], WrittenView({}, sold(rows, 1))
        )
    ).items()
    for cash, goes in ((8_000, True), (7_999, False)):
        office = an_office(monkeypatch, rows, more=TakesMore(weeks=26, share=0), opening_cash=cash)
        office.policy = replace(office.policy, cash_buffer_bps=0)
        evening = office.evening(days_from(MONDAY, 1)[0], WrittenView({}, sold(rows, 1)))
        assert units < 8 and bool(evening.orders) is goes
        assert evening.deferred == (() if goes else (name,))


def test_the_cartons_are_looked_at_afterwards_and_with_the_money_that_is_left(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """What was added is spent, what waits is not, and each variant is put off once."""
    decided, chosen = [], []
    decide, choose = WorldBackOffice._decide, assembly_back_office.cartons_instead

    def decides(self: WorldBackOffice, *about: object) -> Plan:
        decided.append(decide(self, *about))
        return decided[-1]

    def chooses(plan: Plan, *about: object) -> CartonChoice:
        chosen.append((plan, choose(plan, *about)))
        return chosen[-1][1]

    monkeypatch.setattr(WorldBackOffice, "_decide", decides)
    monkeypatch.setattr(assembly_back_office, "cartons_instead", chooses)
    asked_for = [one for n in (1, 2) for one in lived.__wrapped__(n, ALL, SHORT).asked]
    assert len(decided) == len(chosen) == len(asked_for) == 2 * SHORT
    more = less = 0
    for first, (then, _), asked in zip(decided, chosen, asked_for, strict=True):
        assert asked.orders == first.orders and asked.told["free_cents"] == first.remaining_cents
        assert then.orders == asked.sent
        spent = cents_of(then.orders) - cents_of(first.orders)
        assert then.remaining_cents == first.remaining_cents - spent >= 0
        assert then.deferred == first.deferred + asked.waits
        assert then.trimmed == tuple(v for v in first.trimmed if v not in asked.waits)
        more += spent > 0
        less += spent < 0
        rest = {"orders": (), "remaining_cents": 0, "deferred": (), "trimmed": ()}
        assert replace(then, **rest) == replace(first, **rest)
    assert more and less


def test_a_refill_that_was_cut_short_and_then_waits_is_put_off_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = sizes(1)
    office = an_office(
        monkeypatch, rows, SmallestOrder(50_000, 0), partial_refills=True, opening_cash=5_000
    )
    # Of the four that are needed the free money buys two, and that is too small an order.
    office.policy = replace(office.policy, cash_buffer_bps=6_000)
    evening = office.evening(days_from(MONDAY, 1)[0], WrittenView({}, sold(rows, 1)))
    assert (evening.orders, evening.deferred) == ((), (rows[0].variant_id,))


# --- In whole stores ---


class Records:
    """What the tables of one store say of any evening, and nothing that it could not know.

    One thing is from the hidden layer: what a box really held. The supplier knows that, and the
    order is closed by it, also when somebody typed in another number.
    """

    def __init__(self, life: Life) -> None:
        log = life.result.observed
        self.brand_of = {row.variant_id: row.supplier_id for row in log.catalog}
        self.cost = {row.variant_id: row.cost_cents for row in log.catalog}
        self.launch = {row.variant_id: row.launch_day for row in log.catalog}
        self.closes = {row.day: row.closes_at for row in log.store_days}
        self.recorded = {(row.day, row.variant_id): row.recorded_units for row in log.snapshots}
        self.cash = {row.day: row.cash_cents for row in log.cash}
        self.orders, self.sales, self.came = (defaultdict(list) for _ in range(3))
        for row in log.purchase_orders:
            self.orders[row.variant_id].append(row)
        for row in log.sales:
            self.sales[row.variant_id].append(row)
        true = {row.observed_event_id: row.true_units for row in life.result.hidden.receipt_errors}
        for row in log.receipts:
            units = true.get(row.event_id, row.received_units)
            self.came[row.order_id].append((row.day, units, row.cancelled_units))

    def on_its_way(self, variant_id: str, day: date) -> int:
        before = [row for row in self.orders[variant_id] if row.day < day]
        return sum(row.units for row in before) - sum(
            units + cancelled
            for row in before
            for came, units, cancelled in self.came[row.order_id]
            if came <= day
        )

    def a_week(self, variant_id: str, day: date, look_back: int) -> float:
        days = [day - n * DAY for n in range(look_back) if day - n * DAY >= MONDAY]
        there = sum(self.recorded.get((one, variant_id), 0) > 0 for one in days)
        sold = sum(
            row.units
            for row in self.sales[variant_id]
            if row.day in days and row.available_at <= self.closes[day]
        )
        return 7 * sold / max(7, there)

    def sold_by(self, variant_id: str, day: date) -> bool:
        return any(row.available_at <= self.closes[day] for row in self.sales[variant_id])

    def is_new(self, variant_id: str, day: date) -> bool:
        """It launches in the run, and its first buy was not made yet or nothing came of it."""
        first = None
        for row in [*self.orders[variant_id], None]:
            until = day if row is None else row.day
            if until > day or (row is not None and until == day):
                continue
            if first is not None:
                lost = sum(n for came, _, n in self.came[first.order_id] if came <= until)
                first = None if lost == first.units else first
            first = first or row
        return self.launch[variant_id] > MONDAY and first is None


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_the_rule_is_told_what_the_records_of_the_store_say(options: WorldOptions) -> None:
    """Everything it goes by is worked out again from the tables that the store can show."""
    looked = first_buys = 0
    for index in STORES:
        life = lived(index, options)
        records, office = Records(life), life.scenario.back_office
        look_back = office.policy.habits.look_back_days
        shoes = life.scenario.store.segment != "apparel"
        assert len(life.asked) == LONG
        for asked in life.asked:
            assert asked.told.keys() == {"new", "sells", "more", "free_cents"}
            assert asked.told["more"] == takes_more(SEED, life.scenario.store.store_id)
            assert asked.rules == {
                brand: smallest_order(SEED, brand, shoes=shoes) for brand in asked.rules
            }
            about = {order.variant_id for order in asked.orders}
            about |= {item.variant_id for item in asked.told["sells"]}
            assert all(asked.brand_of[name] == records.brand_of[name] for name in about)
            if not options.supplier_credit:
                assert asked.told["free_cents"] <= max(0, records.cash[asked.day])
            for item in asked.told["sells"]:
                name = item.variant_id
                assert item.terms == office.terms[name]
                assert item.terms.unit_cents == records.cost[name]
                assert item.a_week == records.a_week(name, asked.day, look_back)
                if not item.a_week:
                    continue  # it fills nothing, and what is not on sale yet is one of these
                on_its_way = records.on_its_way(name, asked.day)
                assert item.there == records.recorded[asked.day, name] + on_its_way
                looked += 1
            for order in asked.orders:
                is_new = records.is_new(order.variant_id, asked.day)
                if options.sold_is_established:
                    # Also when it never came, and another size was rung up as this one.
                    is_new &= not records.sold_by(order.variant_id, asked.day)
                assert (order.variant_id in asked.told["new"]) == is_new
                first_buys += is_new
    assert looked > 1000 and first_buys > 50


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_no_order_is_smaller_than_its_brand_wants(options: WorldOptions) -> None:
    """By the store's own orders. Those that came in a carton are not looked at again."""
    counts: Counter[str] = Counter()
    for index in STORES:
        for on in (True, False):
            life = lived(index, replace(options, smallest_order=on))
            said = lived(index, options).scenario.source["resolved"]["smallest_order"]["brands"]
            log = life.result.observed
            found: Counter[tuple[date, str]] = Counter()
            for row in log.purchase_orders:
                found[row.day, row.supplier_id] += row.units * row.unit_cost_cents
            small = {key for key, cents in found.items() if cents < said[key[1]]["cents"]}
            if on:
                listed = {row.variant_id: row.cost_cents for row in log.catalog}
                cartons = {
                    (row.day, row.supplier_id)
                    for row in log.purchase_orders
                    if row.unit_cost_cents != listed[row.variant_id]
                }
                small -= cartons if options.cartons else set()
                assert not small
                counts["filled up"] += sum(
                    cents_of(a.sent) + cents_of([o for o in a.orders if o.variant_id in a.waits])
                    > cents_of(a.orders)
                    for a in life.asked
                )
                counts["waits"] += sum(bool(a.waits) for a in life.asked)
            else:
                counts["too small without it"] += len(small)
    assert min(counts.values()) > 20 and len(counts) == 3


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_what_waits_is_not_ordered_and_is_wanted_again(options: WorldOptions) -> None:
    """Neither lost nor ordered twice. Many of the sizes that had to wait go on a later evening."""
    waited, went = set(), set()
    for index in STORES:
        life = lived(index, options)
        log = life.result.observed
        ordered = {(row.day, row.variant_id) for row in log.purchase_orders}
        assert len(ordered) == len(log.purchase_orders)
        put_off = {(row.day, row.variant_id) for row in life.result.hidden.deferred_orders}
        carton = options.cartons
        for number, asked in enumerate(life.asked):
            for order in asked.sent:
                assert (asked.day, order.variant_id) in ordered
            for name in asked.waits:
                key = asked.day, name
                # Another size can bring it after all, when both come in a carton.
                assert (key in ordered) != (key in put_off) if carton else key in put_off
                assert carton or key not in ordered
                waited.add(name)
                later = life.asked[number + 1 :]
                if any(order.variant_id == name for other in later for order in other.sent):
                    went.add(name)
    assert len(went) > 30 and len(went) > len(waited) / 4


def test_a_new_style_that_waits_is_wanted_on_every_evening_until_it_goes() -> None:
    """With an owner who orders whenever they notice something, there is no other evening for it."""
    options = replace(ON, order_days=False, core_styles=False)
    seen = 0
    for index in STORES:
        life = lived(index, options)
        put_off = {(row.day, row.variant_id) for row in life.result.hidden.deferred_orders}
        for now, then in zip(life.asked, life.asked[1:], strict=False):
            wanted = {order.variant_id for order in then.orders}
            for name in set(now.waits) & set(now.told["new"]):
                assert name in wanted or (then.day, name) in put_off
                seen += 1
    assert seen > 20


@pytest.mark.parametrize("options", BOTH, ids=IDS)
@pytest.mark.parametrize("index", STORES)
def test_stock_and_money_add_up(index: int, options: WorldOptions) -> None:
    life = lived(index, options)
    result, source = life.result, life.scenario.source
    assert reconcile(result.observed, result.hidden) == ()
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0}
    signs |= {"clearing": 1, "loan": 1, "owner": -1}
    cash: Counter[date] = Counter()
    for row in result.observed.postings:
        cash[row.day] += signs[row.kind] * row.cents
    bank = source["resolved"]["opening_cash_cents"]
    assert result.observed.cash
    for row in result.observed.cash:
        bank += cash[row.day]
        assert row.cash_cents == bank


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_twice_is_the_same_and_a_shorter_run_is_the_start_of_a_longer_one(
    options: WorldOptions,
) -> None:
    last = MONDAY + (SHORT - 1) * DAY
    for index in STORES[:2]:
        one, two = (lived.__wrapped__(index, options, SHORT).result for _ in range(2))
        assert one == two
        name = one.observed.catalog[0].store_id
        rows = [rows_of(run, name, last) for run in (one, lived(index, options).result)]
        # A run can only say who came back for a markdown while it lasted.
        for part in rows:
            part["waiting_shoppers"] = [
                replace(row, came_back_day=None) for row in part["waiting_shoppers"]
            ]
        assert rows[0] == rows[1]


def test_it_holds_for_every_buying_rule_and_the_policy_table_compares_them(tmp_path: Path) -> None:
    """What a brand wants is not the owner's to choose, so a simple rule does not get around it."""
    simple = [lived(0, replace(ON, buying_rule=r), SHORT) for r in ("last_month", "weeks_of_stock")]
    for life in simple:
        rules = life.asked[0].rules
        found: Counter[tuple[date, str]] = Counter()
        for row in life.result.observed.purchase_orders:
            found[row.day, row.supplier_id] += row.units * row.unit_cost_cents
        assert found and all(cents >= rules[brand].cents for (_, brand), cents in found.items())
    runs = [
        make_dataset(
            Settings(SEED, 2, SHORT, MONDAY, replace(ON, buying_rule=rule)), rule, tmp_path
        )
        for rule in ("owner", "last_month", "weeks_of_stock")
    ]
    assert compare_policies(runs).settings == ()


# --- What is hidden ---


def test_nothing_that_a_store_can_show_carries_what_was_drawn(tmp_path: Path) -> None:
    said = {"smallest_order", "of_a_new_style", "takes_more", "TakesMore"}
    schemas = []
    for number, options in enumerate((ALL, ALL_BUT)):
        where = tmp_path / str(number)
        run_dir = make_dataset(Settings(SEED, 3, SHORT, MONDAY, options), "saved", where)
        manifest = (run_dir / "manifest.json").read_text(encoding="utf-8")
        assert ('"takes_more"' in manifest) is options.smallest_order
        exported = export_run(run_dir, tmp_path / f"export-{number}")
        files = [p for top in (run_dir / "observed", exported) for p in top.rglob("*")]
        files = [path for path in files if path.is_file()]
        for path in files:
            assert not any(word.encode() in path.read_bytes() for word in said), path
        tables = [path for path in files if path.suffix == ".parquet"]
        schemas.append({path.name: pl.read_parquet_schema(path) for path in tables})
        hidden = {path.name for path in (run_dir / "hidden").iterdir()}
        assert not any("smallest" in name for name in hidden)
    # An order that waits leaves no row, and one that was filled up has no mark on it.
    assert schemas[0] == schemas[1] and schemas[0]
    assert not set(FEATURE_ALLOWLIST) & said


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_makes_the_same_files_twice(tmp_path: Path) -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--smallest-order"])
    assert on.settings.options == WorldOptions(smallest_order=True)
    assert on.run_id == f"{default_run_id(usual.settings)}-with-smallest-order"
    # --check-repeat makes the second one in a fresh Python.
    flags = ["--smallest-order", "--check-repeat", "--out", str(tmp_path)]
    assert main([*SMALL_RUN, *flags]) == 0
