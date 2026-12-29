"""What follows a markdown, with markdown_steps (ml/docs/world/MARKDOWN-STEPS.md).

Without it a shoe is marked down once and stays so until its last pair is gone. With it owners take
more off, order no more of it, or put it back to the full price. The world says which owner does
what and when. These tests hold the runtime to its part: the owner is told how long a price tag has
been what it is and what somebody typed in today, the price really goes back, and with the setting
off nothing moves.
"""

import json
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, fields, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_collections import PROPOSED
from test_sim_world_quarter import WrittenView, days_from, rows_of

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.core.interfaces import Delivery
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import (
    Settings,
    default_run_id,
    make_dataset,
    make_in_a_fresh_process,
    parse,
)
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.observed import ObservedLog, ObservedReceipt
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.troubles import DrawnTroubles
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.buying import Buyer, Line, Plan, plan
from jambo_ml.simulate.world.cartons import CartonOffer, carton_offer
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.habits import USUAL
from jambo_ml.simulate.world.markdown_steps import MarkdownSteps, markdown_steps
from jambo_ml.simulate.world.style_markdowns import StyleMarkdowns

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)

OFF = WorldOptions(style_markdowns=True)
ON = replace(OFF, markdown_steps=True)
# The settings proposed for training with every habit, but not markdown_steps.
ALL_BUT = replace(
    PROPOSED,
    collections=True,
    catalog_habits=True,
    demand_habits=True,
    owner_habits=True,
    supplier_habits=True,
    first_buys_by_sales=True,
    range_drops=True,
    level_shelves=True,
    careful_refills=True,
    core_styles=True,
    patient_shoppers=True,
    record_habits=True,
    style_markdowns=True,
)
ALL = replace(ALL_BUT, markdown_steps=True)
# Without campaigns a price that is not the list price is a markdown.
ONLY_MARKDOWNS = replace(ALL, campaigns=False)
# Owners who refill a shoe that hardly sells. A careful one seldom does, so no box comes for it.
FREELY = replace(ONLY_MARKDOWNS, careful_refills=False, core_styles=False)
STORES = (0, 2, 3)
SMALL = 14  # few shoppers, so a run is quick

RULE = MarkdownSteps(
    again_after_days=20, step_bps=1500, deepest_bps=5000, refills="tag stays", by_shoe=True
)
RUNS_OUT = replace(RULE, refills="runs out")
FULL_PRICE = replace(RULE, refills="full price")


def source(index: int, options: WorldOptions = ON) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, 1, options).source


def live(index: int, options: WorldOptions = ALL, days: int = 200) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=8)(live)


def shoe_of(variant_id: str) -> str:
    return variant_id.rpartition("/")[0]


def steps(monkeypatch: pytest.MonkeyPatch, rule: MarkdownSteps) -> None:
    """Give every owner this way of going on."""
    monkeypatch.setattr(assembly_back_office, "markdown_steps", lambda *_: rule)


@dataclass(frozen=True)
class Asked:
    """What the world was told on one evening, and what it answered."""

    day: date
    lines: Sequence[Line]
    plan: Plan


def watched(monkeypatch: pytest.MonkeyPatch) -> list[Asked]:
    """Every evening of the runs from here on."""
    evenings: list[Asked] = []

    def seen(
        seed: int, store_id: str, day: date, lines: Sequence[Line], *a: object, **more: int
    ) -> Plan:
        evenings.append(Asked(day, lines, plan(seed, store_id, day, lines, *a, **more)))
        return evenings[-1].plan

    monkeypatch.setattr(assembly_back_office, "plan", seen)
    return evenings


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().markdown_steps is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD


