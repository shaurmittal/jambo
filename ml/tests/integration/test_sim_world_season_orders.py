"""Orders for a season that go out before a brand closes its book (docs/world/SEASON-ORDERS.md).

The world has the rule (world/season_orders.py) and tests of its own. These tests hold the runtime
to its part: who orders what and when, for which day the box is promised, what the owner counts it
against, that nobody buys twice for one season, and that no record says which shoes these are.
"""

import json
from collections import Counter, defaultdict
from collections.abc import Callable, Mapping, Sequence
from copy import deepcopy
from dataclasses import asdict, dataclass, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path
from types import MappingProxyType

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import rows_of

from jambo_ml.simulate import assembly, assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import StoreScenario, Visible
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.buying import Line
from jambo_ml.simulate.world.catalog import Variant
from jambo_ml.simulate.world.core_styles import season_of
from jambo_ml.simulate.world.owner_pay import LOOKS_BACK_DAYS, weekly_spending
from jambo_ml.simulate.world.rescues import Trouble
from jambo_ml.simulate.world.season_orders import (
    Book,
    OrdersAhead,
    ahead_terms,
    book_of,
    orders_ahead,
    shown_on,
)
from jambo_ml.simulate.world.smallest_order import SmallestOrder, TakesMore
from jambo_ml.simulate.world.supplier_stock import NoneLeft, none_left
from jambo_ml.simulate.world.supply import Fulfillment, Order

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)

OFF = WorldOptions(core_styles=True)
ON = replace(OFF, season_orders=True)
# Every setting that is wired. The audit's list can have this one in it one day, so it is switched
# off here and not left to the list.
ALL_BUT = replace(
    EVERYTHING, smallest_order=True, price_rises=True, runs_small=True, season_orders=False
)
ALL = replace(ALL_BUT, season_orders=True)
BOTH, IDS = [ON, ALL], ["with core styles only", "with everything"]
SMALL_RUN = ["--seed", "7", "--stores", "1", "--days", "7", "--first-day", "2026-01-05"]
STORES = (3, 5)
LONG = 330


@dataclass(frozen=True)
class Asked:
    """One evening on which some orders for a season could go out."""

    day: date
    wanted: Sequence[Order]
    out_cents: int
    a_week_cents: float
    sent: Sequence[Order]  # what the owner dares to order


@dataclass(frozen=True)
class Went:
    """An order for a season that went out, and what this owner still knew of it as a new style."""

    order: Order
    new: bool


@dataclass(frozen=True)
class Planned:
    """One question to the world's buying routine."""

    day: date
    lines: Mapping[str, Line]
    more: Mapping[str, object]


@dataclass(frozen=True)
class Life:
    """A store that lived, and what its owner asked."""

    scenario: StoreScenario
    result: RunResult
    office: WorldBackOffice
    asked: Sequence[Asked]
    planned: Sequence[Planned]
    went: Sequence[Went]

    @property
    def ahead(self) -> dict[str, Order]:
        return {one.order.order_id: one.order for one in self.went}


def live(index: int, options: WorldOptions, days: int) -> Life:
    offices, asked, planned, went = [], [], [], []
    today, new = [MONDAY], [frozenset()]
    order_ahead, place_ahead = WorldBackOffice._order_ahead, WorldBackOffice._place_ahead
    evening, plan = WorldBackOffice.evening, assembly_back_office.plan
    dare = getattr(assembly_back_office, "as_many_as_they_dare", None)

    def seen(office: WorldBackOffice, day: BusinessDay, visible: Visible) -> object:
        offices[:] = [office]  # the run works on a copy of its own
        today[0] = day.day
        return evening(office, day, visible)

    def ahead(office: WorldBackOffice, day: date, lines: Sequence[Line]) -> object:
        # A style is new until any size of it was ordered, worked out here by itself.
        first = {
            line.visible.variant_id
            for line in lines
            if line.announced_launch is not None and not line.launch_ordered
        }
        known = {
            line.visible.variant_id.split("/")[1]
            for line in lines
            if line.visible.variant_id not in first
        }
        new[0] = frozenset(name for name in first if name.split("/")[1] not in known)
        return order_ahead(office, day, lines)

    def places(office: WorldBackOffice, order: Order, starts: date) -> object:
        went.append(Went(order, order.variant_id in new[0]))
        return place_ahead(office, order, starts)

    def dares(rule: OrdersAhead, wanted: Sequence[Order], out: int, a_week: float) -> object:
        sent = dare(rule, wanted, out, a_week)
        asked.append(Asked(today[0], tuple(wanted), out, a_week, sent))
        return sent

    def plans(
        seed: int, store: str, day: date, lines: Sequence[Line], *a: object, **m: object
    ) -> object:
        planned.append(Planned(day, {x.visible.variant_id: x for x in lines}, m))
        return plan(seed, store, day, lines, *a, **m)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(WorldBackOffice, "evening", seen)
        patch.setattr(WorldBackOffice, "_order_ahead", ahead)
        patch.setattr(WorldBackOffice, "_place_ahead", places)
        patch.setattr(assembly_back_office, "as_many_as_they_dare", dares, raising=False)
        patch.setattr(assembly_back_office, "plan", plans)
        scenario = world_store(SEED, index, MONDAY, days, options)
        result = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    return Life(scenario, result, *(offices or [None]), asked, planned, went)


