"""Owners who may take a supplier's mixed-size carton (ml/docs/world/SUPPLIERS.md).

A carton holds every size of one style and colour in a fixed ratio. With cartons on, an owner who
is about to order two or more of those sizes looks at the supplier's quotes too, and takes the
cheapest one only when it costs no more than the ordinary orders it stands in for.
"""

import json
from collections import defaultdict
from dataclasses import dataclass, fields, replace
from datetime import date, timedelta
from functools import cache
from pathlib import Path

import pytest
from test_sim_world_quarter import (
    WrittenView,
    days_from,
    rows_of,
    the_money_adds_up,
    units_that_came,
)

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.assembly_buying_rules import BUYING_RULES, cartons_instead
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.observed import ObservedLog, ObservedOrder
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.buying import Buyer, Line, Plan, plan
from jambo_ml.simulate.world.cartons import CartonOffer, CartonQuote, carton_offer
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.commitments import PurchaseLedger
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.supply import Order

SEED = 42
MONDAY = date(2026, 1, 5)
QUARTER = 90
DAY = timedelta(days=1)
# With seed 42 these take a carton in their first 90 days.
STORES = (0, 6, 10)

COMMON = WorldOptions()
CARTONS = WorldOptions(cartons=True)
# Stores 0 and 1 for 60 days, as they were before there were cartons or supplier bills. A change
# to the simulator that is meant to change every run changes this too. Then write the new one here.
SMALL_WORLD = "0195203eb3018c31c9fc7fdeddda67e49e42eb984b10fe7e658ca643bfb2c215"


# --- The rule, one evening at a time ---

SMALL, MIDDLE, LARGE = (f"store-1/style-0/black/{size}" for size in ("S", "M", "L"))
OTHER = "store-1/style-1/black/S"
CARTON = CartonOffer(
    store_id="store-1",
    supplier_id="supplier-0",
    contents=((SMALL, 1), (MIDDLE, 2), (LARGE, 1)),
    unit_cents=1000,
    lead_days=7,
    net_days=15,
    minimum_cartons=1,
    tiers=((4, 500), (8, 1000)),
)


# The only size of its style and colour.
LONE = CartonOffer("store-1", "supplier-0", ((OTHER, 1),), 1000, 7, 0, 1)


def evening(units: dict[str, int], *, left: int = 0, deferred: tuple[str, ...] = ()) -> Plan:
    """What the owner would order by the usual way, with this much money left after it."""
    orders = tuple(
        Order(f"{MONDAY}/{variant}", variant, MONDAY, n, Terms(1000))
        for variant, n in units.items()
    )
    spent = sum(units.values()) * 1000
    return Plan(spent + left, left, orders, deferred, (), ())


def offers(offer: CartonOffer = CARTON) -> dict[str, CartonOffer]:
    return {variant: offer for variant, _ in offer.contents}


def test_a_quote_that_costs_no_more_takes_the_place_of_the_orders() -> None:
    # Three cartons hold just what is wanted, for the same money.
    usual = evening({SMALL: 3, OTHER: 2, MIDDLE: 6, LARGE: 3}, left=700)
    chosen = cartons_instead(usual, offers() | offers(LONE))
    assert chosen.quotes == (CartonQuote(CARTON, 3),)
    assert [order.variant_id for order in chosen.orders] == [OTHER]
    # The money for the quote is what the twelve orders would have cost, and what was left.
    assert chosen.free_cents == 12_700


def test_a_quote_that_costs_a_cent_more_is_left_alone() -> None:
    # The third carton brings one large size nobody asked for.
    usual = evening({SMALL: 3, MIDDLE: 6, LARGE: 2}, left=1_000_000)
    chosen = cartons_instead(usual, offers())
    assert chosen.quotes == ()
    assert chosen.orders == usual.orders
    assert chosen.free_cents == 1_000_000


def test_a_price_break_can_pay_for_units_nobody_asked_for() -> None:
    # Eight cartons at 10% off are 32 units for 28,800 cents. The orders are 30 for 30,000.
    usual = evening({SMALL: 7, MIDDLE: 16, LARGE: 7})
    (quote,) = cartons_instead(usual, offers()).quotes
    assert (quote.cartons, quote.total_cents) == (8, 28_800)


def test_one_size_alone_is_never_bought_in_cartons() -> None:
    assert cartons_instead(evening({OTHER: 5}), offers(LONE)).quotes == ()


