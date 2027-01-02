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
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.realism.gate import troubles
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, read_observed, run_fingerprint
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.buying import Line, Plan
from jambo_ml.simulate.world.careful_refills import CarefulRefills
from jambo_ml.simulate.world.cartons import CartonOffer
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.core_styles import CoreRule, StyleSeasons
from jambo_ml.simulate.world.smallest_order import (
    SmallestOrder,
    TakesMore,
    large_enough,
    smallest_order,
    takes_more,
)
from jambo_ml.simulate.world.supply import Fulfillment, Order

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
# Without price_rises: Records below has one cost for a shoe, and it is that of the first day.
# Without season_orders and hits_again: a shoe that is bought once can fill up no order here.
# Without steady_start: the new shoes of the first weeks are what is too small here.
ALL_BUT = replace(
    EVERYTHING,
    new_openings=True,
    wrong_boxes=True,
    price_rises=False,
    season_orders=False,
    hits_again=False,
    steady_start=False,
    smallest_order=False,
)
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
    """A store that lived, with every evening on which the rule was asked about the orders."""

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
        # It is asked again about one brand when the reason is looked for. That decides nothing.
        if rules is scenario.back_office.smallest_orders:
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
        assert sorted(evening.too_small) == [(name, "sum") for name in sorted(wanted)]
        assert evening.deferred == ()
        assert all(office.book.on_order(name) == 0 for name in names)
        assert (office.book.cash_cents, office.book.reserved_cents) == (before, 0)
    three_a_week = sold(rows, 3)
    wanted = units_of(free.evening(days[3], WrittenView(shelf, three_a_week)))
    evening = office.evening(days[3], WrittenView(shelf, three_a_week))
    # The whole of it goes, once, and is as large as if nothing had ever waited.
    assert units_of(evening) == wanted and sum(wanted.values()) >= 20
    assert evening.deferred == evening.too_small == ()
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
    assert evening.deferred == evening.too_small == ()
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
    assert dict(evening.too_small) == dict.fromkeys(pairs, "pairs")
    assert evening.deferred == ()
    # No first buy was made, so the owner still wants one on the next evening.
    assert not office._first_buy
    evening = office.evening(days_from(MONDAY, 2)[1], view)
    assert dict(evening.too_small) == dict.fromkeys(pairs, "pairs")
    assert evening.deferred == ()
    # Whoever takes a pair more gets the shoe, and it is a first buy from then on.
    office = an_office(monkeypatch, old + new, SmallestOrder(0, too_few), TakesMore(0, 1))
    evening = office.evening(today, view)
    assert sum(units_of(evening)[name] for name in pairs) == too_few
    assert office._first_buy.keys() == pairs
    assert units_of(office.evening(days_from(MONDAY, 2)[1], view)).keys() & pairs == set()