lived = lru_cache(maxsize=16)(live)


def open_units(result: RunResult) -> Callable[[str, date], int]:
    """How many units of an order are still to come once a day is over, by what really came."""
    units = {row.order_id: row.units for row in result.observed.purchase_orders}
    settled = defaultdict(list)
    for plan in result.hidden.delivery_plans:
        settled[plan.order_id].append(
            (plan.arrives_day, plan.units_to_receive + plan.units_to_cancel)
        )

    def on(order_id: str, day: date) -> int:
        return units[order_id] - sum(count for due, count in settled[order_id] if due <= day)

    return on


def next_season(office: WorldBackOffice, variant_id: str, day: date) -> date:
    """The first day of the first season of a shoe that is still to come."""
    row = office._row[variant_id]
    begins = office.style_seasons.begins[row.style_id, row.color]
    length = office.style_seasons.rule.season_days
    start, end = season_of(begins, length, day)
    return start if start > day else season_of(begins, length, end + DAY)[0]


# --- Off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().season_orders is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD


def test_the_command_takes_it_with_core_styles() -> None:
    on = parse([*SMALL_RUN, "--core-styles", "--season-orders"])
    assert on.settings.options == ON
    assert on.run_id.startswith(default_run_id(parse(SMALL_RUN).settings))
    assert "season-orders" in on.run_id


def test_it_is_refused_where_nothing_says_what_is_a_seasons_shoe() -> None:
    with pytest.raises(ValueError, match="season_orders is about .* It needs core_styles"):
        WorldOptions(season_orders=True)
    office = world_store(SEED, 1, MONDAY, 10, WorldOptions()).back_office
    with pytest.raises(ValueError, match="seasonal"):
        replace(office, season_orders=True)


def test_switched_off_nobody_draws_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked when a brand closes its book")

    for name in ("book_of", "shown_on"):
        monkeypatch.setattr(assembly, name, never)
    for name in ("book_of", "orders_ahead", "ahead_terms", "as_many_as_they_dare"):
        monkeypatch.setattr(assembly_back_office, name, never)
    for options in (OFF, ALL_BUT, replace(ON, buying=False), replace(ALL, buying=False)):
        scenario = world_store(SEED, 3, MONDAY, 5, options)
        assert "season_orders" not in scenario.source["resolved"]
        run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def test_without_an_owner_it_changes_nothing() -> None:
    off, on = (lived(5, replace(o, buying=False), 60) for o in (ALL_BUT, ALL))
    name = on.scenario.store.store_id
    assert rows_of(on.result, name) == rows_of(off.result, name)


def test_an_owner_with_a_simple_rule_orders_nothing_ahead() -> None:
    """They know no season's shoe. The brand still shows its new styles as early."""
    life = lived(5, replace(ALL, buying_rule="last_month"), 60)
    assert not life.asked
    said = life.scenario.source["resolved"]["season_orders"]
    assert said["orders_ahead"] is None and said["books"]


# --- Written down ---


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_the_manifest_has_each_book_and_the_habit_and_nothing_else_moves(
    options: WorldOptions,
) -> None:
    kinds = set()
    for index in range(6):
        on = world_store(SEED, index, MONDAY, 365, options)
        off = world_store(SEED, index, MONDAY, 365, replace(options, season_orders=False))
        now, was = dict(on.source["resolved"]), dict(off.source["resolved"])
        said = now.pop("season_orders")
        json.dumps(on.source)
        for name in ("collections", "core_styles", "supplier_stock", "price_rises", "runs_small"):
            # These tell of the shoes that the store hears of in the run, and those are more now.
            assert (name in now) is (name in was)
            now.pop(name, None), was.pop(name, None)
        for name in ("supplier_terms", "supplier_habits", "one_shipment", "carton_terms"):
            # And these of everybody who sells the store something, so it can be some more.
            assert was.pop(name, {}).items() <= now.pop(name, {}).items()
        if options is ALL:
            for name in ("billing_rules", "smallest_order", "supplier_credit"):
                now.pop(name), was.pop(name)
        assert now == was
        assert said["orders_ahead"] == asdict(orders_ahead(SEED, on.store.store_id))
        assert said["books"].keys() == {row.supplier_id for row in on.demand.rows}
        for name, book in said["books"].items():
            drawn = book_of(SEED, name)
            kinds.add(drawn.closes_days is None)
            # What a brand that sells from stock would show, and when, does nothing.
            shows = None if drawn.closes_days is None else drawn.shows_days
            assert book == {"closes_days": drawn.closes_days, "shows_days": shows}
    assert kinds == {True, False} or options is ON