def test_switched_off_nobody_draws_it_and_the_owner_is_told_nothing_new(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def never(*_: object) -> None:
        raise AssertionError("somebody asked what this owner does with a shoe on sale")

    monkeypatch.setattr(assembly_back_office, "markdown_steps", never)
    for options in (WorldOptions(), OFF, ALL_BUT):
        assert "markdown_steps" not in source(4, options)["resolved"]
    evenings = watched(monkeypatch)
    live(SMALL, ALL_BUT, 60)
    lines = [line for asked in evenings for line in asked.lines]
    assert any(line.marked_bps for line in lines)
    assert all((line.tag_days, line.came_in) == (None, False) for line in lines)


@pytest.mark.parametrize("missing", ["buying", "markdowns", "style_markdowns"])
def test_without_what_it_needs_it_changes_nothing(missing: str) -> None:
    without = replace(ALL_BUT, **{missing: False})
    on = replace(without, markdown_steps=True)
    assert rows_of(live(2, on, 90), "store-2") == rows_of(live(2, without, 90), "store-2")
    assert source(2, on)["resolved"] == source(2, without)["resolved"]


# --- Written down ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_manifest_has_the_five_parts_of_the_draw(options: WorldOptions) -> None:
    once = 0
    for index in range(20):
        says = dict(source(index, options)["resolved"])
        drawn = asdict(markdown_steps(SEED, f"store-{index}"))
        if drawn["again_after_days"] is None:
            # Who marks a shoe down once has no use for the other two numbers.
            once += 1
            drawn |= {"step_bps": None, "deepest_bps": None}
        assert says.pop("markdown_steps") == drawn
        assert len(drawn) == 5
        assert says == source(index, replace(options, markdown_steps=False))["resolved"]
    assert 0 < once < 20
    json.dumps(source(0, options))


def test_a_simple_rule_refills_what_is_on_sale_and_the_manifest_says_so(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    simple = replace(ON, buying_rule="last_month")
    for rule, says in ((RUNS_OUT, None), (FULL_PRICE, "full price"), (RULE, "tag stays")):
        steps(monkeypatch, rule)
        assert source(2, simple)["resolved"]["markdown_steps"]["refills"] == says


# --- One shoe, evening by evening ---


@dataclass
class Told(WrittenView):
    """What the owner sees, with the deliveries that someone typed in."""

    receipts: tuple[ObservedReceipt, ...] = ()

    def receipts_on(self, day: date) -> tuple[ObservedReceipt, ...]:
        return tuple(row for row in self.receipts if row.day == day)


def one_shoe(
    monkeypatch: pytest.MonkeyPatch, rule: MarkdownSteps, **changes: object
) -> tuple[WorldBackOffice, tuple[Variant, ...]]:
    """An owner with one shoe in three sizes, who looks at it every evening. All are 20% off as soon
    as the shoe has not sold for 60 days."""
    habits = replace(USUAL, full_price_share=0.0, markdown_bps=(2000, 2000))
    monkeypatch.setattr(
        assembly_back_office, "buyer", lambda *_, **__: Buyer(1, 0, 0, 0, habits=habits)
    )
    whole = StyleMarkdowns(quiet_share=0.5, whole_share=1.0)
    monkeypatch.setattr(assembly_back_office, "style_markdowns", lambda *_: whole)
    steps(monkeypatch, rule)
    store = business(SEED, 1)
    every = catalog(SEED, store, MONDAY)
    sizes = [row for row in every if shoe_of(row.variant_id) == shoe_of(every[0].variant_id)][:3]
    assert len(sizes) == 3
    rows = tuple(
        replace(row, launch=MONDAY - 50 * DAY, cost_cents=1000, price_cents=10_000) for row in sizes
    )
    office = WorldBackOffice(
        seed=SEED,
        store_id=store.store_id,
        currency=store.currency,
        first_day=MONDAY,
        rows=rows,
        opening_cash=1_000_000,
        campaigns=False,
        style_markdowns=True,
        markdown_steps=True,
        **changes,
    )
    return office, rows


def typed_in(row: Variant, day: date, units: int) -> ObservedReceipt:
    moment = days_from(day, 1)[0].opens_at
    name = f"box/{day}/{row.variant_id}"
    return ObservedReceipt(
        "run-1", "store-1", name, 1, moment, moment, day, name, name, row.variant_id, units, 0
    )


def tags(
    office: WorldBackOffice,
    rows: Sequence[Variant],
    days: int,
    stock: Mapping[int, Mapping[int, int]] | None = None,
    receipts: tuple[ObservedReceipt, ...] = (),
) -> list[tuple[int, ...]]:
    """What is off each size on each morning, in percent.

    stock says from which day on the record of a size is another number than 3.
    """
    recorded = {row.variant_id: 3 for row in rows}
    found = []
    for number, day in enumerate(days_from(MONDAY, days)):
        recorded |= {
            rows[at].variant_id: left for at, left in (stock or {}).get(number, {}).items()
        }
        view = Told(dict(recorded), receipts=receipts)
        morning = office.morning(day, view)
        off = tuple(morning.discount_bps.get(row.variant_id, 0) // 100 for row in rows)
        # The price is what the discount says, also when it goes back.
        assert [morning.price_cents[row.variant_id] for row in rows] == [
            100 * (100 - part) for part in off
        ]
        found.append(off)
        office.evening(day, view)
    return found


def first_day_of(found: Sequence[tuple[int, ...]]) -> list[tuple[int, tuple[int, ...]]]:
    """Each change of the price tags, with the day it began."""
    return [(n, off) for n, off in enumerate(found) if n == 0 or off != found[n - 1]]


def test_more_comes_off_after_so_many_days_and_never_more_than_the_deepest(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    office, rows = one_shoe(monkeypatch, RULE)
    # On the evening of day 10 the shoe has waited for 60 days. The next price is there for 20 days.
    assert first_day_of(tags(office, rows, 90)) == [
        (0, (0, 0, 0)),
        (11, (20, 20, 20)),
        (31, (35, 35, 35)),
        (51, (50, 50, 50)),
    ]


def test_a_second_run_of_the_same_owner_remembers_no_price_tag(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    office, rows = one_shoe(monkeypatch, RULE)
    first = tags(office, rows, 60)
    assert office._tag_changed
    again = office.fresh()
    assert not again._tag_changed
    assert tags(again, rows, 60) == first


def test_the_count_begins_again_when_the_last_pair_is_gone(monkeypatch: pytest.MonkeyPatch) -> None:
    office, rows = one_shoe(monkeypatch, RULE)
    evenings = watched(monkeypatch)
    # All of it is gone on day 15, and on day 20 there are three pairs of each size again.
    gone, back = dict.fromkeys(range(3), 0), dict.fromkeys(range(3), 3)
    found = tags(office, rows, 90, {15: gone, 20: back})
    # Nobody has bought any for months, but at the full price it had its chance from day 15 on.
    assert first_day_of(found)[:4] == [
        (0, (0, 0, 0)),
        (11, (20, 20, 20)),
        (16, (0, 0, 0)),
        (76, (20, 20, 20)),
    ]
    told = [asked.lines[0].tag_days for asked in evenings]
    assert told[:11] == [None] * 11
    assert told[11:20] == [1, 2, 3, 4, 0, 1, 2, 3, 4]


def test_a_shoe_goes_back_to_the_full_price_when_a_box_is_typed_in_and_can_come_down_again(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    office, rows = one_shoe(monkeypatch, FULL_PRICE)
    # Two of its three sizes came. The whole shoe goes back, the morning after.
    box = tuple(typed_in(row, MONDAY + 15 * DAY, 2) for row in rows[:2])
    assert first_day_of(tags(office, rows, 90, receipts=box)) == [
        (0, (0, 0, 0)),
        (11, (20, 20, 20)),
        (16, (0, 0, 0)),
        (76, (20, 20, 20)),
    ]


@pytest.mark.parametrize("rule", [RULE, RUNS_OUT])
def test_other_owners_leave_the_tag_when_a_box_comes(
    rule: MarkdownSteps, monkeypatch: pytest.MonkeyPatch
) -> None:
    office, rows = one_shoe(monkeypatch, rule)
    box = (typed_in(rows[1], MONDAY + 15 * DAY, 2),)
    assert first_day_of(tags(office, rows, 30, receipts=box)) == [
        (0, (0, 0, 0)),
        (11, (20, 20, 20)),
    ]


def test_a_box_that_nobody_typed_in_puts_nothing_back(monkeypatch: pytest.MonkeyPatch) -> None:
    office, rows = one_shoe(monkeypatch, FULL_PRICE)
    box = (typed_in(rows[1], MONDAY + 15 * DAY, 0),)
    assert first_day_of(tags(office, rows, 30, receipts=box))[1:] == [(11, (20, 20, 20))]


# --- In a whole store ---


@pytest.mark.parametrize("rule", [RULE, RUNS_OUT, FULL_PRICE], ids=lambda rule: rule.refills)
def test_the_owner_is_told_what_the_stores_own_tables_say(
    rule: MarkdownSteps, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every evening again from the tables a store can show: what is off, since when, what came."""
    steps(monkeypatch, replace(rule, again_after_days=14))
    evenings = watched(monkeypatch)
    options = FREELY if rule is FULL_PRICE else ONLY_MARKDOWNS
    happened = Counter()
    for index in (SMALL, 3):
        evenings.clear()
        happened += compared(evenings, live(index, options).observed)
    assert happened["gone"]
    assert happened["deeper"]
    assert bool(happened["back"]) == (rule is FULL_PRICE)


def compared(evenings: Sequence[Asked], observed: ObservedLog) -> Counter[str]:
    """How often each thing happened that a price tag can go through."""
    typed = {(row.day, row.variant_id) for row in observed.receipts if row.received_units > 0}
    posted = defaultdict(list)
    for row in observed.price_changes:
        posted[row.variant_id].append((row.day, row.discount_bps))
    left = {(row.day, row.variant_id): row.recorded_units for row in observed.snapshots}
    happened = Counter()
    for asked in evenings:
        for line in asked.lines:
            name = line.visible.variant_id
            assert line.came_in == ((asked.day, name) in typed)
            changes = [(day, bps) for day, bps in posted[name] if day <= asked.day]
            off = changes[-1][1] if changes else 0
            if off and left[asked.day, name] <= 0:
                # The last pair went today, and that ends it tonight.
                assert (line.marked_bps, line.tag_days) == (0, 0)
                happened["gone"] += 1
                continue
            assert line.marked_bps == off
            # A new tag is decided on the evening before the morning it is posted.
            since = (asked.day - changes[-1][0]).days + 1 if changes else None
            assert line.tag_days == since
            happened["deeper"] += len(changes) > 1 and changes[-1][1] > changes[-2][1] > 0
        for name in asked.plan.full_price:
            happened["back"] += 1
            # And so the price really goes back on the next morning.
            assert (asked.day + DAY, 0) in posted[name] or asked.day == evenings[-1].day
    return happened


def test_the_owner_goes_by_what_was_typed_in_and_not_by_what_came(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Half of the boxes are never typed in. The simulator knows of them, and the owner does not."""

    def careless(self: DrawnTroubles, delivery: Delivery) -> int:
        return delivery.received if sum(delivery.event_id.encode()) % 2 else 0

    monkeypatch.setattr(DrawnTroubles, "typed_units", careless)
    steps(monkeypatch, replace(FULL_PRICE, again_after_days=None))
    evenings = watched(monkeypatch)
    went_back = stayed = 0
    for index in (SMALL, 3):
        evenings.clear()
        result = live(index, FREELY)
        forgotten, typed = defaultdict(set), defaultdict(set)
        for row in result.hidden.receipt_errors:
            assert row.typed_units == 0 < row.true_units
            forgotten[row.at.date()].add(shoe_of(row.variant_id))
        for row in result.observed.receipts:
            if row.received_units:
                typed[row.day].add(row.variant_id)
        for asked in evenings:
            back = {shoe_of(name) for name in asked.plan.full_price}
            on_sale = {shoe_of(x.visible.variant_id) for x in asked.lines if x.marked_bps}
            there, new = Counter(), Counter()
            for name in (x.visible.variant_id for x in asked.lines if x.visible.recorded > 0):
                there[shoe_of(name)] += 1
                new[shoe_of(name)] += name in typed[asked.day]
            many = {shoe for shoe in on_sale if 0 < there[shoe] <= 2 * new[shoe]}
            assert back == many
            went_back += len(back)
            stayed += len(on_sale & forgotten[asked.day] - many)
    assert went_back
    assert stayed


def test_nobody_who_lets_a_shoe_run_out_orders_more_of_it() -> None:
    def refills(rule: MarkdownSteps) -> int:
        """How often a size on sale is ordered."""
        with pytest.MonkeyPatch.context() as patch:
            steps(patch, rule)
            evenings = watched(patch)
            live(2, replace(ON, campaigns=False))
        return sum(
            line.marked_bps > 0
            and line.visible.variant_id in {order.variant_id for order in asked.plan.orders}
            for asked in evenings
            for line in asked.lines
        )

    assert refills(RULE) > 0
    assert refills(RUNS_OUT) == 0


def test_a_carton_can_bring_a_size_that_is_to_run_out(monkeypatch: pytest.MonkeyPatch) -> None:
    """Nobody asked for it, and it comes with the others, as in life."""

    def cheap_carton(seed: int, run: Sequence[Variant]) -> CartonOffer:
        contents = tuple((row.variant_id, 1) for row in run)
        return replace(
            carton_offer(seed, run), contents=contents, minimum_cartons=1, tiers=((1, 9000),)
        )

    monkeypatch.setattr(assembly_back_office, "carton_offer", cheap_carton)
    office, rows = one_shoe(monkeypatch, replace(RUNS_OUT, by_shoe=False), cartons=True)
    # Only the sizes that are stuck are reduced, and here that is the last one.
    some = StyleMarkdowns(quiet_share=0.3, whole_share=0.0)
    office.policy = replace(office.policy, style_markdowns=some)
    evenings = watched(monkeypatch)
    one, other, stuck = (row.variant_id for row in rows)
    sold = {(name, MONDAY + n * DAY): 2 for name in (one, other) for n in range(-30, 40)}
    brought = 0
    for day in days_from(MONDAY, 40):
        view = Told({one: 1, other: 1, stuck: 3}, sold)
        morning = office.morning(day, view)
        orders = {order.variant_id for order in office.evening(day, view).orders}
        asked_for = {order.variant_id for order in evenings[-1].plan.orders}
        if morning.discount_bps:
            assert morning.discount_bps == {stuck: 2000} or morning.discount_bps[stuck] > 2000
            assert stuck not in asked_for
            brought += stuck in orders
    assert brought


@pytest.mark.parametrize("index", [2, SMALL])
def test_stock_and_money_add_up(index: int) -> None:
    result = lived(index)
    assert reconcile(result.observed, result.hidden) == ()
    cash = result.observed.cash
    opening = source(index, ALL)["resolved"]["opening_cash_cents"]
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0, "clearing": 1}
    moved = sum(signs[row.kind] * row.cents for row in result.observed.postings)
    assert cash[-1].cash_cents == opening + moved


def test_a_season_still_begins_at_the_full_price(monkeypatch: pytest.MonkeyPatch) -> None:
    """Also for a shoe that was marked down more than once."""
    steps(monkeypatch, replace(RULE, again_after_days=14))
    monkeypatch.setattr(assembly_back_office, "sells_all_year", lambda *_: None)
    ended = 0
    for index in (SMALL, 3, 5):
        scenario = world_store(SEED, index, MONDAY, 200, ONLY_MARKDOWNS)
        office = scenario.back_office
        result = run_batch(run_id="r", seed=SEED, scenarios=[scenario], code_revision="test")
        posted = defaultdict(list)
        for row in result.observed.price_changes:
            posted[row.variant_id].append((row.day, row.discount_bps))
        for row in office.rows:
            for day in (MONDAY + n * DAY for n in range(30, 200)):
                if office._season_start(row, day) != day or day <= row.launch:
                    continue
                before = [bps for when, bps in posted[row.variant_id] if when < day]
                now = [bps for when, bps in posted[row.variant_id] if when <= day]
                ended += bool(before and before[-1])
                assert not now or now[-1] == 0
    assert ended


# --- The same again ---


@pytest.mark.parametrize("index", [2, SMALL])
def test_a_shorter_run_is_the_start_of_a_longer_one(index: int) -> None:
    short, long = live(index, ALL, 60), live(index, ALL, 120)
    name, last = f"store-{index}", MONDAY + 59 * DAY
    assert rows_of(short, name, last) == rows_of(long, name, last)


def test_one_scenario_run_twice_is_the_same_both_times() -> None:
    scenario = world_store(SEED, SMALL, MONDAY, 120, ALL)
    one, two = (
        run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
        for _ in range(2)
    )
    assert one == two


def test_two_fresh_pythons_make_the_same_files(tmp_path: Path) -> None:
    settings = Settings(SEED, 2, 120, MONDAY, ALL)
    one, two = (make_in_a_fresh_process(settings, "run", tmp_path / part) for part in "ab")
    assert run_fingerprint(one) == run_fingerprint(two)
    off = make_dataset(replace(settings, options=ALL_BUT), "off", tmp_path)
    assert run_fingerprint(off) != run_fingerprint(one)


# --- Two buying rules side by side ---


def test_two_buying_rules_still_meet_the_same_people(tmp_path: Path) -> None:
    """Prices follow from what is sold and what comes in, so they differ between two rules, as they
    do without the setting. Who walks in does not, and that is what the policy table needs."""
    options = replace(ALL, patient_shoppers=False)
    runs = [
        make_dataset(
            Settings(SEED, 2, 90, MONDAY, replace(options, buying_rule=rule)), rule, tmp_path
        )
        for rule in ("owner", "last_month")
    ]
    table = compare_policies(runs)
    assert len(table.policies) == 2
    assert table.stores_with_other_products == 0


# --- What is hidden and what is not ---


def test_nothing_the_store_can_show_has_what_it_drew(tmp_path: Path) -> None:
    names = {field.name for field in fields(MarkdownSteps)}
    columns = {column for table in EXPORTED.values() for column in table} | set(FEATURE_ALLOWLIST)
    assert not columns & names
    run_dir = make_dataset(Settings(SEED, 3, 40, MONDAY, ALL), "small", tmp_path)
    assert "again_after_days" in (run_dir / "manifest.json").read_text(encoding="utf-8")
    files = [f for f in export_run(run_dir, tmp_path / "export").rglob("*") if f.is_file()]
    assert files
    for file in files:
        content = file.read_bytes()
        for name in ("again_after_days", "step_bps", "deepest_bps", "by_shoe", "markdown_steps"):
            assert name.encode() not in content, file.name


# --- The command ---


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    small = ["--seed", "42", "--stores", "3", "--days", "100", "--first-day", "2026-01-05"]
    usual = parse([*small, "--style-markdowns"])
    on = parse([*small, "--style-markdowns", "--markdown-steps"])
    assert on.settings.options == ON
    assert on.run_id == default_run_id(on.settings)
    assert "markdown-steps" in on.run_id
    assert "markdown-steps" not in usual.run_id
