"""Brands that raise their prices with a new season's list (ml/docs/world/PRICE-RISES.md).

The world has the rule (world/price_rises.py) and tests of its own. These tests hold the runtime to
its part: the next order and the books go by the list of the day, the tag does unless the shoe is on
sale at less or was dropped, what is on its way keeps its old cost, nothing in the store moves
before the morning of the new list, and with the setting off nothing moves at all. What the records
say of a new price is in tests/core/.
"""

import json
from collections import Counter, defaultdict
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, fields, replace
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path

import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_cuts_hours import Till
from test_sim_world_quarter import WrittenView, days_from, rows_of

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import (
    Evening,
    Morning,
    NewPrice,
    StoreScenario,
    Visible,
)
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies, table_markdown
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, make_dataset, parse
from jambo_ml.simulate.observations.observed import ObservedReturn, ObservedSale
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import (
    read_hidden,
    read_observed,
    run_fingerprint,
    write_run,
)
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.catalog_habits import USUAL as USUAL_CATALOG
from jambo_ml.simulate.world.price_rises import Rise, cost_on, price_on, rises
from jambo_ml.simulate.world.promotions import Campaign

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)

OFF = WorldOptions()
ON = replace(OFF, price_rises=True)
# Every setting that is wired. The audit's list can have this one in it one day, so it is switched
# off here and not left to the list. These tests ask a store for its id: with the shop limits it can
# be drawn again as another one.
ALL_BUT = replace(
    EVERYTHING, new_openings=True, wrong_boxes=True, smallest_order=True, price_rises=False
)
ALL = replace(ALL_BUT, price_rises=True)
BOTH, IDS = [ON, ALL], ["alone", "with everything"]
STORES = (1, 2, 3)
SMALL_RUN = ["--seed", "7", "--stores", "1", "--days", "7", "--first-day", "2026-01-05"]
# With every setting this store has new shoes on NEW_LIST that it has listed and does not sell yet.
NEW_SHOES = 7
NEW_LIST = MONDAY + 40 * DAY

type Rule = Callable[..., tuple[Rise, ...]]


def no_rises(*_: object, **__: object) -> tuple[Rise, ...]:
    return ()


def on_one_day(*_: object, **__: object) -> tuple[Rise, ...]:
    """Every style goes up by 6% on the same morning."""
    return (Rise(NEW_LIST, 600),)


def many(seed: int, store: str, style: str, *_: object, **__: object) -> tuple[Rise, ...]:
    """Two styles in three go up on days of their own, and half of those twice."""
    number = int(style.rpartition("-")[2])
    if number % 3 == 0:
        return ()
    first = MONDAY + (15 + number % 20) * DAY
    again = (Rise(first + 25 * DAY, 300 + 10 * (number % 30)),) if number % 2 else ()
    return (Rise(first, 700 - number % 40), *again)


@dataclass(frozen=True)
class Life:
    """A store that lived, and what its owner knew and did on every day."""

    scenario: StoreScenario
    result: RunResult
    office: WorldBackOffice
    knew: Mapping[date, object]
    mornings: Mapping[date, Morning]
    evenings: Mapping[date, Evening]


def live(
    index: int, options: WorldOptions, days: int, rule: Rule = rises, seed: int = SEED
) -> Life:
    offices, knew, mornings, evenings = [], {}, {}, {}
    morning, evening = WorldBackOffice.morning, WorldBackOffice.evening

    def in_the_morning(office: WorldBackOffice, day: BusinessDay, visible: Visible) -> Morning:
        if office not in offices:
            offices.append(office)
        mornings[day.day] = morning(office, day, visible)
        known = {row.variant_id for row in office._known(day.day)}
        knew[day.day] = (
            tuple(office._known(day.day)),
            {name: office._row[name] for name in known},
            {name: office.terms[name] for name in known},
            {name: offer for name, offer in office.carton_offers.items() if name in known},
        )
        return mornings[day.day]

    def in_the_evening(office: WorldBackOffice, day: BusinessDay, visible: Visible) -> Evening:
        evenings[day.day] = evening(office, day, visible)
        return evenings[day.day]

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(assembly, "rises", rule)
        patch.setattr(WorldBackOffice, "morning", in_the_morning)
        patch.setattr(WorldBackOffice, "evening", in_the_evening)
        scenario = world_store(seed, index, MONDAY, days, options)
        result = run_batch(run_id="run-1", seed=seed, scenarios=[scenario], code_revision="test")
    (office,) = offices or [None]
    return Life(scenario, result, office, knew, mornings, evenings)


