"""Stores that tell core styles from seasonal ones (ml/docs/world/CORE-STYLES.md)."""

from collections import Counter, defaultdict
from dataclasses import replace
from datetime import date, timedelta

import pytest
from test_sim_world_collections import PROPOSED

from jambo_ml.simulate import assembly, assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world import core_styles
from jambo_ml.simulate.world.core_styles import CoreRule
from jambo_ml.simulate.world.promotions import Campaign
from jambo_ml.simulate.world.supply import Fulfillment, Order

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


def sized(monkeypatch: pytest.MonkeyPatch, options: WorldOptions, store: int = SMALL) -> tuple:
    """A store that lives a year, and per variant the evenings its season buy was sized."""
    monkeypatch.setattr(core_styles, "core_rule", lambda *_: NO_EXCEPTIONS)
    plan, wants = assembly_back_office.plan, defaultdict(list)

    def watched(*args: object, **more: object) -> object:
        decided = plan(*args, **more)
        ordered = {order.variant_id: order.units for order in decided.orders}
        for name, units in decided.season_wants:
            wants[name].append((args[2], units, ordered.get(name, 0)))
        return decided

    monkeypatch.setattr(assembly_back_office, "plan", watched)
    scenario = world_store(SEED, store, MONDAY, 365, options)
    ((observed, hidden),) = run_stores(run_id="synthetic-v1-test", scenarios=[scenario])
    return scenario.back_office, observed, hidden, wants


def test_a_seasonal_size_is_bought_once_a_season(monkeypatch: pytest.MonkeyPatch) -> None:
    office, observed, hidden, wants = sized(monkeypatch, replace(ON, cartons=False))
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
    checked = 0
    for name, evenings in days.items():
        # A buy that was cut short, or that nobody could size, is made good later.
        whole = {day for day, wanted, ordered in wants[name] if ordered >= wanted}
        if name not in cancelled and whole >= set(evenings):
            checked += 1
            # At most the season on the first day, the next one and the one after the year.
            assert len(evenings) <= 3
            for early, late in zip(evenings, evenings[1:], strict=False):
                assert late - early > timedelta(days=30)
    assert checked > 10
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


def test_a_seasonal_hit_stays_fast_until_it_is_back(monkeypatch: pytest.MonkeyPatch) -> None:
    kind = assembly_back_office.WorldBackOffice
    note, kept = kind._note_what_sells_fast, []

    def watched(office: assembly_back_office.WorldBackOffice, today: date, visible: object) -> None:
        before = dict(office._fast)
        note(office, today, visible)
        there, new = office._had_stock[-1][1], office._what_sells_fast(today, visible)
        for item in before:
            names = office._fast.get(item, frozenset())
            # Sizes that sold out one after another are all still its sizes.
            assert item not in office._fast or before[item] <= names
            if item not in new and item in office._fast:
                kept.append((item, today))
                assert 2 * len(names - there) >= len(names) > 0

    monkeypatch.setattr(kind, "_note_what_sells_fast", watched)
    office, _ = a_year_of(3, replace(ON, careful_refills=False))
    seasonal = Counter(item for item, _ in kept if item[0] not in office._core)
    # The proof alone forgets a shoe within days of its selling out.
    assert max(seasonal.values()) > 14


def over_before_the_run(office: assembly_back_office.WorldBackOffice, begins: date) -> bool:
    return core_styles.season_of(begins, office._core_rule.season_days, MONDAY)[0] > MONDAY


def test_an_owner_remembers_only_the_seasonal_items_they_had_before() -> None:
    scenario = world_store(SEED, SMALL, MONDAY, 365, ON)
    office = scenario.back_office
    launch = {(row.style_id, row.color): row.launch for row in office.rows}
    assert office._last_season
    assert set(office._last_season) == {
        item
        for item, begins in office._seasons_begin.items()
        if launch[item] == MONDAY or (launch[item] < MONDAY and over_before_the_run(office, begins))
    }
    # One that came shortly before the run is in its first season, so nobody remembers a last one.
    assert any(launch[i] < MONDAY and i not in office._last_season for i in office._seasons_begin)
    assert not world_store(SEED, SMALL, MONDAY, 365, OFF).back_office._last_season


def a_year_of(store: int, options: WorldOptions) -> tuple:
    scenario = world_store(SEED, store, MONDAY, 480, options)
    ((observed, _),) = run_stores(run_id="synthetic-v1-test", scenarios=[scenario])
    return scenario.back_office, observed


