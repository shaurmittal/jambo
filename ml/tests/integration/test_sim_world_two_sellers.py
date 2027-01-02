"""The same shoe from a second seller, in a run (ml/docs/world/TWO-SELLERS.md)."""

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import asdict, replace
from datetime import date, timedelta
from functools import lru_cache

import pytest

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.interfaces import Visible
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.generate import parse
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world.brand_deals import Asked, UnsoldShoe
from jambo_ml.simulate.world.buying import Line
from jambo_ml.simulate.world.catalog import Variant
from jambo_ml.simulate.world.supply import Order
from jambo_ml.simulate.world.two_sellers import (
    LooksAround,
    SecondSeller,
    has_it,
    looks_around,
    second_seller,
)

SEED, MONDAY, DAYS = 42, date(2026, 1, 5), 150
OFF = WorldOptions(on_the_wall=True, supplier_stock=True, owner_habits=True, supplier_habits=True)
ON = replace(OFF, two_sellers=True)
# With everything that is joined: bills that go wrong, trust, smallest orders, seasons, staff.
ALL = replace(REBUILT, two_sellers=True)
WHOLESALER = SecondSeller("wholesaler-of-somebody", 0.9, 3)
EAGER = LooksAround(worth_it=0.05, pays=1.3)


@lru_cache(maxsize=8)
def lived(index: int, options: WorldOptions, days: int = DAYS) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def everywhere(
    monkeypatch: pytest.MonkeyPatch, seller: SecondSeller, owner: LooksAround = EAGER
) -> None:
    """Every shoe of the shop is at this seller too, in every size, and this owner buys."""
    monkeypatch.setattr(assembly_back_office, "second_seller", lambda *_: seller)
    monkeypatch.setattr(assembly_back_office, "looks_around", lambda *_: owner)
    monkeypatch.setattr(assembly_back_office, "has_it", lambda *_: True)


def from_there(result: RunResult, who: str = "wholesaler-of-") -> list:
    return [row for row in result.observed.purchase_orders if row.supplier_id.startswith(who)]


def test_it_is_refused_without_brands_that_run_out() -> None:
    assert WorldOptions().two_sellers is False
    with pytest.raises(ValueError, match="two_sellers is about .* It needs supplier_stock"):
        WorldOptions(two_sellers=True)
    office = world_store(SEED, 1, MONDAY, 5, OFF).back_office
    with pytest.raises(ValueError, match="second seller"):
        replace(office, stock_of=None, wanted_truly=None, two_sellers=True)


def test_switched_off_nobody_asks_for_a_second_seller(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object) -> None:
        raise AssertionError("somebody asked for a second seller")

    for name in ("second_seller", "looks_around", "has_it"):
        monkeypatch.setattr(assembly_back_office, name, never)
    lived.__wrapped__(1, OFF, 40)
    with pytest.raises(AssertionError, match="second seller"):
        lived.__wrapped__(1, ON, 40)


def test_the_manifest_says_what_the_owner_is_like() -> None:
    was, now = (
        dict(world_store(SEED, 0, MONDAY, 1, options).source["resolved"]) for options in (OFF, ON)
    )
    told = now.pop("two_sellers")
    assert now == was
    assert told["owner"] == asdict(
        looks_around(SEED, world_store(SEED, 0, MONDAY, 1, ON).store.store_id)
    )
    assert 0 < told["shoes"] < told["of"]