lived = lru_cache(maxsize=32)(live)


def before(result: RunResult, moment: datetime) -> dict[str, list]:
    """Every row of both layers about something that happened before this moment."""
    return {
        name: [row for row in rows if row.at < moment]
        for name, rows in rows_of(result, result.observed.stores[0].store_id).items()
    }


# --- Switched off, or with nothing to work on ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().price_rises is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD


def test_the_command_takes_it() -> None:
    on = parse([*SMALL_RUN, "--price-rises"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(parse(SMALL_RUN).settings)}-with-price-rises"


def test_switched_off_nobody_draws_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked what a brand's new list says")

    monkeypatch.setattr(assembly, "rises", never)
    for options in (OFF, ALL_BUT, replace(ON, buying=False)):
        scenario = world_store(SEED, 0, MONDAY, 100, options)
        assert "price_rises" not in scenario.source["resolved"]
        assert not any(variant.new_prices for variant in scenario.variants)


def test_without_an_owner_it_changes_nothing() -> None:
    off, on = (
        lived(1, replace(OFF, buying=False, price_rises=on), 60, on_one_day) for on in (False, True)
    )
    assert rows_of(on.result, "store-1") == rows_of(off.result, "store-1")


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_a_store_without_a_rise_lives_the_days_it_did_without_the_setting(
    options: WorldOptions,
) -> None:
    on = lived(1, options, 60, no_rises)
    off = lived(1, replace(options, price_rises=False), 60)
    assert on.scenario.source["resolved"]["price_rises"] == {}
    name = on.scenario.store.store_id
    assert rows_of(on.result, name) == rows_of(off.result, name)


# --- Written down ---


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_the_manifest_has_every_rise_and_nothing_else_moves(options: WorldOptions) -> None:
    found, staggered = 0, 0
    for index in range(6):
        on = world_store(SEED, index, MONDAY, 365, options)
        off = world_store(SEED, index, MONDAY, 365, replace(options, price_rises=False))
        now = dict(on.source["resolved"])
        said = now.pop("price_rises")
        assert now == off.source["resolved"]
        assert on.source.get("interim") == off.source.get("interim")
        json.dumps(said)

        # A style's first launch counts, also for a colour that comes later.
        launches, brand = defaultdict(set), {}
        for row in on.demand.rows:
            launches[row.style_id].add(row.launch)
            brand[row.style_id] = row.supplier_id
        staggered += sum(len(days) > 1 for days in launches.values())
        drawn = {
            style: rises(
                *(SEED, on.store.store_id, style, brand[style], min(days)),
                first_day=MONDAY,
                days=365,
            )
            for style, days in launches.items()
        }
        assert said == {
            style: [{"day": rise.day.isoformat(), "bps": rise.bps} for rise in times]
            for style, times in sorted(drawn.items())
            if times
        }
        found += len(said)

        habits = on.back_office.catalog_habits or USUAL_CATALOG
        for variant, row in zip(on.variants, on.demand.rows, strict=True):
            times = drawn[row.style_id]
            assert variant.new_prices == tuple(
                NewPrice(
                    rise.day,
                    cost_on(row.cost_cents, times, rise.day),
                    price_on(row.price_cents, times, rise.day, habits),
                )
                for rise in times
            )
        assert on.back_office.new_prices == {
            variant.variant_id: variant.new_prices for variant in on.variants if variant.new_prices
        }
    assert found > (4 if options is ON else 20)
    assert staggered > 20 or options is ON


def test_shoppers_want_a_shoe_as_much_as_at_its_first_price() -> None:
    on, off = (lived(1, options, 100, many).scenario.demand.rows for options in (ON, OFF))
    assert on == off


# --- Nothing moves before the morning of the new list ---


@pytest.mark.parametrize(("options", "index"), [(ON, 1), (ALL, NEW_SHOES)], ids=IDS)
def test_until_the_opening_of_that_day_every_row_and_every_thought_is_the_same(
    options: WorldOptions, index: int
) -> None:
    dearer, usual = (lived(index, options, 60, rule) for rule in (on_one_day, no_rises))
    opening = next(row.opens_at for row in dearer.result.observed.store_days if row.day == NEW_LIST)
    assert before(dearer.result, opening) == before(usual.result, opening)
    for ours, theirs in (
        (dearer.knew, usual.knew),
        (dearer.mornings, usual.mornings),
        (dearer.evenings, usual.evenings),
    ):
        earlier = {day for day in ours if day < NEW_LIST}
        assert len(earlier) == 40
        assert all(ours[day] == theirs[day] for day in earlier)
        if ours is not dearer.evenings:
            assert ours[NEW_LIST] != theirs[NEW_LIST]
    assert dearer.result.observed.price_list_changes
    assert usual.result.observed.price_list_changes == ()
    if options is ALL:
        # One that the store hears of before the new list and sells only after it.
        assert any(
            v.announced_day is not None and v.announced_day < NEW_LIST < v.launch_day
            for v in dearer.scenario.variants
        )


@pytest.mark.parametrize(("options", "index"), [(ON, 1), (ALL, NEW_SHOES)], ids=IDS)
def test_nothing_that_is_made_of_a_run_before_that_day_says_that_it_is_coming(
    options: WorldOptions, index: int, tmp_path: Path
) -> None:
    # Whole runs that end on the evening before, and runs that go on, exported at that opening.
    short, long = (
        [
            write_run(live(index, options, days, rule).result, tmp_path / f"{days}-{number}")
            for number, rule in enumerate((on_one_day, no_rises))
        ]
        for days in (40, 60)
    )
    assert run_fingerprint(short[0]) == run_fingerprint(short[1])
    (one, other) = next(
        iter(compare_policies(short, labels=["with", "without"]).currencies.values())
    )
    assert replace(one, policy="") == replace(other, policy="")
    opening = next(r.opens_at for r in read_observed(long[0]).store_days if r.day == NEW_LIST)
    notes = [
        (export_run(run, tmp_path / f"export-{n}", as_of=opening) / "export.json").read_text()
        for n, run in enumerate(long)
    ]
    assert notes[0] == notes[1]
    assert "price_list_changes" not in notes[0]


# --- By hand ---

STORE = business(SEED, 1)
RISE = MONDAY + 5 * DAY
DEARER = NewPrice(RISE, 1100, 2700)


def sizes(count: int, launch: date = MONDAY) -> tuple[Variant, ...]:
    """So many sizes of one brand that cost 10 dollars and sell for 26."""
    return tuple(
        replace(row, supplier_id="brand", launch=launch, cost_cents=1000, price_cents=2600)
        for row in catalog(SEED, STORE, MONDAY)[:count]
    )


def an_office(rows: Sequence[Variant], *new: NewPrice, **changes: object) -> WorldBackOffice:
    """An owner who looks at every size on every evening. The first size gets these new prices."""
    changes = {"opening_cash": 10**7, "pack_limit": 1, "markdowns": False} | changes
    office = WorldBackOffice(
        seed=SEED, store_id=STORE.store_id, currency=STORE.currency, first_day=MONDAY, rows=rows,
        campaigns=False, new_prices={rows[0].variant_id: new or (DEARER,)}, **changes,
    )  # fmt: skip
    office.policy = replace(office.policy, review_days=1, skip_probability=0)
    return office


def sale(name: str, row: Variant, made: date, cents: int) -> ObservedSale:
    at = days_from(made, 1)[0].opens_at
    return ObservedSale(
        *("run-1", STORE.store_id, name, 1, at, at, made, row.variant_id, 1, cents, "USD")
    )


def refund(name: str, of: str, row: Variant, day: date, cents: int, good: bool) -> ObservedReturn:
    at = days_from(day, 1)[0].opens_at
    return ObservedReturn(
        *("run-1", STORE.store_id, name, 1, at, at, day, of, row.variant_id, cents, good)
    )


def test_the_tag_has_the_new_price_from_that_morning_on() -> None:
    first, second = sizes(2)
    office = an_office((first, second), DEARER, NewPrice(RISE + 2 * DAY, 1200, 2900))
    tags = [
        office.morning(day, WrittenView()).price_cents[first.variant_id]
        for day in days_from(MONDAY, 9)
    ]
    assert tags == [2600] * 5 + [2700] * 2 + [2900] * 2
    assert office.morning(days_from(MONDAY + 9 * DAY, 1)[0], WrittenView()).price_cents == {
        first.variant_id: 2900,
        second.variant_id: 2600,
    }
    # The same owner on the first day again knows nothing of it.
    again = office.fresh().morning(days_from(MONDAY, 1)[0], WrittenView())
    assert again.price_cents[first.variant_id] == 2600


def tags_of(
    office: WorldBackOffice, days: int, does: Mapping[int, Callable[[], None]] | None = None
) -> list[tuple[int, int]]:
    """The price and the discount of the first size on every morning, and that its cost is new.

    does has what happens before the opening, by the number of the day. RISE is day 5.
    """
    name, found = office.rows[0].variant_id, []
    for number, day in enumerate(days_from(MONDAY, days)):
        (does or {}).get(number, lambda: None)()
        morning = office.morning(day, WrittenView())
        found.append((morning.price_cents[name], morning.discount_bps.get(name, 0)))
        # Whatever the tag says, the shop pays the new price.
        assert office.terms[name].unit_cents == (1000 if day.day < RISE else 1100)
        assert office._row[name].cost_cents == office.terms[name].unit_cents
    return found


def marks_down(office: WorldBackOffice, bps: int) -> Callable[[], None]:
    marked = {office.rows[0].variant_id: bps} if bps else {}
    return lambda: setattr(office, "_marked_down", marked)


def test_a_shoe_that_is_marked_down_keeps_its_tag_until_it_is_back_at_the_full_price() -> None:
    office = an_office(sizes(1))
    does = {2: marks_down(office, 2500), 8: marks_down(office, 4000), 10: marks_down(office, 0)}
    # The second step is a share of the old price too. The tag comes back to the new one.
    assert tags_of(office, 12, does) == [
        *[(2600, 0)] * 2,
        *[(1950, 2500)] * 6,
        *[(1560, 4000)] * 2,
        *[(2700, 0)] * 2,
    ]
    # One that is marked down after the rise is cheaper than the new price.
    office = an_office(sizes(1))
    does = {6: marks_down(office, 2500)}
    assert tags_of(office, 7, does)[-2:] == [(2700, 0), (2025, 2500)]


def test_two_rises_in_one_markdown_and_the_tag_comes_back_to_the_last_price() -> None:
    twice = DEARER, NewPrice(RISE + DAY, 1100, 2900)
    office = an_office(sizes(1), *twice)
    does = {4: marks_down(office, 5000), 8: marks_down(office, 0)}
    assert tags_of(office, 9, does) == [*[(2600, 0)] * 4, *[(1300, 5000)] * 4, (2900, 0)]


def test_a_dropped_shoe_keeps_its_tag_for_good() -> None:
    def drops(office: WorldBackOffice) -> Callable[[], None]:
        row = office.rows[0]
        return lambda: setattr(office, "_dropped", {(row.style_id, row.color): MONDAY})

    office = an_office(sizes(1))
    assert tags_of(office, 9, {3: drops(office)}) == [(2600, 0)] * 9
    # Also when it was marked down and is not any more.
    office = an_office(sizes(1))
    does = {2: marks_down(office, 2500), 3: drops(office), 7: marks_down(office, 0)}
    assert tags_of(office, 9, does) == [*[(2600, 0)] * 2, *[(1950, 2500)] * 5, *[(2600, 0)] * 2]
    # One that is dropped after the rise has the new price by then, and keeps that.
    office = an_office(sizes(1))
    assert tags_of(office, 9, {6: drops(office)}) == [*[(2600, 0)] * 5, *[(2700, 0)] * 4]


@pytest.mark.parametrize("begins", [4, 5, 6], ids=["before", "that day", "after"])
def test_an_offer_on_that_morning_leaves_the_tag_as_it_is_until_the_offer_ends(
    begins: int,
) -> None:
    office = an_office(sizes(1))
    start = MONDAY + begins * DAY
    everything = Campaign(STORE.store_id, start, start, start + 3 * DAY, 2000)
    office._campaigns = [everything]
    cheap = (2080, 2000) if begins < 6 else (2160, 2000)
    usual = [(2600, 0)] * 5 + [(2700, 0)] * 5
    assert tags_of(office, 10) == [
        cheap if begins <= day < begins + 3 else usual[day] for day in range(10)
    ]


@pytest.mark.parametrize("launch", [RISE, RISE + 2 * DAY], ids=["that day", "later"])
def test_a_shoe_that_is_new_after_the_rise_has_the_new_tag_whatever_is_on_offer(
    launch: date,
) -> None:
    old, new = sizes(2)
    new = replace(new, launch=launch)
    office = an_office((new, old))
    office._campaigns = [Campaign(STORE.store_id, MONDAY, MONDAY, MONDAY + 30 * DAY, 2000)]
    for day in days_from(MONDAY, 9):
        tags = office.morning(day, WrittenView()).price_cents
        assert tags.get(new.variant_id) == (2160 if day.day >= launch else None)
        assert tags[old.variant_id] == 2080


def test_the_books_take_the_list_cost_of_the_day_of_the_sale_and_give_the_same_back() -> None:
    rows = (row, _) = sizes(2)
    office = an_office(rows)
    entered = {
        3: (sale("old", row, MONDAY + 3 * DAY, 2600),),
        # Made on the evening before the new list, and keyed in after it was good.
        6: (sale("late", row, MONDAY + 4 * DAY, 2600), sale("new", row, MONDAY + 6 * DAY, 2700)),
        8: (sale("worn", row, MONDAY + 8 * DAY, 2700),),
    }
    back = {
        7: (refund("b1", "old", row, MONDAY + 7 * DAY, 2600, True),),
        9: (refund("b2", "new", row, MONDAY + 9 * DAY, 2700, True),),
        10: (refund("b3", "worn", row, MONDAY + 10 * DAY, 2700, False),),
    }
    till = Till(
        entered={MONDAY + n * DAY: lines for n, lines in entered.items()},
        back={MONDAY + n * DAY: lines for n, lines in back.items()},
    )
    earned, last = {}, 0
    for number, day in enumerate(days_from(MONDAY, 11)):
        till.today = day.day
        office.morning(day, till)
        office.evening(day, till)
        now = office.books_so_far().earned_cents
        earned[number], last = now - last, now
    assert {number: cents for number, cents in earned.items() if cents} == {
        3: 2600 - 1000,
        6: (2600 - 1000) + (2700 - 1100),
        7: 1000 - 2600,  # what its sale took off, and not what the shoe costs by now
        8: 2700 - 1100,
        9: 1100 - 2700,
        10: -2700,
    }
    assert {day: cents for day, cents in office._goods_sold.items() if cents} == {
        MONDAY + 3 * DAY: 1000,
        MONDAY + 6 * DAY: 2100,
        MONDAY + 8 * DAY: 1100,
    }


@pytest.mark.parametrize("launch", [MONDAY, RISE + 27 * DAY], ids=["on sale", "not yet"])
def test_an_order_that_is_out_keeps_its_cost_and_the_next_one_has_the_new_one(launch: date) -> None:
    rows = sizes(3, launch)
    office = an_office(rows)
    names = [row.variant_id for row in rows]
    sold = {(name, MONDAY - n * DAY): 9 for name in names for n in (0, 7, 14)}
    empty = WrittenView(dict.fromkeys(names, 0), sold if launch == MONDAY else {})
    ordered, came, bills = {}, Counter(), {}
    for day in days_from(MONDAY, 60):
        for box in office.morning(day, empty).deliveries:
            came[box.order_id] += box.received
            office._first_buy.pop(box.variant_id, None)  # so that it is bought again
        evening = office.evening(day, empty)
        for order in evening.orders:
            ordered[order.order_id] = order
        for line in evening.postings:
            if line.kind == "invoice":
                bills[line.reference] = line.cents
        if day.day == RISE - DAY:
            open_orders = set(ordered)
            assert open_orders and not came
    costs = defaultdict(set)
    for order in ordered.values():
        costs[order.variant_id == names[0], order.placed_day >= RISE].add(order.unit_cost_cents)
    assert costs[True, False] == {1000}
    assert costs[True, True] == {1100}
    assert costs[False, False] | costs[False, True] == {1000}
    # Bills go by the order and not by the day on which they come.
    assert sum(bills.values()) == sum(
        units * ordered[order_id].unit_cost_cents for order_id, units in came.items()
    )
    assert any(came[order_id] for order_id in open_orders)


def test_a_carton_is_offered_at_the_new_cost_from_that_morning_on() -> None:
    first = catalog(SEED, STORE, MONDAY)[0]
    rows = tuple(
        replace(row, cost_cents=1000)
        for row in catalog(SEED, STORE, MONDAY)
        if (row.style_id, row.color) == (first.style_id, first.color)
    )
    office = WorldBackOffice(
        seed=SEED, store_id=STORE.store_id, currency=STORE.currency, first_day=MONDAY, rows=rows,
        opening_cash=10**7, cartons=True, new_prices={row.variant_id: (DEARER,) for row in rows},
    )  # fmt: skip
    cost = [f.name for f in fields(office.carton_offers[first.variant_id]) if "cents" in f.name]
    assert len(cost) == 1
    before = dict(office.carton_offers)
    for day in days_from(MONDAY, 6):
        assert office.carton_offers == before
        office.morning(day, WrittenView())
    after = {name: replace(offer, **{cost[0]: 1100}) for name, offer in before.items()}
    assert office.carton_offers == after != before


# --- In whole stores ---


def list_of(result: RunResult) -> Callable[[str, date], tuple[int, int]]:
    """What a variant cost and what its tag said before a discount, by the store's own tables."""
    observed = result.observed
    first = {row.variant_id: (row.cost_cents, row.list_price_cents) for row in observed.catalog}
    later = defaultdict(list)
    for row in observed.price_list_changes:
        later[row.variant_id].append((row.day, (row.cost_cents, row.list_price_cents)))

    def on(variant_id: str, day: date) -> tuple[int, int]:
        good = [amounts for since, amounts in later[variant_id] if since <= day]
        return good[-1] if good else first[variant_id]

    return on


def full_prices(life: Life) -> tuple[dict[tuple[str, date], int], int]:
    """The full price behind every tag on every day, and on how many days one was behind the list.

    Each morning it is the price on the brand's list, unless the shoe is on sale at less, or was
    dropped on an evening before. Then it stays what it was.
    """
    good, shoes = list_of(life.result), life.scenario.shoes
    dropped = {(row.style_id, row.color): row.day for row in life.result.hidden.range_drops}
    full, now, behind = {}, {}, 0
    for day, morning in life.mornings.items():
        for name, cents in morning.price_cents.items():
            _, listed = good(name, day)
            stays = name in morning.discount_bps or dropped.get(shoes[name], date.max) < day
            if name not in now or not stays:
                now[name] = listed
            less = 10_000 - morning.discount_bps.get(name, 0)
            assert cents == max(1, (now[name] * less + 5000) // 10_000), (name, day)
            full[name, day] = now[name]
            behind += now[name] != listed
    return full, behind


@pytest.mark.parametrize("index", STORES)
@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_every_sale_and_every_order_goes_by_the_list_of_its_day(
    options: WorldOptions, index: int
) -> None:
    life = lived(index, options, 100, many)
    good, observed = list_of(life.result), life.result.observed
    assert len(observed.price_list_changes) > 40
    raised = {(row.variant_id, row.day) for row in observed.price_list_changes}
    first_rise = {name: min(d for v, d in raised if v == name) for name, _ in raised}
    full, behind = full_prices(life)
    dearer = 0
    for row in observed.sales:
        tag = full[row.variant_id, row.day]
        assert row.paid_cents == (tag * (10_000 - row.discount_bps) + 5000) // 10_000
        dearer += row.day >= first_rise.get(row.variant_id, date.max)
    assert dearer and behind
    off = {0, 500, 1000, 1500} if options.cartons else {0}  # what a carton of many is cheaper by
    bought = 0
    for row in observed.purchase_orders:
        cost, _ = good(row.variant_id, row.day)
        assert row.unit_cost_cents in {round(cost * (10_000 - less) / 10_000) for less in off}
        bought += row.day >= first_rise.get(row.variant_id, date.max)
    assert bought


@pytest.mark.parametrize("index", STORES)
def test_the_owners_books_say_what_the_tables_say(index: int) -> None:
    life = lived(index, ALL, 100, many)
    good, observed = list_of(life.result), life.result.observed
    sales = {row.event_id: row for row in observed.sales}
    # Every line in the books is posted on the evening on which it is known.
    posted = [row for row in observed.postings if row.kind in ("sale", "refund")]
    back = {row.event_id: row for row in observed.returns}
    refunds = {row.sale_id: row for row in back.values()}
    earned, moved = 0, 0
    for row in posted:
        of = sales[row.reference]
        cost, _ = good(of.variant_id, of.day)
        if row.kind == "sale":
            earned += row.cents - cost
        else:
            earned -= row.cents - cost * refunds[row.reference].restocked
            moved += cost != good(of.variant_id, refunds[row.reference].day)[0]
    assert life.office.books_so_far().earned_cents == earned
    assert moved or index != 1  # somebody brought back what had become dearer
    assert reconcile(life.result.observed, life.result.hidden) == ()


def test_the_owners_books_and_the_table_that_compares_policies_take_off_the_same_cost(
    tmp_path: Path,
) -> None:
    # Without sales that are keyed in after the last day: the owner has not read of those.
    life = lived(1, replace(ON, late_entries=False), 100, many)
    assert life.result.observed.returns
    folder = write_run(life.result, tmp_path)
    table = compare_policies([folder, folder], labels=["one", "the same"])
    ((one, _),) = table.currencies.values()
    assert one.gross_margin_cents == life.office.books_so_far().earned_cents
    assert table.settings == ("price_rises",)
    assert "on the list of the day" in table_markdown(table)


def test_the_new_shoes_of_a_store_are_listed_with_the_price_of_their_day() -> None:
    life = lived(2, ALL, 100, many)
    variants = {v.variant_id: v for v in life.scenario.variants}
    after = 0
    for row in life.result.observed.catalog:
        variant = variants[row.variant_id]
        day = life.scenario.listed_later.get(row.variant_id, MONDAY)
        now = variant.on_day(day)
        assert (row.cost_cents, row.list_price_cents) == (now.cost_cents, now.list_price_cents)
        after += now != variant
    assert after


def test_a_run_with_them_survives_the_disk(tmp_path: Path) -> None:
    result = lived(1, ON, 100, many).result
    folder = write_run(result, tmp_path)
    assert (read_observed(folder), read_hidden(folder)) == (result.observed, result.hidden)


def test_a_longer_run_begins_with_the_shorter_one() -> None:
    # The lists of spring are good by the first of March, and one of them has a style of this store.
    short, long = (lived(2, ON, days) for days in (60, 100))
    assert short.result.observed.price_list_changes
    last = MONDAY + 59 * DAY
    assert rows_of(short.result, "store-2", last) == rows_of(long.result, "store-2", last)


def test_nothing_that_a_store_can_show_says_what_was_drawn() -> None:
    observed = lived(1, ON, 100, many).result.observed
    names = {column.name for column in fields(observed.price_list_changes[0])}
    assert not {"bps", "rise", "tariffs", "dearer", "supplier_id"} & names