def test_nobody_orders_a_carton_with_a_size_that_the_supplier_said_is_gone() -> None:
    half = CartonOffer("store-1", "supplier-0", CARTON.contents, 1000, 7, 15, 1, ((8, 5000),))
    usual = evening({SMALL: 8, OTHER: 2, MIDDLE: 16}, left=5000)
    assert cartons_instead(usual, offers(half) | offers(LONE)).quotes
    # Also when it is one that nobody wanted. The sizes that were wanted are ordered as usual.
    chosen = cartons_instead(usual, offers(half) | offers(LONE), {LARGE})
    assert (chosen.quotes, chosen.orders, chosen.free_cents) == ((), usual.orders, 5000)
    assert cartons_instead(usual, offers(half) | offers(LONE), {OTHER}).quotes


def test_a_carton_takes_its_sizes_off_the_list_of_what_was_put_off() -> None:
    # The money did not reach the large size. At half price eight cartons bring it as well.
    usual = evening({SMALL: 8, MIDDLE: 16}, deferred=(LARGE, OTHER))
    assert cartons_instead(usual, offers()).deferred == (LARGE, OTHER)
    half = CartonOffer("store-1", "supplier-0", CARTON.contents, 1000, 7, 15, 1, ((8, 5000),))
    chosen = cartons_instead(usual, offers(half))
    assert [quote.cartons for quote in chosen.quotes] == [8]
    assert chosen.deferred == (OTHER,)


def test_an_evening_without_orders_has_no_cartons() -> None:
    chosen = cartons_instead(evening({}, left=5), {})
    assert (chosen.quotes, chosen.orders, chosen.free_cents) == ((), (), 5)


def test_the_quotes_of_an_evening_fit_in_the_money_they_free() -> None:
    second = CartonOffer("store-1", "supplier-1", ((OTHER, 1), (OTHER + "2", 1)), 1000, 7, 0, 1)
    usual = evening({SMALL: 3, OTHER: 4, MIDDLE: 6, OTHER + "2": 4, LARGE: 3})
    chosen = cartons_instead(usual, offers() | offers(second))
    assert [quote.offer for quote in chosen.quotes] == [CARTON, second]
    assert sum(quote.total_cents for quote in chosen.quotes) == chosen.free_cents == 20_000


# --- Switched off ---


def test_switched_off_a_small_world_is_the_one_it_was(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked about cartons")

    for name in ("carton_offer", "cartons_instead", "carton_deliveries_by_habit"):
        monkeypatch.setattr(assembly_back_office, name, never)
    assert COMMON.cartons is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, COMMON), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    source = world_store(SEED, 0, MONDAY, 1).source
    assert "carton_terms" not in source["resolved"]
    assert "carton_rule" not in source["interim"]


# --- Switched on ---


@dataclass(frozen=True)
class Taken:
    """One quote an owner accepted, and the free money it was accepted from."""

    quote: CartonQuote
    day: date
    free_cents: int


@cache
def lived(
    index: int, options: WorldOptions = CARTONS, days: int = QUARTER
) -> tuple[RunResult, tuple[Taken, ...]]:
    """One store's run, and every carton order its owner placed."""
    taken: list[Taken] = []
    accept = PurchaseLedger.accept_cartons

    def watched(
        book: PurchaseLedger, quote: CartonQuote, placed: date, *, free_cents: int
    ) -> tuple[Order, ...]:
        taken.append(Taken(quote, placed, free_cents))
        return accept(book, quote, placed, free_cents=free_cents)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(PurchaseLedger, "accept_cartons", watched)
        scenario = world_store(SEED, index, MONDAY, days, options)
        result = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    return result, tuple(taken)


def lines_of(result: RunResult, taken: Taken) -> dict[str, ObservedOrder]:
    """The order lines of one carton order, by variant."""
    return {
        row.variant_id: row
        for row in result.observed.purchase_orders
        if row.day == taken.day and row.variant_id in taken.quote.quantities
    }


@pytest.mark.parametrize("index", STORES)
def test_a_carton_order_is_one_order_line_for_every_size_in_it(index: int) -> None:
    result, orders = lived(index)
    assert orders
    ids = [row.order_id for row in result.observed.purchase_orders]
    assert len(ids) == len(set(ids))
    for taken in orders:
        quote, lines = taken.quote, lines_of(result, taken)
        assert {variant: row.units for variant, row in lines.items()} == quote.quantities
        for row in lines.values():
            assert row.unit_cost_cents == quote.unit_cents
            assert row.supplier_id == quote.offer.supplier_id
            assert (row.promised_day - row.day).days == quote.offer.lead_days
        assert sum(r.units * r.unit_cost_cents for r in lines.values()) == quote.total_cents