@pytest.mark.parametrize(
    ("came", "cancelled", "waits"),
    [(None, 0, False), (2, 0, False), (2, 2, False), (0, 4, True)],
    ids=["on its way", "some came", "the rest never comes", "nothing ever comes"],
)
def test_once_a_size_was_ordered_the_style_is_no_new_one(
    came: int | None, cancelled: int, waits: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    """By the owner's own books: an order counts while it is open, and when some of it came."""
    rows = new_style(3)
    first, *others = (row.variant_id for row in rows)
    today, tomorrow = days_from(MONDAY, 2)
    view = WrittenView({}, {})
    office = an_office(monkeypatch, rows, SmallestOrder(0, 24))
    evening = office.evening(today, view)
    assert dict(evening.too_small) == dict.fromkeys((first, *others), "pairs")
    order = Order("first-size", first, today.day, 4, office.terms[first])
    office._place(order)
    if came is not None:
        box = "first-size/final" if came + cancelled == 4 else "first-size/partial"
        office._settle(order, Fulfillment(box, tomorrow.day, came, cancelled), tomorrow.day)
    evening = office.evening(tomorrow, view)
    if waits:
        assert dict(evening.too_small) == dict.fromkeys((first, *others), "pairs")
    else:
        assert evening.too_small == ()
        assert units_of(evening).keys() == set(others)


def test_a_size_that_comes_later_of_a_style_on_sale_is_no_new_style(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = sizes(3)
    later = replace(rows[2], launch=MONDAY + 10 * DAY, opening_units=0)
    office = an_office(monkeypatch, (*rows[:2], later), SmallestOrder(0, 24))
    evening = office.evening(days_from(MONDAY, 1)[0], WrittenView({}, sold(rows[:2], 1)))
    assert evening.too_small == ()
    assert later.variant_id in units_of(evening)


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


@pytest.mark.parametrize(
    ("core", "fast", "refilled", "again"),
    [(True, False, 0.0, True), (False, False, 1.0, False), (False, True, 0.0, False),
     (False, True, 1.0, True)],
    ids=["core", "seasonal", "a hit that is not refilled", "a hit that is refilled"],
)  # fmt: skip
def test_a_shoe_that_is_bought_once_for_its_season_fills_no_order(
    core: bool, fast: bool, refilled: float, again: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    """There is less of it than of the other one that could fill the order up."""
    rows = (*sizes(2), *(replace(row, launch=MONDAY) for row in new_style(1)))
    first, second, other = (row.variant_id for row in rows)
    item, begins = (rows[2].style_id, rows[2].color), MONDAY - 40 * DAY
    called = frozenset({rows[0].style_id} | ({rows[2].style_id} if core else set()))
    seasons = StyleSeasons(
        CoreRule(0.4, 0.1, 0.1, 120, 1.0, refilled, 0.9), called, called, {item: begins}
    )
    monkeypatch.setattr(
        WorldBackOffice, "_what_sells_fast", lambda *_: frozenset({item} if fast else ())
    )
    office = an_office(
        monkeypatch, rows, SmallestOrder(24_000, 0), TakesMore(100, 0), style_seasons=seasons
    )
    office._season_bought[other] = begins  # and the buy for this season was made
    view = WrittenView({first: 0, second: 20, other: 12}, sold(rows, 1))
    found = units_of(office.evening(days_from(MONDAY, 1)[0], view))
    assert sum(found.values()) == 24
    assert (other in found) is again


def test_a_careful_owner_still_buys_again_what_they_need_none_of_tonight(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Their limit is about tonight. They have not decided against the shoe."""
    rows = sizes(3)
    first, second, third = (row.variant_id for row in rows)
    monkeypatch.setattr(
        assembly_back_office, "careful_refills", lambda *_: CarefulRefills(14, 4.0, 2.5)
    )
    office = an_office(
        monkeypatch, rows, SmallestOrder(24_000, 0), TakesMore(100, 0), careful_refills=True
    )
    office._refilled[third] = 9  # more than was sold
    view = WrittenView({first: 0, second: 20, third: 12}, sold(rows, 1))
    today = days_from(MONDAY, 1)[0]
    assert office._line(rows[2], today.day, view).at_most == 0
    assert third in units_of(office.evening(today, view))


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
        # There was money for what the owner wanted, so money is not what it waits for.
        assert evening.too_small == (() if goes else ((name, "sum"),))
        assert evening.deferred == ()


def test_the_cartons_are_looked_at_afterwards_and_with_the_money_that_is_left(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """What was added is spent, and what waits is not."""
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
        more += spent > 0
        less += spent < 0
        # What the money did not cover stays what it was.
        rest = {"orders": (), "remaining_cents": 0}
        assert replace(then, **rest) == replace(first, **rest)
    assert more and less


def test_a_refill_that_the_money_cut_short_and_then_waits_is_put_off_for_money(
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
    # The money came first. So it is no order that was only too small.
    assert evening.too_small == ()


def test_without_the_money_for_one_the_others_can_be_too_small(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Three sizes at 40 dollars each are enough for the brand. The free money is for two."""
    rows = sizes(3)
    view, today = WrittenView({}, sold(rows, 1)), days_from(MONDAY, 1)[0]
    rich = an_office(monkeypatch, rows, SmallestOrder(12_000, 0))
    assert sum(units_of(rich.evening(today, view)).values()) == 12
    office = an_office(monkeypatch, rows, SmallestOrder(12_000, 0), opening_cash=8_000)
    office.policy = replace(office.policy, cash_buffer_bps=0)
    evening = office.evening(today, view)
    assert evening.orders == ()
    (no_money,), too_small = evening.deferred, dict(evening.too_small)
    assert too_small.keys() == {row.variant_id for row in rows} - {no_money}
    assert set(too_small.values()) == {"sum"}


def test_what_a_carton_brings_after_all_is_not_put_off(monkeypatch: pytest.MonkeyPatch) -> None:
    rows = sizes(3)
    names = [row.variant_id for row in rows]

    def without_the_last(
        _: date, orders: Sequence[Order], **told: object
    ) -> tuple[tuple[Order, ...], tuple[str, ...]]:
        return tuple(o for o in orders if o.variant_id != names[2]), (names[2],)

    monkeypatch.setattr(assembly_back_office, "large_enough", without_the_last)
    view, today = WrittenView({}, sold(rows, 1)), days_from(MONDAY, 1)[0]
    waits = an_office(monkeypatch, rows).evening(today, view)
    assert units_of(waits).keys() == set(names[:2])
    assert [name for name, _ in waits.too_small] == names[2:]
    # At a tenth of the price nobody buys the two sizes apart, and the carton has all three.
    office = an_office(monkeypatch, rows, cartons=True)
    contents = tuple((name, 4) for name in names)
    offer = CartonOffer(STORE.store_id, "brand-0", contents, 100, 7, 30, 1)
    office.carton_offers = dict.fromkeys(names, offer)
    evening = office.evening(today, view)
    assert units_of(evening).keys() == set(names)
    assert evening.too_small == ()


def new_style(count: int, brand: str = "brand-0", skip: int = 1) -> tuple[Variant, ...]:
    """So many sizes of a shoe that launches in ten days, and is not here yet."""
    styles = defaultdict(list)
    for row in catalog(SEED, STORE, MONDAY):
        styles[row.style_id].append(row)
    rows = list(styles.values())[skip][:count]
    assert len(rows) == count
    return tuple(
        replace(
            row, supplier_id=brand, launch=MONDAY + 10 * DAY, cost_cents=1000, price_cents=2600,
            opening_units=0,
        )
        for row in rows
    )  # fmt: skip


@pytest.mark.parametrize(
    ("cents", "pairs", "more", "why"),
    [
        # Eight pairs of the old shoe and six of the new one are wanted, at 10 dollars.
        (0, 9, 0.0, {"new": "pairs"}),
        (20_000, 0, 0.0, {"new": "sum", "old": "sum"}),
        # The new one has too few pairs, and without it the rest is too little as well.
        (20_000, 9, 0.0, {"new": "pairs", "old": "sum"}),
        (9_000, 9, 0.0, {"new": "pairs", "old": "sum"}),
        (8_000, 9, 0.0, {"new": "pairs"}),
        # This owner would have taken the pairs that the new one lacks. Then it is the sum.
        (40_000, 9, 0.5, {"new": "sum", "old": "sum"}),
        (17_000, 9, 0.5, {}),
    ],
)
def test_it_is_written_down_what_was_too_small(
    cents: int, pairs: int, more: float, why: dict[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    old, new = sizes(2), new_style(3)
    view, today = WrittenView({}, sold(old, 1)), days_from(MONDAY, 1)[0]
    free = units_of(an_office(monkeypatch, old + new, SmallestOrder(0, 0)).evening(today, view))
    wanted = [sum(free[row.variant_id] for row in rows) for rows in (old, new)]
    assert wanted == [8, 6]
    office = an_office(monkeypatch, old + new, SmallestOrder(cents, pairs), TakesMore(0, more))
    evening = office.evening(today, view)
    expected = {
        row.variant_id: why[what]
        for what, rows in (("old", old), ("new", new))
        for row in rows
        if what in why
    }
    assert dict(evening.too_small) == expected and len(evening.too_small) == len(expected)
    assert units_of(evening).keys() == free.keys() - expected.keys()
    assert evening.deferred == ()


@pytest.mark.parametrize(("spent_before", "why"), [(True, "pairs"), (False, "sum")])
def test_what_another_brand_took_from_the_purse_first_counts(
    spent_before: bool, why: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The first brand is filled up with the last of the money, or it waits and spends nothing.

    The second one's new shoe is three pairs short. With the money for them the shoe has its pairs
    and only the sum is too small. Without it the pairs are.
    """
    old, new = sizes(2), new_style(3, "brand-1")
    # Fourteen pairs are wanted. There is money for five more.
    office = an_office(monkeypatch, old + new, more=TakesMore(52, 1), opening_cash=19_000)
    office.policy = replace(office.policy, cash_buffer_bps=0)
    office.smallest_orders = {
        "brand-0": SmallestOrder(12_000 if spent_before else 90_000, 0),
        "brand-1": SmallestOrder(50_000, 9),
    }
    evening = office.evening(days_from(MONDAY, 1)[0], WrittenView({}, sold(old, 1)))
    found = dict(evening.too_small)
    assert sum(units_of(evening).values()) == (12 if spent_before else 0)
    assert {found[row.variant_id] for row in new} == {why}
    assert all((row.variant_id in found) != spent_before for row in old)
    assert evening.deferred == ()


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
        self.style: defaultdict[str, set[str]] = defaultdict(set)
        for row in log.catalog:
            self.style[row.variant_id.split("/")[1]].add(row.variant_id)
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
    looked = first_buys = other_sizes = 0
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
                alone = records.is_new(order.variant_id, asked.day)
                # The style is new as long as no size of it, in any colour, was ever ordered.
                is_new = alone and all(
                    records.is_new(name, asked.day)
                    # Also when it never came, and another size was rung up as this one.
                    and not (options.sold_is_established and records.sold_by(name, asked.day))
                    for name in records.style[order.variant_id.split("/")[1]]
                )
                assert (order.variant_id in asked.told["new"]) == is_new
                first_buys += is_new
                other_sizes += alone and not is_new
    assert looked > 1000 and first_buys > 50 and other_sizes > 5


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_in_a_whole_store_no_shoe_that_is_bought_once_fills_an_order(
    options: WorldOptions, monkeypatch: pytest.MonkeyPatch
) -> None:
    ask = WorldBackOffice._as_large_as_the_brands_want
    counts: Counter[str] = Counter()

    def watched(office: WorldBackOffice, today: date, lines: list[Line], *more: object) -> tuple:
        decided = more[0]
        then, _ = answer = ask(office, today, lines, *more)
        before = {order.variant_id: order.units for order in decided.orders}
        line_of = {line.visible.variant_id: line for line in lines}
        for order in then.orders:
            name = order.variant_id
            line = line_of[name]
            if order.units <= before.get(name, 0):
                continue
            seasonal = name.split("/")[1] not in office._core
            # What is ordered tonight as a buy for a season, or for a launch, can be made larger.
            once = line.season is not None or line.announced_launch is not None
            counts["core" if not seasonal else "a larger buy" if once else "refilled"] += 1
            assert not seasonal or once or line.at_most is None
        return answer

    monkeypatch.setattr(WorldBackOffice, "_as_large_as_the_brands_want", watched)
    for index in STORES:
        lived.__wrapped__(index, options)
    # Few, since an owner adds no size that would then last beyond their own weeks.
    assert counts["core"] > 3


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
    # An owner seldom fills up: what would last beyond their own weeks is not added.
    assert min(counts.values()) > 5 and len(counts) == 3


def test_what_a_closeout_brings_that_evening_does_not_wait(monkeypatch: pytest.MonkeyPatch) -> None:
    """A brand sold off a size on the evening its order was too small, and that stopped the run."""
    waits: list[str] = []
    brought: set[tuple[date, str]] = set()
    ask = WorldBackOffice._as_large_as_the_brands_want

    def asked(office: WorldBackOffice, *evening: object) -> tuple:
        answer = ask(office, *evening)
        waits[:] = [name for name, _ in answer[1]]
        return answer

    def sold_off(office: WorldBackOffice, today: date, *_: object) -> list:
        if not waits:
            return []
        brought.add((today, waits[0]))
        terms = replace(office.terms[waits[0]], pack=1, minimum=1)
        return [office._place(Order(f"{today}/{waits[0]}", waits[0], today, 1, terms))]

    monkeypatch.setattr(WorldBackOffice, "_as_large_as_the_brands_want", asked)
    monkeypatch.setattr(WorldBackOffice, "_look_at_closeouts", sold_off)
    scenario = world_store(SEED, STORES[-1], MONDAY, LONG, ON)
    hidden = run_batch(run_id="r", seed=SEED, scenarios=[scenario], code_revision="t").hidden
    still = {(row.day, row.variant_id) for row in hidden.orders_too_small}
    assert len(brought) >= 2
    assert not brought & still


def put_off_in(result: RunResult) -> set[tuple[date, str]]:
    """Every evening and variant that was put off, for either reason."""
    rows = (*result.hidden.deferred_orders, *result.hidden.orders_too_small)
    found = {(row.day, row.variant_id) for row in rows}
    assert len(found) == len(rows), "one line is put off once an evening, for one reason"
    return found


@dataclass
class Plans:
    """What the owner planned on every evening, before any brand was asked, and the cartons."""

    decided: list[Plan]
    chosen: list[CartonChoice]

    def for_money(self) -> list[set[str]]:
        """By evening, what the money did not cover or not all of. A carton can bring it yet."""
        return [
            set(plan.deferred + plan.trimmed) - in_cartons(choice)
            for plan, choice in zip(self.decided, self.chosen, strict=True)
        ]


def in_cartons(choice: CartonChoice) -> set[str]:
    return {name for quote in choice.quotes for name in quote.quantities}


def planned(patch: pytest.MonkeyPatch) -> Plans:
    plans = Plans([], [])
    decide, choose = WorldBackOffice._decide, assembly_back_office.cartons_instead

    def decides(self: WorldBackOffice, *about: object) -> Plan:
        plans.decided.append(decide(self, *about))
        return plans.decided[-1]

    def chooses(*about: object) -> CartonChoice:
        plans.chosen.append(choose(*about))
        return plans.chosen[-1]

    patch.setattr(WorldBackOffice, "_decide", decides)
    patch.setattr(assembly_back_office, "cartons_instead", chooses)
    return plans


@pytest.mark.parametrize("index", STORES)
def test_what_waits_for_money_and_what_is_too_small_are_told_apart(
    index: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Together they are all that was put off, as when one table held both."""
    plans = planned(monkeypatch)
    life = lived.__wrapped__(index, ALL, LONG)
    hidden = life.result.hidden
    money, small = defaultdict(set), defaultdict(dict)
    for row in hidden.deferred_orders:
        money[row.day].add(row.variant_id)
    for row in hidden.orders_too_small:
        small[row.day][row.variant_id] = row.too_small
    before = 0
    evenings = zip(life.asked, plans.decided, plans.chosen, plans.for_money(), strict=True)
    for asked, plan, choice, no_money in evenings:
        assert money[asked.day] == no_money
        waits = set(asked.waits) - in_cartons(choice)
        assert small[asked.day].keys() == waits - no_money
        # What the one list held: the money's, then what waits, and what was cut short otherwise.
        both = plan.deferred + asked.waits
        both += tuple(name for name in plan.trimmed if name not in asked.waits)
        before += len(set(both) - in_cartons(choice))
        # And why, worked out from what was sent.
        sent = {asked.brand_of[order.variant_id] for order in asked.sent}
        pairs: Counter[str] = Counter()
        for order in asked.orders:
            pairs[order.variant_id.split("/")[1]] += order.units
        for name, why in small[asked.day].items():
            wants = asked.rules[asked.brand_of[name]]
            if why == "pairs":
                assert name in asked.told["new"]
                assert pairs[name.split("/")[1]] < wants.of_a_new_style
            else:
                assert asked.brand_of[name] not in sent and wants.cents
    assert before == len(put_off_in(life.result)) > 0
    assert index == 2 or {why for day in small.values() for why in day.values()} == {"sum", "pairs"}


def test_the_gate_and_the_report_count_only_what_the_money_did_not_cover(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Gate row 6 judges by the share of the ordering evenings on which money was short."""
    plans = planned(monkeypatch)
    run_dir = make_dataset(Settings(SEED, 4, SHORT, MONDAY, ALL), "saved", tmp_path)
    log, hidden = read_observed(run_dir), read_hidden(run_dir)
    assert hidden.orders_too_small and hidden.deferred_orders
    evenings = [(row.store_id, row.day) for row in log.store_days]
    short = {evening for evening, names in zip(evenings, plans.for_money(), strict=True) if names}
    ordering = short | {(row.store_id, row.day) for row in log.purchase_orders}
    found = {row["store_id"]: row["short"] for row in troubles(run_dir).iter_rows(named=True)}
    for name in {store_id for store_id, _ in evenings}:
        of_store = [evening for evening in ordering if evening[0] == name]
        assert found[name] == pytest.approx(
            sum(evening in short for evening in of_store) / len(of_store)
        )
    said = measure_run(run_dir).hidden.deferred_orders
    assert said.evenings_with_a_line_put_off == len(short)
    assert said.lines_put_off == sum(map(len, plans.for_money()))


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_what_waits_is_not_ordered_and_is_wanted_again(options: WorldOptions) -> None:
    """Neither lost nor ordered twice. Many of the sizes that had to wait go on a later evening."""
    waited, went = set(), set()
    for index in STORES:
        life = lived(index, options)
        log = life.result.observed
        ordered = {(row.day, row.variant_id) for row in log.purchase_orders}
        assert len(ordered) == len(log.purchase_orders)
        put_off = put_off_in(life.result)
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
    assert len(went) > 20 and len(went) > len(waited) / 4


def test_a_new_style_that_waits_is_wanted_on_every_evening_until_it_goes() -> None:
    """With an owner who orders whenever they notice something, there is no other evening for it."""
    options = replace(ON, order_days=False, core_styles=False)
    seen = 0
    for index in STORES:
        life = lived(index, options)
        put_off = put_off_in(life.result)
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
    said = {"smallest_order", "of_a_new_style", "takes_more", "TakesMore", "too_small"}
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
        there = [path.name for path in run_dir.rglob("*too_small*")]
        assert there == (["synthetic_hidden_orders_too_small.parquet"] if number == 0 else [])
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