def test_new_styles_are_on_the_list_before_the_book_closes() -> None:
    earlier = later = 0
    for index in (1, 3, 5, 7):
        on, off = (world_store(SEED, index, MONDAY, 365, o) for o in (ALL, ALL_BUT))
        was = {row.variant_id: row for row in off.demand.rows}
        now = {row.variant_id: row for row in on.demand.rows}
        assert was.keys() <= now.keys()
        last = MONDAY + 364 * DAY
        for name, row in now.items():
            assert row.announced is None or MONDAY < row.announced <= last
            if name not in was:
                # Without the book the store would hear of it after the run.
                later += 1
                assert row.launch > last
                continue
            old = was[name]
            assert replace(row, announced=old.announced) == old
            day = shown_on(book_of(SEED, row.supplier_id), row.launch, old.announced)
            assert row.announced == (day if day is not None and day > MONDAY else None)
            earlier += row.announced != old.announced
        said = on.source["resolved"]["collections"]
        # With steady_start a style can be left out of the range, and the numbers go on after it.
        drawn = off.source["resolved"]
        opening = drawn.get("styles_drawn", drawn["styles"])
        assert on.source["resolved"]["styles"] == drawn["styles"]
        new = [r for r in on.demand.rows if int(r.style_id.rpartition("-")[2]) >= opening]
        assert said["arrival_days"] == sorted({row.launch.isoformat() for row in new})
        assert said["styles_added"] == len({row.style_id for row in new})
    assert earlier > 100 and later > 20


def test_a_longer_run_begins_with_the_shorter_one() -> None:
    short, long = lived(3, ALL, 90), lived(3, ALL, LONG)
    name = short.scenario.store.store_id
    assert any(asked.sent for asked in short.asked)
    last = MONDAY + 88 * DAY
    assert rows_of(short.result, name, last) == rows_of(long.result, name, last)


# --- Who orders what, and when ---


@pytest.mark.parametrize("index", STORES)
def test_an_order_for_a_season_goes_out_before_the_book_closes(index: int) -> None:
    life = lived(index, ALL, LONG)
    office, rule = life.office, orders_ahead(SEED, life.scenario.store.store_id)
    early = office.policy.launch_buffer_days
    placed = {row.order_id: row for row in life.result.observed.purchase_orders}
    listed = {row.variant_id: row.available_at.date() for row in life.result.observed.catalog}
    first = later = 0
    for order_id, order in life.ahead.items():
        row = placed[order_id]
        assert (row.variant_id, row.day, row.units) == (order.variant_id, order.placed, order.units)
        assert row.day >= listed[row.variant_id]
        book = book_of(SEED, row.supplier_id)
        starts = next_season(office, row.variant_id, row.day)
        away = (starts - row.day).days
        assert row.promised_day == max(row.day + DAY, starts - early * DAY)
        if row.day == MONDAY:
            first += 1
            assert 1 <= away <= book.closes_days + rule.sent_days
        else:
            later += 1
            assert book.closes_days <= away <= book.closes_days + rule.sent_days
        style = office._row[row.variant_id].style_id
        assert style not in office.style_seasons.called_core
    assert first and later
    assert reconcile(life.result.observed, life.result.hidden) == ()


@pytest.mark.parametrize("index", STORES)
def test_nobody_buys_twice_for_a_season(index: int) -> None:
    life = lived(index, ALL, LONG)
    got = Counter()
    for row in life.result.observed.receipts:
        got[row.order_id] += row.received_units
    called_off = {
        row.order_id: row.day
        for row in life.result.observed.receipts
        if row.cancelled_units and not got[row.order_id]
    }
    seasons = defaultdict(list)
    for order in life.ahead.values():
        season = next_season(life.office, order.variant_id, order.placed)
        seasons[order.variant_id, season].append(order)
    for orders in seasons.values():
        for before, after in zip(orders, orders[1:], strict=False):
            assert called_off[before.order_id] <= after.placed
    assert len(seasons) > 40
    # And nobody asks the usual routine for that season either.
    looked = 0
    for planned in life.planned:
        if "sales_from" in planned.more:
            continue
        for (name, season), orders in seasons.items():
            last = orders[-1]
            line = planned.lines.get(name)
            if line is None or not last.placed <= planned.day < season:
                continue
            if planned.day < called_off.get(last.order_id, date.max):
                looked += 1
                assert line.season is None or line.season.starts < season
    assert looked > 1000


def test_a_shoe_whose_season_is_on_is_ordered_for_the_next_one_as_if_none_were_there() -> None:
    on = there = 0
    for index in STORES:
        life = lived(index, ALL, LONG)
        length = life.office.style_seasons.rule.season_days
        records = {
            (row.variant_id, row.day): row.recorded_units for row in life.result.observed.snapshots
        }
        for planned in life.planned:
            if "sales_from" not in planned.more:
                continue
            for name, line in planned.lines.items():
                row = life.office._row[name]
                begins = life.office.style_seasons.begins[row.style_id, row.color]
                start, _ = season_of(begins, length, planned.day)
                assert line.season.starts == next_season(life.office, name, planned.day)
                assert line.season.days == length
                if start <= planned.day:
                    on += records.get((name, planned.day), 0) > 0
                    assert line.visible.recorded == line.visible.on_order == 0
                elif row.launch <= planned.day:
                    there += line.visible.recorded > 0
                    assert line.visible.recorded == records[name, planned.day]
    assert on and there


def test_they_wait_for_no_fixed_evening_and_for_no_money(monkeypatch: pytest.MonkeyPatch) -> None:
    """The brand's date decides, and the bill comes with the box."""
    life = lived(3, ALL, LONG)
    assert life.office.policy.order_days.on_fixed_days
    assert len({order.placed.weekday() for order in life.ahead.values()}) > 1

    broke = replace(life.scenario.back_office, opening_cash=0, expected_buying=None)
    scenario = replace(life.scenario, days=1, back_office=broke)
    result = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    waits = [(row.promised_day - row.day).days for row in result.observed.purchase_orders]
    assert sum(wait > 60 for wait in waits) > 5