@pytest.mark.parametrize("index", [0, 3])
def test_every_order_there_has_a_reason(index: int, monkeypatch: pytest.MonkeyPatch) -> None:
    """Cheaper, or the brand had said that it has none, and the wholesaler had the size."""
    monkeypatch.setattr(assembly_back_office, "looks_around", lambda *_: EAGER)
    result = lived.__wrapped__(index, ALL)
    store = world_store(SEED, index, MONDAY, DAYS, ALL).store.store_id
    rows = {row.variant_id: row for row in result.observed.catalog}
    answers = defaultdict(list)
    for row in result.observed.supplier_answers:
        answers[row.variant_id].append(row)
    for row in from_there(result):
        item = rows[row.variant_id]
        seller = second_seller(SEED, store, item.supplier_id, (item.style_id, item.color))
        assert row.supplier_id == seller.supplier_id != item.supplier_id
        assert (row.promised_day - row.day).days == seller.lead_days
        assert has_it(SEED, seller, row.variant_id, row.day)
        said = any(
            answer.day <= row.day and (answer.more_from_day or date.max) > row.day
            for name, listed in answers.items()
            for answer in listed
            # A shoe that is not made any more is gone in every size. A size comes back.
            if name == row.variant_id
            or (
                answer.more_from_day is None
                and (rows[name].style_id, rows[name].color) == (item.style_id, item.color)
            )
        )
        assert EAGER.goes_there(seller, brand_is_out=said), row
    assert from_there(result)
    assert not reconcile(result.observed, result.hidden)


def test_what_is_cheaper_is_bought_there(monkeypatch: pytest.MonkeyPatch) -> None:
    everywhere(monkeypatch, WHOLESALER)
    result = lived.__wrapped__(3, ALL)
    there = from_there(result)
    assert len(there) > 30
    # A brand can send a new price list during the run.
    brand_asks = defaultdict(set)
    for row in (*result.observed.catalog, *result.observed.price_list_changes):
        brand_asks[row.variant_id].add(row.cost_cents)
    for row in there:
        known = {WHOLESALER.cents(cents) for cents in brand_asks[row.variant_id]}
        assert row.unit_cost_cents in known - brand_asks[row.variant_id]
    plans = {row.order_id: row for row in result.hidden.delivery_plans}
    bills = {
        row.reference: row
        for row in result.observed.postings
        if row.kind == "invoice" and row.reference.startswith("wholesaler-of-")
    }
    last = max(row.day for row in result.observed.store_days)
    assert sum(row.units * row.unit_cost_cents for row in there if row.promised_day < last) <= sum(
        bill.cents for bill in bills.values()
    )
    for row in there:
        plan = plans[row.order_id]
        assert (plan.arrives_day, plan.units_to_receive) == (row.promised_day, row.units)
        assert plan.units_to_cancel == 0
    # It gives no credit: what it sends is due on the day it comes.
    assert all(bill.due_day == bill.day for bill in bills.values())
    assert not reconcile(result.observed, result.hidden)


def test_seasons_and_launches_still_come_from_the_brand(monkeypatch: pytest.MonkeyPatch) -> None:
    everywhere(monkeypatch, WHOLESALER)
    result = lived.__wrapped__(3, ALL)
    launch = {row.variant_id: row.launch_day for row in result.observed.catalog}
    first = {}
    for row in sorted(result.observed.purchase_orders, key=lambda row: row.day):
        if launch[row.variant_id] > MONDAY:
            first.setdefault(row.variant_id, row)
    assert first
    assert not [row for row in first.values() if row.supplier_id.startswith("wholesaler-of-")]
    far = [r for r in result.observed.purchase_orders if r.promised_day - r.day > timedelta(45)]
    assert far
    assert not [row for row in far if row.supplier_id.startswith("wholesaler-of-")]