def test_the_memory_is_told_against_the_average_of_the_range(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(core_styles, "core_rule", lambda *_: NO_EXCEPTIONS)
    office = world_store(SEED, SMALL, MONDAY, 365, ON).back_office
    # All of the range had a season that was over before the run. So all of it is remembered, and
    # together it is usual. A few hits must not make every item look like a good one.
    office._seasons_begin = {(r.style_id, r.color): date(2025, 6, 1) for r in office.rows}
    told = office._remember_last_season()
    assert set(told) == {(r.style_id, r.color) for r in office.rows if r.launch <= MONDAY}
    assert max(told.values()) > 1.5
    assert sum(told.values()) / len(told) == pytest.approx(1)


def test_an_owner_remembers_the_seasons_they_saw(monkeypatch: pytest.MonkeyPatch) -> None:
    went, looked = assembly_back_office.how_a_season_went, []

    def watched(**known: float) -> float:
        looked.append((known, went(**known)))
        return looked[-1][1]

    ran, evening = [], assembly_back_office.WorldBackOffice.evening

    def seen(office: assembly_back_office.WorldBackOffice, *args: object) -> object:
        ran[:] = [office]  # the run works on a copy of its own
        return evening(office, *args)

    monkeypatch.setattr(assembly_back_office, "how_a_season_went", watched)
    monkeypatch.setattr(assembly_back_office.WorldBackOffice, "evening", seen)
    _, observed = a_year_of(SMALL, replace(ON, late_entries=False))
    office = ran[0]
    assert len(looked) > 5
    # Worked out again from the store's tables, for every season that was over in the run.
    sold = Counter()
    for sale in observed.sales:
        sold[sale.variant_id, sale.day] += sale.units
    there = {(row.variant_id, row.day) for row in observed.snapshots if row.recorded_units > 0}
    row_of, days = {row.variant_id: row for row in office.rows}, office._core_rule.season_days
    again = Counter()
    for item, begins in office._seasons_begin.items():
        names = [n for n, r in row_of.items() if (r.style_id, r.color) == item]
        launch = min(row_of[n].launch for n in names)
        day, units, evenings = MONDAY, 0, 0
        while day < MONDAY + timedelta(days=480):
            start, _ = core_styles.season_of(begins, days, day)
            if start <= day and launch <= day:
                units += sum(sold[n, day] for n in names)
                evenings += sum((n, day) in there or sold[n, day] > 0 for n in names)
            elif evenings >= core_styles.LEAST_DAYS:
                again[units, evenings] += 1
                units = evenings = 0
            day += timedelta(days=1)
    assert again == Counter((known["sold"], known["evenings"]) for known, _ in looked)


def test_a_store_opens_with_little_of_what_is_out_of_season(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def opened(store: int) -> tuple:
        return world_store(SEED, store, MONDAY, 60, ON).back_office

    after = {store: opened(store) for store in range(6)}
    monkeypatch.setattr(assembly, "stock_in_season", lambda rows, _: tuple(rows))
    now = before = 0
    for store, office in after.items():
        old = {row.variant_id: row.opening_units for row in opened(store).rows}
        new = {row.variant_id: row.opening_units for row in office.rows}
        per_size = Counter(), Counter()
        for row in office.rows:
            per_size[0][row.size_index] += old[row.variant_id]
            per_size[1][row.size_index] += new[row.variant_id]
            assert (old[row.variant_id] > 0) == (new[row.variant_id] > 0)
            start = office._season_start(row, MONDAY)
            if start is not None and start - MONDAY > timedelta(days=30):
                before += old[row.variant_id]
                now += new[row.variant_id]
        assert per_size[0] == per_size[1]
    assert now < 0.7 * before


def test_owners_find_out_what_sells_all_year(monkeypatch: pytest.MonkeyPatch) -> None:
    wrong = replace(NO_EXCEPTIONS, core_share=0.5, mistaken=0.2)
    monkeypatch.setattr(core_styles, "core_rule", lambda *_: wrong)
    ran, evening = [], assembly_back_office.WorldBackOffice.evening

    def seen(office: assembly_back_office.WorldBackOffice, *args: object) -> object:
        ran[:] = [office]  # the run works on a copy of its own
        return evening(office, *args)

    monkeypatch.setattr(assembly_back_office.WorldBackOffice, "evening", seen)
    right = false = 0
    for store in (0, 1, 3):
        office, _ = a_year_of(store, ON)
        truth, first = office.style_seasons.core, office.style_seasons.called_core
        assert office._core == first  # what the run learns stays in the run
        assert ran[0]._core >= first
        found = ran[0]._core - first
        assert not any(item[0] in found for item in ran[0]._seasons_begin)
        right, false = right + len(found & truth), false + len(found - truth)
    assert right > 0
    assert false <= right


def test_a_season_begins_at_the_full_price(monkeypatch: pytest.MonkeyPatch) -> None:
    # A style that is found to sell all year has no season any more.
    monkeypatch.setattr(assembly_back_office, "sells_all_year", lambda *_: None)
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
            on_order = start > today and (
                start in bought
                or any(
                    office._season_orders.get(row.variant_id, (None, ()))[0] == start
                    and office._season_orders[row.variant_id][1]
                    for row in office.rows
                    if (row.style_id, row.color) == item
                )
            )
            dropped.append(on_order or 0 <= (today - start).days < 28)

    monkeypatch.setattr(kind, "_look_at_the_range", watched)
    for store in (SMALL, 3, 5):
        a_year_of(store, replace(ON, range_drops=True, level_shelves=True))
    assert len(dropped) > 5
    assert not any(dropped)


def test_a_season_buy_that_money_cut_short_is_made_good(monkeypatch: pytest.MonkeyPatch) -> None:
    office, _, _, wants = sized(monkeypatch, replace(ON, cartons=False))
    cut = 0
    for name, evenings in wants.items():
        for (day, wanted, ordered), later in zip(evenings, evenings[1:], strict=False):
            if 0 < ordered < wanted:
                cut += 1
                # Asked again soon, or once the shoe is on sale, and not next year.
                assert later[0] - max(day, office._row[name].launch) <= timedelta(days=7)
    assert cut


def test_a_size_that_nobody_could_size_yet_still_gets_its_season_buy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    office, observed, _, wants = sized(monkeypatch, replace(ON, cartons=False))
    first = {}
    for order in observed.purchase_orders:
        first.setdefault(order.variant_id, order.day)
    unsized = [
        row.variant_id
        for row in office.rows
        if (row.style_id, row.color) in office._seasons_begin
        and row.launch > MONDAY
        and row.variant_id in first
        and first[row.variant_id] not in [day for day, *_ in wants[row.variant_id]]
    ]
    assert len(unsized) >= 4
    # Later that season the owner knows what the size sells, and looks again.
    assert sum(bool(wants[name]) for name in unsized) > len(unsized) / 2


def test_enough_stock_settles_a_season(monkeypatch: pytest.MonkeyPatch) -> None:
    office, observed, _, wants = sized(monkeypatch, replace(ON, cartons=False))
    cancelled = {row.variant_id for row in observed.receipts if row.cancelled_units}
    days = office._core_rule.season_days
    settled = 0
    for name, evenings in wants.items():
        row = office._row[name]
        begins = office._seasons_begin[row.style_id, row.color]
        done = [day for day, wanted, ordered in evenings if ordered >= wanted]
        seasons = [core_styles.season_of(begins, days, day)[0] for day in done]
        settled += len(seasons)
        if name not in cancelled:
            assert len(seasons) == len(set(seasons))  # nobody tops up all season long
    assert settled > 20


def test_what_a_supplier_cancels_leaves_the_season_open() -> None:
    office = world_store(SEED, SMALL, MONDAY, 60, replace(ON, supplier_bills=False)).back_office
    name = next(r.variant_id for r in office.rows if (r.style_id, r.color) in office._seasons_begin)
    terms = replace(office.terms[name], pack=1, minimum=1)
    for order_id, received, cancelled, still_bought in (
        ("whole", 12, 0, True),
        ("partly", 2, 10, False),
        ("nothing", 0, 12, False),
    ):
        order = Order(order_id, name, MONDAY, 12, terms)
        # In two orders, and the other one was the last.
        office._season_bought[name] = MONDAY
        office._season_orders[name] = MONDAY, frozenset((order_id, "the-rest"))
        office._received[order_id] = 0
        event = Fulfillment(f"{order_id}/final", MONDAY, received, cancelled)
        office.book.accept(order, office._row[name].supplier_id, net_days=30)
        office._settle(order, event, MONDAY)
        assert (name in office._season_bought) is still_bought


def test_a_season_that_was_bought_in_two_orders_counts_on_both() -> None:
    office = world_store(SEED, SMALL, MONDAY, 60, replace(ON, supplier_bills=False)).back_office
    name = next(r.variant_id for r in office.rows if (r.style_id, r.color) in office._seasons_begin)
    terms = replace(office.terms[name], pack=1, minimum=1)
    orders = [
        Order(order_id, name, MONDAY, units, terms) for order_id, units in (("a", 10), ("b", 2))
    ]
    office._season_due[name] = MONDAY
    for order, wanted, bought in zip(orders, (12, 2), (False, True), strict=True):
        office._season_wants[name] = wanted
        office._received[order.order_id] = 0
        office.book.accept(order, office._row[name].supplier_id, net_days=30)
        office._expect(order, [])
        assert (name in office._season_bought) is bought
    assert office._season_orders[name] == (MONDAY, {"a", "b"})
    # The first is cancelled. The season is open again, and the second is still on its way.
    office._settle(orders[0], Fulfillment("a/final", MONDAY, 0, 10), MONDAY)
    assert name not in office._season_bought
    assert office._season_orders[name] == (MONDAY, {"b"})
    office._settle(orders[1], Fulfillment("b/final", MONDAY, 1, 1), MONDAY)
    assert office._season_orders[name] == (MONDAY, {"b"})  # some of it came


def test_nobody_finds_out_anything_from_a_campaign(monkeypatch: pytest.MonkeyPatch) -> None:
    kind = assembly_back_office.WorldBackOffice
    look, told = kind._look_back_on_seasons, []

    def watched(office: assembly_back_office.WorldBackOffice, *args: object) -> None:
        real = office._campaigns
        store = office.rows[0].store_id
        office._campaigns = [Campaign(store, MONDAY, MONDAY, MONDAY + timedelta(days=999), 2000)]
        look(office, *args)
        office._campaigns = real
        told.extend(units for units, *_ in office._still_sells.values())

    monkeypatch.setattr(kind, "_look_back_on_seasons", watched)
    a_year_of(3, ON)
    assert len(told) > 100
    assert not any(told)


def test_a_size_that_was_never_there_does_not_make_a_shoe_sold_out() -> None:
    office = world_store(SEED, SMALL, MONDAY, 60, replace(ON, careful_refills=False)).back_office
    rule = office._proof
    item = next((r.style_id, r.color) for r in office.rows if r.launch <= MONDAY)
    sizes = [r.variant_id for r in office.rows if (r.style_id, r.color) == item]
    assert len(sizes) > 3
    today = MONDAY + timedelta(days=rule.proof_days)
    halfway = today - timedelta(days=rule.later_days - 1)

    class Sold:
        def units_sold(self, variant_id: str, begins: date, until: date) -> int:
            return 99 if variant_id == sizes[0] and until < halfway else 0

    def fast(there: frozenset[str]) -> bool:
        office._had_stock.clear()
        for back in range(rule.proof_days - 1, -1, -1):
            day = today - timedelta(days=back)
            office._had_stock.append((day, there if day < halfway else frozenset(sizes[:1])))
        return item in office._what_sells_fast(today, Sold())

    assert fast(frozenset(sizes))  # all but one sold out
    assert not fast(frozenset(sizes[:1]))  # the others were never there


def test_out_of_its_season_an_item_is_judged_by_its_last(monkeypatch: pytest.MonkeyPatch) -> None:
    kind, drops = assembly_back_office.WorldBackOffice, assembly_back_office.drops
    look, ran, judged = kind._look_at_the_range, [], []

    def watched(office: assembly_back_office.WorldBackOffice, *args: object) -> None:
        ran[:] = [office]
        look(office, *args)

    def seen(seed: int, store: str, today: date, rule: object, items: list, **more: int) -> list:
        office = ran[0]
        gone = drops(seed, store, today, rule, items, **more)
        for item in items:
            name = item.style_id, item.color
            begins = office._seasons_begin.get(name)
            if begins is None:
                continue
            start, _ = core_styles.season_of(begins, office._core_rule.season_days, today)
            if start > today:
                days, units = office._season_seen[name]
                assert item.units_sold == round(units * min(days, 91) / days)
                names = [r.variant_id for r in office.rows if (r.style_id, r.color) == name]
                assert all(office._season_bought.get(n) != start for n in names)
                judged.append(name in gone)
        return gone

    monkeypatch.setattr(kind, "_look_at_the_range", watched)
    monkeypatch.setattr(assembly_back_office, "drops", seen)
    for store in (SMALL, 3, 5):
        a_year_of(store, replace(ON, range_drops=True, level_shelves=True))
    assert len(judged) > 10
    assert any(judged)  # a poor seller can go


def test_under_a_simple_rule_shoppers_have_seasons_and_the_owner_does_not() -> None:
    simple = replace(OFF, buying_rule="last_month", core_styles=True)
    scenario, _, hidden = lived(simple, 30)
    assert scenario.back_office._core_rule is None
    before = lived(replace(simple, core_styles=False), 30)[2]
    assert [r.first_choice for r in before.outcomes] != [r.first_choice for r in hidden.outcomes]
    # As many come and ask. Only what they ask for is another shoe.
    assert abs(len(before.outcomes) - len(hidden.outcomes)) <= 0.1 * len(before.outcomes) + 5