@pytest.mark.parametrize("index", STORES)
def test_a_carton_holds_all_sizes_of_the_style_and_colour(index: int) -> None:
    result, orders = lived(index)
    for taken in orders:
        run = {variant.rsplit("/", 1)[0] for variant in taken.quote.quantities}
        assert len(run) == 1
        assert taken.quote.quantities.keys() == {
            row.variant_id
            for row in result.observed.catalog
            if row.variant_id.rsplit("/", 1)[0] in run
        }


def test_what_comes_are_whole_cartons_and_matches_the_quote() -> None:
    settled = 0
    for index in STORES:
        result, orders = lived(index, days=200)
        came = units_that_came(result, f"store-{index}")
        deliveries = defaultdict(list)
        for row in result.observed.receipts:
            deliveries[row.order_id].append(row)
        for taken in orders:
            in_one = dict(taken.quote.offer.contents)
            boxes, cartons = set(), 0
            for variant, line in lines_of(result, taken).items():
                rows = deliveries[line.order_id]
                parts = tuple(
                    (
                        row.day,
                        row.delivery_id.removeprefix(line.order_id),
                        came[row.delivery_id] / in_one[variant],
                        row.cancelled_units / in_one[variant],
                    )
                    for row in rows
                )
                boxes.add(parts)
                cartons = sum(received + cancelled for *_, received, cancelled in parts)
            # Every size came on the same days, in the same number of cartons.
            assert len(boxes) == 1
            if boxes == {()}:
                continue  # still on its way when the run ends
            assert all(part[2] == int(part[2]) for part in next(iter(boxes)))
            assert cartons <= taken.quote.cartons
            settled += cartons == taken.quote.cartons
    assert settled >= 3


def test_a_carton_is_billed_by_size_and_paid_by_its_own_terms() -> None:
    billed = set()
    for index in STORES:
        result, orders = lived(index, days=200)
        carton_lines = {
            line.order_id: taken.quote
            for taken in orders
            for line in lines_of(result, taken).values()
        }
        came = units_that_came(result, f"store-{index}")
        bills = {row.reference: row for row in result.observed.postings if row.kind == "invoice"}
        for row in result.observed.receipts:
            quote = carton_lines.get(row.order_id)
            if quote is None or not came[row.delivery_id]:
                continue
            bill = bills[f"{quote.offer.supplier_id}/receipt/{row.delivery_id}"]
            assert bill.cents == came[row.delivery_id] * quote.unit_cents
            assert bill.due_day == row.day + quote.offer.net_days * DAY
            billed.add(quote.offer.net_days)
    assert billed - {assembly_back_office.NET_DAYS}


@pytest.mark.parametrize("index", STORES)
def test_until_the_first_carton_nothing_is_different(index: int) -> None:
    result, orders = lived(index)
    usual, none = lived(index, COMMON)
    assert none == ()
    before = orders[0].day - DAY
    name = f"store-{index}"
    assert rows_of(result, name, before) == rows_of(usual, name, before)
    # That evening the same is wanted, and the carton brings at least as much of it.
    lines = lines_of(result, orders[0])
    replaced = lines_of(usual, orders[0])
    assert len(replaced) >= 2
    assert all(lines[variant].units >= row.units for variant, row in replaced.items())
    cost = sum(row.units * row.unit_cost_cents for row in replaced.values())
    assert orders[0].quote.total_cents <= cost