def test_what_is_due_for_a_season_is_never_asked_for_elsewhere(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    everywhere(monkeypatch, WHOLESALER)
    asks, seen = WorldBackOffice._or_elsewhere, []

    def watched(office: WorldBackOffice, line: Line, row: Variant, today: date) -> Line:
        got = asks(office, line, row, today)
        seen.append((line.season is not None, got is line))
        return got

    monkeypatch.setattr(WorldBackOffice, "_or_elsewhere", watched)
    lived.__wrapped__(3, ALL, 90)
    for_a_season = [same for due, same in seen if due]
    assert for_a_season
    assert all(for_a_season)
    assert not all(same for due, same in seen if not due)


def test_who_only_asks_when_the_brand_is_out_waits_for_its_answer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    everywhere(monkeypatch, WHOLESALER, LooksAround(worth_it=None, pays=1.3))
    result = lived.__wrapped__(3, ALL)
    there = from_there(result)
    assert there
    rows = {row.variant_id: row for row in result.observed.catalog}
    told = {}
    for row in result.observed.supplier_answers:
        shoe = rows[row.variant_id].style_id, rows[row.variant_id].color
        told[shoe] = min(row.day, told.get(shoe, row.day))
    for row in there:
        item = rows[row.variant_id]
        assert told[item.style_id, item.color] <= row.day


def test_no_brand_takes_back_what_came_from_somebody_else(monkeypatch: pytest.MonkeyPatch) -> None:
    everywhere(monkeypatch, WHOLESALER)
    send, offered, kept = WorldBackOffice._send_back, set(), set()

    def watched(
        office: WorldBackOffice, today: date, visible: Visible, ordered: set[str]
    ) -> tuple[str, ...]:
        ask = office._accounts.ask

        def spy(day: date, shoes: Sequence[UnsoldShoe], **rest: object) -> tuple[Asked, ...]:
            offered.update(shoe.item for shoe in shoes)
            assert not {tuple(shoe.item.split("/")) for shoe in shoes} & office._from_others
            return ask(day, shoes, **rest)

        monkeypatch.setattr(office._accounts, "ask", spy)
        back = send(office, today, visible, ordered)
        monkeypatch.setattr(office._accounts, "ask", ask)
        kept.update("/".join(item) for item in office._from_others)
        return back

    monkeypatch.setattr(WorldBackOffice, "_send_back", watched)
    lived.__wrapped__(3, ALL, 90)
    assert offered & kept, "no shoe was offered to its brand before some came from elsewhere"


def test_no_carton_brings_what_is_ordered_elsewhere(monkeypatch: pytest.MonkeyPatch) -> None:
    everywhere(monkeypatch, WHOLESALER)
    swap, place, told = assembly_back_office.cartons_instead, WorldBackOffice._place_elsewhere, []

    def cartons(*given: object) -> object:
        told.append(given[2])
        return swap(*given)

    def elsewhere(office: WorldBackOffice, order: Order) -> object:
        assert order.variant_id in told[-1]
        return place(office, order)

    monkeypatch.setattr(assembly_back_office, "cartons_instead", cartons)
    monkeypatch.setattr(WorldBackOffice, "_place_elsewhere", elsewhere)
    result = lived.__wrapped__(3, replace(ALL, cartons=True), 60)
    assert told
    assert from_there(result)


def test_nobody_goes_there_who_does_not_want_to(monkeypatch: pytest.MonkeyPatch) -> None:
    everywhere(monkeypatch, WHOLESALER, LooksAround(worth_it=None, pays=None))
    never = lived.__wrapped__(3, ALL, 60)
    without = lived.__wrapped__(3, replace(ALL, two_sellers=False), 60)
    assert never.observed == without.observed
    assert never.hidden == without.hidden


def test_a_short_run_is_the_beginning_of_a_longer_one(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(assembly_back_office, "looks_around", lambda *_: EAGER)
    short, long = lived.__wrapped__(3, ALL, 60), lived.__wrapped__(3, ALL, 90)

    def orders(result: RunResult) -> list[tuple]:
        last = MONDAY + timedelta(days=59)
        rows = [row for row in result.observed.purchase_orders if row.day <= last]
        return [(r.day, r.variant_id, r.supplier_id, r.units, r.unit_cost_cents) for r in rows]

    assert orders(short) == orders(long)
    assert any(row[2].startswith("wholesaler-of-") for row in orders(short))


def test_the_command_takes_it() -> None:
    small = ["--seed", "42", "--stores", "1", "--days", "7", "--first-day", "2026-01-05"]
    on = parse([*small, "--on-the-wall", "--supplier-stock", "--two-sellers"])
    assert on.settings.options == WorldOptions(
        on_the_wall=True, supplier_stock=True, two_sellers=True
    )
