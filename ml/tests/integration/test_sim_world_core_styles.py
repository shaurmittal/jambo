"""Stores that tell core styles from seasonal ones (ml/docs/world/CORE-STYLES.md)."""

from collections import defaultdict
from dataclasses import replace
from datetime import date, timedelta

import pytest
from test_sim_world_collections import PROPOSED

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world import core_styles
from jambo_ml.simulate.world.core_styles import CoreRule

SEED = 42
MONDAY = date(2026, 1, 5)
SMALL = 14  # few shoppers, so a year is quick
OFF = replace(
    PROPOSED, collections=True, catalog_habits=True, owner_habits=True, first_buys_by_sales=True
)
ON = replace(OFF, core_styles=True)
NO_EXCEPTIONS = CoreRule(0.4, 0.1, 0.1, 120, 1.0, 0.0, 0.9)


def lived(options: WorldOptions, days: int = 90) -> tuple:
    scenario = world_store(SEED, SMALL, MONDAY, days, options)
    ((observed, hidden),) = run_stores(run_id="synthetic-v1-test", scenarios=[scenario])
    return scenario, observed, hidden


def test_the_manifest_says_what_was_drawn_and_nothing_else_moves() -> None:
    off, on = (
        dict(world_store(SEED, SMALL, MONDAY, 1, options).source["resolved"])
        for options in (OFF, ON)
    )
    drawn = on.pop("core_styles")
    assert on == off
    assert set(drawn) == {
        *("core_share", "mistaken", "wanted_after", "season_days", "depth", "refilled_share"),
        "remembers",
        *("core", "seasonal", "called_core"),
    }
    assert drawn["core"] and drawn["seasonal"]


def test_all_core_is_what_every_owner_did_before(monkeypatch: pytest.MonkeyPatch) -> None:
    all_core = replace(NO_EXCEPTIONS, core_share=1.0, mistaken=0.0)
    monkeypatch.setattr(core_styles, "core_rule", lambda *_: all_core)
    monkeypatch.setattr(core_styles, "core_styles", lambda *a: frozenset(a[3]))
    (_, before, _), (_, after, _) = lived(OFF), lived(ON)
    assert before.purchase_orders == after.purchase_orders
    assert (before.sales, before.cash) == (after.sales, after.cash)


def test_a_seasonal_size_is_bought_once_a_season(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(core_styles, "core_rule", lambda *_: NO_EXCEPTIONS)
    scenario, observed, hidden = lived(replace(ON, cartons=False), 365)
    office = scenario.back_office
    seasonal = {
        row.variant_id: office._seasons_begin[row.style_id, row.color]
        for row in office.rows
        if row.style_id not in office._core
    }
    days = defaultdict(list)
    for order in observed.purchase_orders:
        if order.variant_id in seasonal:
            days[order.variant_id].append(order.day)
    cancelled = {row.variant_id for row in observed.receipts if row.cancelled_units}
    assert len(days) > 10
    for name, evenings in days.items():
        if name not in cancelled:
            # At most the season on the first day, the next one and the one after the year.
            assert len(evenings) <= 3
            for early, late in zip(evenings, evenings[1:], strict=False):
                assert late - early > timedelta(days=30)
    core = [o for o in observed.purchase_orders if o.variant_id not in seasonal]
    assert len(core) > len(office._core)
    assert reconcile(observed, hidden) == ()


def test_the_exceptions_are_the_seasonal_items_that_sell_fast(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def orders(refilled_share: float) -> tuple[list, int]:
        rule = replace(NO_EXCEPTIONS, refilled_share=refilled_share)
        monkeypatch.setattr(core_styles, "core_rule", lambda *_: rule)
        scenario, observed, _ = lived(replace(ON, cartons=False), 200)
        seasonal = {
            row.variant_id
            for row in scenario.back_office.rows
            if row.style_id not in scenario.back_office._core
        }
        orders = observed.purchase_orders
        return orders, sum(order.variant_id in seasonal for order in orders)

    none, few = orders(0.0)
    assert orders(1.0)[1] > few
    # An owner to whom nothing sells fast makes no exception, however willing.
    monkeypatch.setattr(assembly_back_office, "fast_items", lambda *_: frozenset())
    assert orders(1.0)[0] == orders(0.0)[0] == none


def test_an_owner_remembers_only_the_seasonal_items_they_had_before() -> None:
    scenario = world_store(SEED, SMALL, MONDAY, 365, ON)
    office = scenario.back_office
    launch = {(row.style_id, row.color): row.launch for row in office.rows}
    assert office._last_season
    assert set(office._last_season) == {
        item for item in office._seasons_begin if launch[item] <= MONDAY
    }
    assert not world_store(SEED, SMALL, MONDAY, 365, OFF).back_office._last_season


def a_year_of(store: int, options: WorldOptions) -> tuple:
    scenario = world_store(SEED, store, MONDAY, 480, options)
    ((observed, _),) = run_stores(run_id="synthetic-v1-test", scenarios=[scenario])
    return scenario.back_office, observed


def test_a_season_begins_at_the_full_price() -> None:
    marked = 0
    for store in (SMALL, 3, 5):
        office, observed = a_year_of(store, replace(ON, markdowns=True, campaigns=False))
        posted = defaultdict(list)
        for change in observed.price_changes:
            posted[change.variant_id].append((change.day, change.discount_bps))
        for row in office.rows:
            begins = office._seasons_begin.get((row.style_id, row.color))
            if begins is None:
                continue
            for day in (MONDAY + timedelta(days=n) for n in range(30, 480)):
                start, _ = core_styles.season_of(begins, office._core_rule.season_days, day)
                if start != day or start <= row.launch:
                    continue
                before = [bps for when, bps in posted[row.variant_id] if when < day]
                now = [bps for when, bps in posted[row.variant_id] if when <= day]
                marked += bool(before and before[-1])
                assert not now or now[-1] == 0
    assert marked > 3  # or there would have been nothing to end


def test_nobody_drops_what_is_bought_for_its_season_or_has_just_begun_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    kind = assembly_back_office.WorldBackOffice
    look = kind._look_at_the_range
    dropped = []

    def watched(office: assembly_back_office.WorldBackOffice, today: date, visible: object) -> None:
        had = set(office._dropped)
        look(office, today, visible)
        for item in set(office._dropped) - had:
            begins = office._seasons_begin.get(item)
            if begins is None:
                continue
            start, _ = core_styles.season_of(begins, office._core_rule.season_days, today)
            bought = [
                office._season_bought.get(row.variant_id)
                for row in office.rows
                if (row.style_id, row.color) == item
            ]
            on_order = start > today and any(b is not None and b[0] == start for b in bought)
            dropped.append(on_order or 0 <= (today - start).days < 28)

    monkeypatch.setattr(kind, "_look_at_the_range", watched)
    for store in (SMALL, 3, 5):
        a_year_of(store, replace(ON, range_drops=True, level_shelves=True))
    assert len(dropped) > 10
    assert not any(dropped)


def test_under_a_simple_rule_shoppers_have_seasons_and_the_owner_does_not() -> None:
    simple = replace(OFF, buying_rule="last_month", core_styles=True)
    scenario, _, hidden = lived(simple, 30)
    assert scenario.back_office._core_rule is None
    before = lived(replace(simple, core_styles=False), 30)[2]
    assert [r.first_choice for r in before.outcomes] != [r.first_choice for r in hidden.outcomes]
    # As many come and ask. Only what they ask for is another shoe.
    assert abs(len(before.outcomes) - len(hidden.outcomes)) <= 0.1 * len(before.outcomes) + 5