@pytest.mark.parametrize("index", STORES)
def test_nobody_has_more_out_than_they_dare(index: int) -> None:
    """Both sums are worked out again from the store's own tables."""
    life = lived(index, ALL, LONG)
    rule, still = orders_ahead(SEED, life.scenario.store.store_id), open_units(life.result)
    left_out = 0
    for asked in life.asked:
        units = [order.units for order in asked.wanted]
        assert units == sorted(units, reverse=True)
        assert set(asked.sent) <= set(asked.wanted)
        assert asked.out_cents == sum(
            still(name, asked.day) * order.terms.unit_cents
            for name, order in life.ahead.items()
            if order.placed < asked.day
        )
        sent = sum(order.units * order.terms.unit_cents for order in asked.sent)
        if sent:
            assert asked.out_cents + sent <= rule.at_most_weeks * asked.a_week_cents
        left_out += len(asked.wanted) - len(asked.sent)
    assert left_out


@pytest.mark.parametrize("index", STORES)
def test_a_week_is_what_the_goods_cost_that_were_sold_lately(index: int) -> None:
    life = lived(index, replace(ALL, price_rises=False), LONG)
    observed, planned = life.result.observed, life.scenario.back_office.planned_goods_cents
    cost = {row.variant_id: row.cost_cents for row in observed.catalog}
    closes = {row.day: row.closes_at for row in observed.store_days}
    assert life.asked[0].day == MONDAY and life.asked[0].sent and planned > 0
    for asked in life.asked:
        # On the first evenings the owner still goes by their plan for the days before.
        days = min((asked.day - MONDAY).days + 1, LOOKS_BACK_DAYS)
        since = closes.get(asked.day - days * DAY)
        sold = sum(
            cost[row.variant_id]
            for row in observed.sales
            if row.available_at <= closes[asked.day] and (since is None or row.available_at > since)
        )
        week = weekly_spending(sold, days, planned_cents=planned)
        assert asked.a_week_cents == pytest.approx(week)


def test_the_plan_of_the_first_day_is_there_without_an_owner_who_takes_a_pay() -> None:
    office = world_store(SEED, 1, MONDAY, 5, ON).back_office
    assert office.owner_pay is None and office.planned_goods_cents > 0
    assert world_store(SEED, 1, MONDAY, 5, OFF).back_office.planned_goods_cents == 0


# --- What is out ---


@pytest.mark.parametrize("index", STORES)
def test_what_is_far_away_counts_neither_as_spent_nor_as_on_its_way(index: int) -> None:
    """Worked out from what was ordered and what came, for every question to the routine."""
    life = lived(index, ALL, LONG)
    rule, still = orders_ahead(SEED, life.scenario.store.store_id), open_units(life.result)
    orders = defaultdict(list)
    for row in life.result.observed.purchase_orders:
        orders[row.variant_id].append(row)
    far_ones = 0
    for planned in life.planned:
        if "sales_from" in planned.more:
            continue
        horizon, reserved = planned.day + rule.counts_days * DAY, 0
        for name, line in planned.lines.items():
            near = 0
            for row in orders[name]:
                ahead = row.order_id in life.ahead
                # Tonight's orders for a season are placed first, and all others after this.
                if row.day > planned.day or (row.day == planned.day and not ahead):
                    continue
                units = still(row.order_id, planned.day)
                if ahead and row.promised_day > horizon:
                    far_ones += units > 0
                    continue
                near += units
                reserved += units * row.unit_cost_cents
            assert line.visible.on_order == near, (name, planned.day)
        assert planned.more["reserved_cents"] == reserved
    assert far_ones > 1000


def test_what_goes_home_still_goes_by_all_of_it() -> None:
    life = lived(3, ALL, LONG)
    with pytest.MonkeyPatch.context() as patch:
        told, over = [], assembly_back_office.over_cents

        def watched(*args: object, **more: int) -> int:
            told.append(more["on_order_cents"])
            return over(*args, **more)

        patch.setattr(assembly_back_office, "over_cents", watched)
        again = live(3, ALL, 3)
    placed = [row for row in again.result.observed.purchase_orders if row.day == MONDAY]
    # On the second evening all that was ordered on the first is still out, but for what came.
    still = open_units(again.result)
    assert told[1] == sum(still(r.order_id, MONDAY + DAY) * r.unit_cost_cents for r in placed)
    assert life.ahead


def some_office(**changes: object) -> tuple[WorldBackOffice, str, date]:
    """An owner with one order out for next season, and its variant."""
    office = world_store(SEED, 3, MONDAY, 60, replace(ALL, supplier_bills=False)).back_office
    office = replace(office, **changes)
    name = next(
        row.variant_id
        for row in office.rows
        if (row.style_id, row.color) in office._seasons_begin and row.launch <= MONDAY
    )
    return office, name, next_season(office, name, MONDAY)


def order_ahead(office: WorldBackOffice, name: str, starts: date, units: int = 12) -> Order:
    terms = replace(office.terms[name], pack=1, minimum=1, lead_days=(starts - MONDAY).days - 14)
    order = Order(f"{MONDAY}/{name}", name, MONDAY, units, terms)
    office._place_ahead(order, starts)
    return order