@pytest.mark.parametrize("rule", BUYING_RULES)
@pytest.mark.parametrize("index", [0, 5, 10])
def test_an_evening_never_spends_more_than_the_owner_has_free(
    monkeypatch: pytest.MonkeyPatch, rule: str, index: int
) -> None:
    free: dict[date, int] = {}

    def watched(
        seed: int, store_id: str, day: date, lines: list[Line], policy: Buyer, **cents: int
    ) -> Plan:
        decided = plan(seed, store_id, day, lines, policy, **cents)
        free.setdefault(day, decided.available_cents)  # the first answer is about everything
        return decided

    monkeypatch.setattr(assembly_back_office, "plan", watched)
    result, orders = lived.__wrapped__(index, replace(CARTONS, buying_rule=rule))
    spent: dict[date, int] = defaultdict(int)
    for row in result.observed.purchase_orders:
        spent[row.day] += row.units * row.unit_cost_cents
    assert spent and all(cents <= free[day] for day, cents in spent.items())
    # A quote is taken from exactly what the evening's other orders leave, to the cent.
    in_cartons: dict[date, list[Taken]] = defaultdict(list)
    for taken in orders:
        in_cartons[taken.day].append(taken)
    for day, quotes in in_cartons.items():
        left = free[day] - spent[day] + sum(taken.quote.total_cents for taken in quotes)
        for taken in quotes:
            assert taken.quote.total_cents <= taken.free_cents == left
            left -= taken.quote.total_cents
    assert min(row.cash_cents for row in result.observed.cash) >= 0


def test_the_money_and_the_stock_add_up() -> None:
    for index in STORES:
        result, _ = lived(index)
        assert reconcile(result.observed, result.hidden) == ()
        the_money_adds_up(result, f"store-{index}")


def test_a_launch_bought_in_cartons_has_had_its_first_buy(monkeypatch: pytest.MonkeyPatch) -> None:
    store = business(SEED, 1)
    first = catalog(SEED, store, MONDAY)[0]
    rows = tuple(
        replace(row, launch=MONDAY + 5 * DAY, opening_units=0)
        for row in catalog(SEED, store, MONDAY)
        if (row.style_id, row.color) == (first.style_id, first.color)
    )
    # A quote that costs the same as the first buys: one unit of each size.
    offer = replace(
        carton_offer(SEED, rows),
        contents=tuple((row.variant_id, 1) for row in rows),
        minimum_cartons=1,
        tiers=(),
    )
    monkeypatch.setattr(assembly_back_office, "carton_offer", lambda *_: offer)
    monkeypatch.setattr(assembly_back_office, "buyer", lambda *_, **__: Buyer(1, 0, 1, 0))
    office = WorldBackOffice(
        seed=SEED,
        store_id=store.store_id,
        currency=store.currency,
        first_day=MONDAY,
        rows=rows,
        opening_cash=10_000_000,
        pack_limit=1,
        campaigns=False,
        cartons=True,
    )
    evenings = []
    for day in days_from(MONDAY, 4):
        office.morning(day, WrittenView())
        evenings.append(office.evening(day, WrittenView()))
    assert [len(evening.orders) for evening in evenings] == [len(rows), 0, 0, 0]


# --- Written down, and what stays hidden ---


def test_the_manifest_has_each_suppliers_terms_and_the_rule() -> None:
    (settings,) = lived(0)[0].manifest.scenario["stores"]
    source = settings["source"]
    assert source["options"]["cartons"] is True
    terms = source["resolved"]["carton_terms"]
    assert terms.keys() == source["resolved"]["supplier_terms"].keys()
    assert json.loads(json.dumps(terms)) == terms
    for taken in lived(0)[1]:
        offer = taken.quote.offer
        assert terms[offer.supplier_id] == {
            "minimum_cartons": offer.minimum_cartons,
            "tiers": [list(tier) for tier in offer.tiers],
            "net_days": offer.net_days,
        }
    assert "costs no more" in source["interim"]["carton_rule"]


def test_a_store_without_an_owner_has_no_carton_terms() -> None:
    source = world_store(SEED, 0, MONDAY, 1, replace(CARTONS, buying=False)).source
    assert "carton_terms" not in source["resolved"]


def test_nothing_the_store_can_see_says_carton() -> None:
    observed = lived(0)[0].observed
    columns, values = set(), set()
    for table in fields(ObservedLog):
        for row in getattr(observed, table.name):
            columns |= {column.name for column in fields(row)}
            values |= {value for value in vars(row).values() if isinstance(value, str)}
    columns |= {column for table in EXPORTED.values() for column in table}
    assert not any("carton" in text or "tier" in text for text in columns | values)


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--cartons"])
    assert on.settings.options == CARTONS
    assert on.run_id == f"{default_run_id(usual.settings)}-with-cartons"


def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path) -> None:
    # --check-repeat makes the second one in a fresh Python.
    assert main([*SMALL_RUN, "--cartons", "--check-repeat", "--out", str(tmp_path)]) == 0