@pytest.mark.parametrize(
    ("received", "cancelled", "open_again"), [(12, 0, False), (2, 10, False), (0, 12, True)]
)
def test_only_an_order_that_is_called_off_leaves_the_season_open(
    received: int, cancelled: int, open_again: bool
) -> None:
    office, name, starts = some_office(late_patience=False)
    row = office._row[name]
    near = starts - 10 * DAY
    assert office._season_buy(row, near) is not None
    # What was bought for the season that is on, or was, stays bought.
    office._season_bought[name] = MONDAY
    order = order_ahead(office, name, starts)
    assert office._season_buy(row, near) is None
    office._coming.clear()
    event = Fulfillment(f"{order.order_id}/final", near, received, cancelled)
    office._settle(order, event, near)
    assert (office._season_buy(row, near) is not None) is open_again
    assert office._season_bought[name] == MONDAY
    # A year later it is another season.
    assert office._season_buy(row, starts + 360 * DAY) is not None


def test_a_wait_of_months_says_nothing_about_a_supplier() -> None:
    office, name, starts = some_office(late_patience=False)
    supplier = office._row[name].supplier_id
    order = order_ahead(office, name, starts)
    office._coming.clear()
    day = order.promised
    office._settle(order, Fulfillment(f"{order.order_id}/final", day, 12, 0), day)
    assert office._observed_lead_days(supplier) is None


@pytest.mark.parametrize("index", STORES)
def test_nobody_drops_a_shoe_that_they_have_on_order_for_its_next_season(index: int) -> None:
    life = lived(index, ALL, LONG)
    dropped = {(row.style_id, row.color): row.day for row in life.result.hidden.range_drops}
    still = open_units(life.result)
    assert dropped and life.ahead
    for name, order in life.ahead.items():
        row = life.office._row[order.variant_id]
        day = dropped.get((row.style_id, row.color), date.min)
        starts = next_season(life.office, order.variant_id, order.placed)
        # What comes too late for its season is one of the leftovers.
        assert not (order.placed <= day < starts and still(name, day))


def test_an_owner_who_buys_nothing_new_orders_nothing_ahead(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        assembly_back_office,
        "what_to_buy",
        lambda rule, on, line, *, closing: replace(line, dropped=True, season=None),
    )
    life = live(5, ALL, 3)
    assert not any(asked.sent for asked in life.asked)


# --- One evening, by hand ---


class Evening(Exception):
    """Carries one evening out of a run, at the moment when the orders for a season go out."""


@lru_cache(maxsize=2)
def first_evening(options: WorldOptions = ALL) -> tuple[WorldBackOffice, Sequence[Line]]:
    def stop(office: WorldBackOffice, today: date, lines: Sequence[Line]) -> None:
        raise Evening(office, tuple(lines))

    scenario = world_store(SEED, 3, MONDAY, 60, options)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(WorldBackOffice, "_order_ahead", stop)
        with pytest.raises(Evening) as found:
            run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    return found.value.args


def an_evening(options: WorldOptions = ALL) -> tuple[WorldBackOffice, Sequence[Line], set[str]]:
    """An owner on their first evening, tonight's lines, and what is up for the next season."""
    office, lines = first_evening(options)
    office = deepcopy(office)
    wanted = {
        line.visible.variant_id for line in lines if office._line_ahead(line, MONDAY) is not None
    }
    return office, lines, wanted


def with_sales(line: Line, sold: int) -> Line:
    return replace(line, visible=replace(line.visible, sold_28d=sold))


def test_the_store_hears_of_a_style_on_the_day_it_is_shown_and_not_after_the_run(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(assembly, "book_of", lambda *_: Book(closes_days=100, shows_days=20))
    some = world_store(SEED, 3, MONDAY, 5, OFF).demand.rows[0]
    starts = [MONDAY + (120 + shown) * DAY for shown in (-1, 0, 1, 9, 10)]
    rows = [replace(some, launch=day, announced=day - 30 * DAY) for day in starts]
    shown = assembly._shown_before_the_book_closes(SEED, rows, MONDAY, 10)
    # The fifth is shown on the first day after the run.
    assert [row.launch for row in shown] == starts[:4]
    assert [row.announced for row in shown] == [None, None, MONDAY + DAY, MONDAY + 9 * DAY]


def test_no_refill_goes_out_ahead_and_a_pace_is_read_from_the_whole_store() -> None:
    office, lines, wanted = an_evening()
    # Every shelf is empty and nothing has sold, so nobody can tell what a size sells. The first
    # buy of a new style goes by what the owner believes, so only what is on sale is asked about.
    # The usual limit on a refill is off, as for a shoe that sells fast in its season.
    office.policy = replace(office.policy, review_days=1, skip_probability=0.0, keep_stocked=True)
    empty = [
        replace(
            line,
            visible=replace(line.visible, sold_28d=0, recorded=0, on_order=0),
            at_most=None,
        )
        for line in lines
        if line.announced_launch is None
    ]
    assert any(line.visible.variant_id in wanted for line in empty)
    assert deepcopy(office)._order_ahead(MONDAY, empty) == []
    # Only shoes that are not up for a season tonight have sold.
    others = [with_sales(line, 0 if line.visible.variant_id in wanted else 4) for line in lines]
    assert deepcopy(office)._order_ahead(MONDAY, others)


def test_an_owner_buys_deeper_or_lighter_or_not_at_all_for_the_next_season_too() -> None:
    office, lines, wanted = an_evening()
    line = next(line for line in lines if line.visible.variant_id in wanted)
    office._over, office._trouble = 0, Trouble()
    usual = office._line_ahead(line, MONDAY).season.depth
    office.owner_pay, office._over = replace(office.owner_pay, more_stock=1.5), 1
    assert office._line_ahead(line, MONDAY).season.depth == pytest.approx(1.5 * usual)
    office._over, office._trouble = 0, Trouble(on=frozenset({"light season"}))
    less = office._rescue_rule.season_cut
    assert less < 1 and office._line_ahead(line, MONDAY).season.depth == pytest.approx(less * usual)
    for trouble in (Trouble(on=frozenset({"freeze"})), Trouble(closes=MONDAY + 30 * DAY)):
        office._trouble = trouble
        assert office._line_ahead(line, MONDAY) is None


# --- With supplier_stock: a box that is made for the season ---


def what_a_supplier_says(office: WorldBackOffice, *, still_made: bool) -> tuple[Variant, date]:
    """A shoe that has a season, and an evening on which its supplier has none of this size."""
    for day in (MONDAY + ago * DAY for ago in range(300)):
        for row in office.rows:
            if (row.style_id, row.color) not in office._seasons_begin or row.launch > MONDAY:
                continue
            said = none_left(SEED, office.stock_of[row.supplier_id], row, day)
            if said is not None and (said.back is not None) is still_made:
                return row, day
    raise AssertionError("no supplier is ever out of anything")


@pytest.mark.parametrize("still_made", [True, False], ids=["out tonight", "no longer made"])
def test_only_a_shoe_that_is_no_longer_made_is_refused_for_a_season(still_made: bool) -> None:
    office = world_store(SEED, 3, MONDAY, 330, ALL).back_office
    row, day = what_a_supplier_says(office, still_made=still_made)
    starts, name = next_season(office, row.variant_id, day), row.variant_id
    terms = replace(office.terms[name], pack=1, minimum=1, lead_days=max(1, (starts - day).days))
    order = Order(f"{day}/{name}", name, day, 12, terms)
    # An order for the shelf is refused for either reason, as before.
    usual = deepcopy(office)
    _, plans = usual._place(order)
    assert usual._answers.keys() == {order.order_id}
    assert [(plan.received, plan.cancelled) for plan in plans] == [(0, 12)]
    _, plans = office._place_ahead(order, starts)
    if still_made:
        assert not office._answers
        # Its supplier can be late, or send a part, or call it off, as with every other box.
        supplier, habits = row.supplier_id, office.habits_of[row.supplier_id]
        made = assembly_back_office.deliveries(
            SEED, supplier, order, habits=habits, one_shipment=office.one_shipment
        )
        assert sum(event.received for event in made) > 0
        assert [plan.received for plan in plans] == [event.received for event in made]
    else:
        assert office._answers == {order.order_id: NoneLeft(None)}
        assert [(plan.received, plan.cancelled) for plan in plans] == [(0, 12)]


@pytest.mark.parametrize("index", STORES)
def test_in_a_run_no_order_for_a_season_is_told_to_wait_for_the_next_lot(index: int) -> None:
    life = lived(index, ALL, LONG)
    office, made_later = life.office, 0
    for order in life.ahead.values():
        row = office._row[order.variant_id]
        said = none_left(SEED, office.stock_of[row.supplier_id], row, order.placed)
        made_later += said is not None and said.back is not None
    answers = life.result.observed.supplier_answers
    told = {row.order_id: row.more_from_day for row in answers}
    assert made_later
    assert all(told[name] is None for name in told.keys() & life.ahead.keys())
    # All others are still told so.
    assert any(day is not None for day in told.values())


def test_an_owner_who_waits_for_a_size_still_orders_it_for_the_season() -> None:
    """They were told when there is more of it, and a box for the season is made for them."""
    office, lines, _ = an_evening()
    line = next(line for line in lines if not line.dropped and office._line_ahead(line, MONDAY))
    name = line.visible.variant_id
    row = office._row[name]

    class Told(Records):
        def __getattr__(self, _: str) -> Callable[..., None]:
            return lambda *_: None

    def tonight() -> Line:
        return office._line(row, MONDAY, Told(), frozenset(), frozenset())

    office._more_from[name] = MONDAY + 60 * DAY
    assert tonight().dropped
    ahead = office._line_ahead(tonight(), MONDAY)
    assert ahead is not None and not ahead.dropped
    office._not_made.add((row.style_id, row.color))
    assert office._line_ahead(tonight(), MONDAY) is None
    office._not_made.clear()
    office._dropped[row.style_id, row.color] = MONDAY
    assert office._line_ahead(tonight(), MONDAY) is None


class Records:
    """The books of a store that has sold nothing and has nothing."""

    def units_sold(self, *_: object) -> int:
        return 0

    def recorded_units(self, _: str) -> int:
        return 0


def test_an_order_for_the_next_season_is_not_for_the_one_that_is_due_tonight() -> None:
    office, name, starts = some_office()
    office._season_due[name], office._season_wants[name] = MONDAY, 12
    order_ahead(office, name, starts)
    assert name not in office._season_bought and name not in office._season_orders


def test_a_shoe_that_is_bought_for_its_next_season_is_not_judged_while_one_is_on() -> None:
    office = some_office()[0]
    length = office.style_seasons.rule.season_days
    row, end = next(
        (row, end)
        for row in office.rows
        if (begins := office._seasons_begin.get((row.style_id, row.color))) is not None
        and row.launch <= MONDAY
        for start, end in [season_of(begins, length, MONDAY)]
        if start <= MONDAY < end
    )
    item = row.style_id, row.color
    on_sale = {(row.style_id, row.color): row.launch for row in office.rows if row.launch <= MONDAY}

    def judged() -> set[tuple[str, str]]:
        found = office._range_items(MONDAY, Records(), on_sale)
        return {(one.style_id, one.color) for one in found}

    before = judged()
    assert item in before
    office._bought_ahead.add((row.variant_id, next_season(office, row.variant_id, MONDAY)))
    assert judged() == before - {item}


def test_a_careful_owner_counts_only_what_is_near() -> None:
    """A shoe became core after its order for a season went out, and its shelf is empty."""
    office, name, starts = some_office()
    row = office._row[name]
    assert office._careful is not None
    office._is_bought_again = lambda *_: True
    order_ahead(office, name, starts)
    office._note_what_is_far(MONDAY)
    assert office._most_to_refill(row, MONDAY, Records(), frozenset()) == 1
    office._note_what_is_far(starts - 15 * DAY)
    assert office._most_to_refill(row, MONDAY, Records(), frozenset()) == 0


def test_what_goes_out_ahead_is_in_no_other_order_of_that_evening(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    without = []
    whole = assembly_back_office.cartons_instead

    def watched(decided: object, offers: object, none_left: frozenset[str]) -> object:
        without.append(none_left)
        return whole(decided, offers, none_left)

    monkeypatch.setattr(assembly_back_office, "cartons_instead", watched)
    life = live(3, ALL, 1)
    names = {order.variant_id for order in life.ahead.values()}
    usual = [planned for planned in life.planned if "sales_from" not in planned.more]
    assert names and usual and without
    assert all(planned.lines[name].dropped for planned in usual for name in names)
    assert all(names <= told for told in without)


# --- With smallest_order: what a brand wants at least ---


def too_little(life: Life) -> tuple[Counter[str], list[object]]:
    """What the brands could ask for in the orders ahead of a run, and where they got too little."""
    rules, evenings = life.office.smallest_orders, defaultdict(list)
    for one in life.went:
        brand = life.office._row[one.order.variant_id].supplier_id
        evenings[one.order.placed, brand].append(one)
    asked, found = Counter(), []
    for (day, brand), sent in evenings.items():
        first = "on the first evening" if day == MONDAY else "later"
        if rules[brand].cents:
            asked["sum", first] += 1
            if (
                sum(one.order.units * one.order.terms.unit_cents for one in sent)
                < rules[brand].cents
            ):
                found.append((day, brand, "sum"))
        styles = Counter()
        for one in sent:
            if one.new:
                styles[one.order.variant_id.split("/")[1]] += one.order.units
        if rules[brand].of_a_new_style:
            asked["pairs", first] += len(styles)
            found += [
                (day, brand, style)
                for style, pairs in styles.items()
                if pairs < rules[brand].of_a_new_style
            ]
    return asked, found


@pytest.mark.parametrize("index", STORES)
def test_no_brand_gets_less_ahead_than_it_wants(index: int) -> None:
    asked, found = too_little(lived(index, ALL, LONG))
    assert not found
    assert asked["sum", "later"] > 5 and asked["sum", "on the first evening"]


@pytest.mark.parametrize("index", STORES)
def test_what_was_too_small_ahead_is_bought_near_the_season_or_not_at_all(index: int) -> None:
    life = lived(index, ALL, LONG)

    def season(order: Order) -> tuple[str, date]:
        return order.variant_id, next_season(life.office, order.variant_id, order.placed)

    went = {season(one.order) for one in life.went}
    left = {season(order) for asked in life.asked for order in asked.sent} - went
    assert left and life.office._bought_ahead <= went
    # The usual routine is asked about it when that season is near, and some of it is bought then.
    asked = {
        (name, line.season.starts)
        for planned in life.planned
        if "sales_from" not in planned.more
        for name, line in planned.lines.items()
        if line.season is not None
    }
    due = {(name, starts) for name, starts in left if starts < MONDAY + (LONG - 60) * DAY}
    bought = {row.variant_id for row in life.result.observed.purchase_orders} - {n for n, _ in went}
    assert due & asked
    assert {name for name, _ in due} & bought


def small_evening(
    cents: int, pairs: int = 0, share: float = 0.0, options: WorldOptions = ALL
) -> tuple[WorldBackOffice, Sequence[Line], dict[str, int]]:
    """The first evening of an owner whose brands all want this, and what would go out ahead."""
    office, lines, _ = an_evening(options)
    office.smallest_orders = None
    before = deepcopy(office)
    before._order_ahead(MONDAY, lines)
    wanted = {order.variant_id: order.units for order, *_ in before._ahead.values()}
    office.smallest_orders = {name: SmallestOrder(cents, pairs) for name in office.habits_of}
    office._takes_more = TakesMore(weeks=0.0, share=share)
    return office, lines, wanted


def test_what_is_too_small_ahead_stays_open_for_the_usual_buy_near_the_season() -> None:
    office, lines, wanted = small_evening(cents=10**9)
    assert wanted and office._order_ahead(MONDAY, lines) == []
    assert not office._ahead and not office._bought_ahead
    assert not any(office.book.on_order(name) for name in wanted)
    # It is asked for again on the next evening, and near the season as if nothing had been.
    assert any(office._line_ahead(line, MONDAY) for line in lines)
    for name in wanted:
        near = next_season(office, name, MONDAY) - 10 * DAY
        assert office._season_buy(office._row[name], near) is not None


def test_an_owner_who_is_a_little_short_rounds_up() -> None:
    office, lines, wanted = small_evening(cents=0)
    cost = Counter()
    for order, _ in deepcopy(office)._order_ahead(MONDAY, lines):
        cost[order.supplier_id] += order.units * order.unit_cost_cents
    brand, cents = cost.most_common(1)[0]
    for share, goes in ((0.0, False), (1.0, True)):
        # One tenth more than the owner needs of this brand.
        office, lines, _ = small_evening(cents=round(1.1 * cents), share=share)
        sent = [o for o, _ in office._order_ahead(MONDAY, lines) if o.supplier_id == brand]
        assert bool(sent) is goes
        if goes:
            assert sum(o.units * o.unit_cost_cents for o in sent) >= 1.1 * cents
            assert all(o.units >= wanted[o.variant_id] for o in sent)
            # What is on its way is what was really sent.
            assert all(office._ahead[o.order_id][1] == o.units for o in sent)


def test_a_new_style_with_too_few_pairs_stays_and_the_rest_of_the_order_goes() -> None:
    # With steady_start the opening range is on the shelf on day one, and all that this owner sends
    # ahead on the first evening is of styles that are new to their brands. Without it there is a
    # rest of the order to look at.
    launching = replace(ALL, steady_start=False)
    office, lines, wanted = small_evening(cents=0, pairs=10**6, options=launching)
    first = {
        line.visible.variant_id: line.announced_launch is not None and not line.launch_ordered
        for line in lines
    }
    known = {name.split("/")[1] for name, is_first in first.items() if not is_first}
    new = {name for name in wanted if first[name] and name.split("/")[1] not in known}
    assert new and wanted.keys() - new
    sent = {order.variant_id for order, _ in office._order_ahead(MONDAY, lines)}
    assert sent == wanted.keys() - new


def test_without_smallest_order_all_that_the_owner_dares_goes_out(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked what a brand wants at least")

    monkeypatch.setattr(assembly_back_office, "large_enough", never)
    life = live(5, replace(ALL, smallest_order=False), 120)
    dared = [order for asked in life.asked for order in asked.sent]
    assert dared and dared == [one.order for one in life.went]


# --- What is hidden ---


def test_nothing_that_a_store_can_show_says_which_orders_these_are(tmp_path: Path) -> None:
    said = {"season_order", "ahead", "closes_days", "shows_days", "sent_days", "counts_days"}
    said |= {"at_most_weeks", "season-book", "seasonal"}
    schemas = []
    for number, options in enumerate((ALL, ALL_BUT)):
        where = tmp_path / str(number)
        run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, options), "saved", where)
        manifest = (run_dir / "manifest.json").read_text(encoding="utf-8")
        assert ('"closes_days"' in manifest) is options.season_orders
        exported = export_run(run_dir, tmp_path / f"export-{number}")
        files = [p for top in (run_dir / "observed", exported) for p in top.rglob("*")]
        files = [path for path in files if path.is_file()]
        for path in files:
            assert not any(word.encode() in path.read_bytes() for word in said), path
        tables = [path for path in files if path.suffix == ".parquet"]
        schemas.append({path.name: pl.read_parquet_schema(path) for path in tables})
        hidden = {p.name: pl.read_parquet_schema(p) for p in (run_dir / "hidden").glob("*.parquet")}
        assert not [c for columns in hidden.values() for c in columns if c in said]
    # The same tables and the same columns, so nothing there marks one of them.
    assert schemas[0] == schemas[1] and schemas[0]
    assert not set(FEATURE_ALLOWLIST) & said


def test_an_order_ahead_is_named_like_every_other_one() -> None:
    life = lived(3, ALL, LONG)
    orders = life.result.observed.purchase_orders
    ahead = [row for row in orders if row.order_id in life.ahead]
    assert ahead and len(ahead) < len(orders)
    assert all(row.order_id == f"{row.day}/{row.variant_id}" for row in orders)
    assert len({row.order_id for row in orders}) == len(orders)


NO_BOOK = MappingProxyType({"closes_days": None, "shows_days": 30})


def test_brands_that_all_sell_from_stock_change_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    for module in (assembly, assembly_back_office):
        monkeypatch.setattr(module, "book_of", lambda *_: Book(**NO_BOOK))
    on, off = (live(5, options, 90) for options in (ALL, ALL_BUT))
    name = on.scenario.store.store_id
    assert not on.asked
    assert rows_of(on.result, name) == rows_of(off.result, name)
    assert ahead_terms(Book(**NO_BOOK), None, None, MONDAY, MONDAY, early_days=1) is None
