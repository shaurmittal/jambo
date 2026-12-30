"""Pairs in the wrong box, and a till that is wrong before the first day (WRONG-BOXES.md).

The world has the rule (world/wrong_boxes.py). These tests hold the runtime to its part: every store
gets a share of its own, the record of a shop that exists already starts apart from its shelf and
that of a new opening does not, the shelf of the first day is the one it always was, a hidden table
says which pair went into which box, the stock and the money still add up, nothing that a store can
show says any of it, and with the setting off nothing moves. What happens after one request is
tested by hand in tests/core/test_sim_wrong_boxes.py.
"""

import json
from collections import Counter
from collections.abc import Mapping
from dataclasses import fields, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import rows_of

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import EXCHANGE, WrongBox
from jambo_ml.simulate.observations.observed import ObservedSale
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.record_habits import record_habits
from jambo_ml.simulate.storage.parquet import read_hidden, read_observed, run_fingerprint
from jambo_ml.simulate.troubles import daily_loss_chance
from jambo_ml.simulate.world.costs_of_sales import is_new_opening
from jambo_ml.simulate.world.shopper import preferences
from jambo_ml.simulate.world.stock_counts import stock_counts
from jambo_ml.simulate.world.wrong_boxes import (
    put_back_as,
    weeks_since_a_count,
    wrong_at_first,
    wrong_box_share,
)
from jambo_ml.simulate.world.wrong_rings import all_alike

SEED = 42
MONDAY = date(2026, 1, 5)
# Another season and another year, so that no day can be written into the code.
AUTUMN = date(2027, 9, 13)
DAY = timedelta(days=1)
LONG, SHORT = 120, 60

OFF = WorldOptions(fixed_costs=True, costs_of_sales=True, stock_counts=True)
ON = replace(OFF, wrong_boxes=True)
# Every setting that is wired. The audit's list can have this one in it one day, so it is switched
# off here and not left to the list. With the shop limits a store can be drawn again and has
# another number then, and these tests ask for stores by their number.
ALL_BUT = replace(EVERYTHING, smallest_shop=False, largest_shop=False, wrong_boxes=False)
ALL = replace(ALL_BUT, wrong_boxes=True)
BOTH, IDS = [ON, ALL], ["alone", "with everything"]
# With seed 42 the stores 0 and 2 exist already and store 1 is a new opening. In store 2 a pair is
# in the wrong box after 5 of 100 people who ask, and store 6 has never counted. The owner of
# store 7 has money enough to see what the record does to it. In store 27 all goes wrong that can:
# boxes, sales, deliveries, late sales and thefts.
NEW, CARELESS, NEVER_COUNTED, WELL_OFF, ALL_GOES_WRONG = 1, 2, 6, 7, 27


@lru_cache(maxsize=64)
def store_at(
    index: int, options: WorldOptions, days: int = 1, first_day: date = MONDAY
) -> StoreScenario:
    return world_store(SEED, index, first_day, days, options)


def live(index: int, options: WorldOptions = ON, days: int = LONG) -> RunResult:
    scenario = store_at(index, options, days)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=16)(live)


# --- Switched off, or in a store that looks into every box ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().wrong_boxes is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD
    assert not list(small.rglob("*wrong_boxes*"))


def test_switched_off_nobody_draws_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked which box a pair is in")

    for name in ("wrong_box_share", "put_back_as", "wrong_at_first", "weeks_since_a_count"):
        monkeypatch.setattr(assembly, name, never)
    for options in (WorldOptions(), OFF, ALL_BUT):
        scenario = world_store(SEED, 0, MONDAY, 30, options)
        assert scenario.floor is scenario.opening_record is None
        assert "wrong_boxes" not in scenario.source["resolved"]
        run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


@pytest.mark.parametrize(
    ("with_what", "missing"),
    [
        ({}, "stock_counts"),
        ({"fixed_costs": True, "costs_of_sales": True}, "stock_counts"),
        ({"stock_counts": True}, "costs_of_sales"),
        ({"stock_counts": True, "fixed_costs": True}, "costs_of_sales"),
    ],
)
def test_it_is_refused_without_who_counts_and_who_is_new(
    with_what: dict[str, bool], missing: str
) -> None:
    with pytest.raises(ValueError, match=f"wrong_boxes is about .* It needs .*{missing}"):
        WorldOptions(**with_what, wrong_boxes=True)


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_a_new_shop_that_looks_into_every_box_lives_the_days_it_did_without_it(
    options: WorldOptions, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(assembly, "wrong_box_share", lambda *_, **__: 0.0)
    on, off = (
        run_batch(
            run_id="run-1",
            seed=SEED,
            scenarios=[world_store(SEED, NEW, MONDAY, SHORT, one)],
            code_revision="test",
        )
        for one in (options, replace(options, wrong_boxes=False))
    )
    assert rows_of(on, f"store-{NEW}") == rows_of(off, f"store-{NEW}")


# --- Written down ---


@pytest.mark.parametrize("options", [OFF, ALL_BUT], ids=IDS)
def test_the_manifest_has_the_share_of_each_store_and_nothing_else_moves(
    options: WorldOptions,
) -> None:
    shares, segments = [], set()
    for index in range(20):
        off = store_at(index, options)
        on = store_at(index, replace(options, wrong_boxes=True))
        shoes = on.store.segment != "apparel"
        segments.add(on.store.segment)
        shares.append(wrong_box_share(SEED, on.store.store_id, shoes=shoes))
        was, now = dict(off.source["resolved"]), dict(on.source["resolved"])
        assert now.pop("wrong_boxes") == shares[-1]
        if options.owner_pay:  # it goes by what the record says of the opening stock
            del was["opening_cash_cents"], now["opening_cash_cents"]
        assert now == was
        assert on.source.get("interim") == off.source.get("interim")
    assert segments == {"footwear", "apparel"}
    assert min(shares) == 0 < max(shares) <= 0.15
    json.dumps(on.source["resolved"])


# --- The first day ---


def by_the_world(scenario: StoreScenario, options: WorldOptions) -> Mapping[str, int]:
    """What the till says on the first day, asked of the world by hand."""
    store, first_day = scenario.store, scenario.first_day
    rows = [row for row in scenario.demand.rows if row.launch <= first_day]
    lost = (record_habits(SEED, store.store_id).daily_loss_chance if options.record_habits
            else daily_loss_chance(SEED, store.store_id))  # fmt: skip
    if options.store_operation_rules:  # with them a store can be one where nothing vanishes
        lost *= scenario.source["resolved"]["operation_rules"]["shrinkage"]
    says = wrong_at_first(
        wrong_box_share(SEED, store.store_id, shoes=store.segment != "apparel"),
        SEED,
        store.store_id,
        {row.variant_id: scenario.opening_units[row.variant_id] for row in rows},
        all_alike(rows),
        weeks=weeks_since_a_count(stock_counts(SEED, store.store_id), first_day),
        asks_a_week=store.weekly_visits * preferences(SEED, store).conversion,
        lost_a_day=lost,
    )
    return {**scenario.opening_units, **says}


@pytest.mark.parametrize("first_day", [MONDAY, AUTUMN])
@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_the_till_of_a_shop_that_exists_starts_wrong_and_that_of_a_new_one_right(
    options: WorldOptions, first_day: date
) -> None:
    wrong, new = Counter(), 0
    for index in range(8):
        on = store_at(index, options, 1, first_day)
        off = store_at(index, replace(options, wrong_boxes=False), 1, first_day)
        # What is really there stays as it was drawn.
        assert on.opening_units == off.opening_units
        result = run_batch(run_id="run-1", seed=SEED, scenarios=[on], code_revision="test")
        without = run_batch(run_id="run-1", seed=SEED, scenarios=[off], code_revision="test")
        assert result.hidden.opening_balances == without.hidden.opening_balances
        shelf = {row.variant_id: row.physical_units for row in result.hidden.opening_balances}
        record = {row.variant_id: row.recorded_units for row in result.observed.opening_stock}
        assert shelf == {name: on.opening_units[name] for name in shelf}
        if is_new_opening(SEED, on.store.store_id):
            new += 1
            assert record == shelf
            assert result.observed.opening_stock == without.observed.opening_stock
            continue
        says = by_the_world(on, options)
        assert record == {name: says[name] for name in record}
        wrong[index] = sum(record[name] != units for name, units in shelf.items())
        assert min(record.values()) >= 0
        launch = {row.variant_id: row.launch for row in on.demand.rows}
        assert all(record[v] == shelf[v] for v in shelf if launch[v] > first_day)
        # The same number of rows, with the same names and numbers as ever.
        assert [replace(row, recorded_units=0) for row in result.observed.opening_stock] == [
            replace(row, recorded_units=0) for row in without.observed.opening_stock
        ]
    assert new >= 1 and wrong[CARELESS] > 100 and min(wrong.values()) >= 1


def test_what_was_lost_before_goes_by_the_chance_that_the_run_has(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Without shrinkage nothing vanishes in the run, so nothing has vanished before it."""
    told = []

    def asking(*about: object, **sums: float) -> dict[str, int]:
        told.append(sums["lost_a_day"])
        return wrong_at_first(*about, **sums)

    monkeypatch.setattr(assembly, "wrong_at_first", asking)
    for options in (ON, replace(ON, record_habits=True), replace(ON, shrinkage=False)):
        world_store(SEED, NEVER_COUNTED, MONDAY, 1, options)
    name = f"store-{NEVER_COUNTED}"
    assert told == [
        daily_loss_chance(SEED, name),
        record_habits(SEED, name).daily_loss_chance,
        0.0,
    ]


@pytest.mark.parametrize(
    ("index", "options", "too_much"),
    [(NEVER_COUNTED, replace(ON, owner_pay=True), 1.05), (WELL_OFF, ALL, 1.01)],
    ids=IDS,
)
def test_the_owner_counts_the_opening_stock_by_the_record(
    index: int, options: WorldOptions, too_much: float
) -> None:
    """The money for empty shelves goes by what the till says is on them.

    In store 6 nobody ever counts, so the till has a twentieth more than is there. Its owner thinks
    that the shelves are fuller than they are, and opens with that much less in the bank.
    """
    off, on = (store_at(index, one) for one in (replace(options, wrong_boxes=False), options))
    assert on.source["resolved"]["owner_pay"]["kind"] != "as it comes"
    cost = {row.variant_id: row.cost_cents for row in on.demand.rows}
    shelf = sum(units * cost[name] for name, units in on.opening_units.items())
    record = sum(units * cost[name] for name, units in on.opening_record.items())
    assert record > too_much * shelf
    cash = [one.source["resolved"]["opening_cash_cents"] for one in (off, on)]
    assert cash[0] - cash[1] == record - shelf
    # Another opening stock is a question about the shoppers, and never moves the bank.
    twice = store_at(index, replace(options, stock_multiplier=2.0))
    assert twice.source["resolved"]["opening_cash_cents"] == cash[1]
    assert twice.opening_record == by_the_world(twice, options) != on.opening_record


# --- After each request ---


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_the_world_says_which_pair_goes_into_which_box(options: WorldOptions) -> None:
    """The shelf of every day, worked out again from what happened, says so request by request."""
    seen: Counter[str] = Counter()
    for index in (NEW, CARELESS):
        result, scenario = lived(index, options), store_at(index, options, LONG)
        name, log, hidden = scenario.store.store_id, result.observed, result.hidden
        share = wrong_box_share(SEED, name, shoes=scenario.store.segment != "apparel")
        alike, heard = all_alike(scenario.demand.rows), []

        class Listens:
            """The store's own floor, and what it was told."""

            def put_back_as(
                self, request_id: str, asked_for: str, shelf: Mapping[str, int]
            ) -> tuple[str, str] | None:
                here = dict.fromkeys((asked_for, *alike[asked_for].beside))  # noqa: B023
                here = {size: shelf[size] for size in here}
                mixed = scenario.floor.put_back_as(request_id, asked_for, shelf)  # noqa: B023
                heard.append((request_id, asked_for, here, mixed))  # noqa: B023
                return mixed

        again = run_batch(
            run_id="run-1",
            seed=SEED,
            scenarios=[replace(scenario, floor=Listens())],
            code_revision="test",
        )
        assert (again.observed, again.hidden) == (log, hidden)
        # Every wish that was answered, in the order of the day and no other.
        assert [(row.event_id, row.first_choice) for row in hidden.outcomes] == [
            (request_id, asked_for) for request_id, asked_for, *_ in heard
        ]
        for request_id, asked_for, here, mixed in heard:
            assert mixed == put_back_as(share, SEED, name, request_id, asked_for, alike, here)
        boxes = [(row.event_id, row.pair, row.box) for row in hidden.wrong_boxes]
        assert boxes == [(name, *mixed) for name, _, _, mixed in heard if mixed is not None]
        at = {row.event_id: row.at for row in hidden.outcomes}
        assert all(row.at == at[row.event_id] for row in hidden.wrong_boxes)
        seen["wrong"] += len(boxes)
        seen["asks"] += len(heard)
        seen["in an exchange"] += sum(EXCHANGE in request_id for request_id, *_ in boxes)
    assert seen["wrong"] > 20
    assert options == ON or seen["in an exchange"] or seen["wrong"] > 100


# --- It stays a world that adds up ---


def the_money_adds_up(result: RunResult, opening_cents: int) -> None:
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0}
    signs |= {"clearing": 1, "loan": 1, "owner": -1}
    cash: Counter[date] = Counter()
    for row in result.observed.postings:
        cash[row.day] += signs[row.kind] * row.cents
    bank = opening_cents
    assert result.observed.cash
    for row in result.observed.cash:
        bank += cash[row.day]
        assert row.cash_cents == bank


@pytest.mark.parametrize("options", BOTH, ids=IDS)
@pytest.mark.parametrize("index", [NEW, CARELESS])
def test_stock_and_money_add_up(index: int, options: WorldOptions) -> None:
    result = lived(index, options)
    boxes = result.hidden.wrong_boxes
    assert reconcile(result.observed, result.hidden) == ()
    # And the check does look: with one of the hidden rows missing it does not add up.
    problems = reconcile(result.observed, replace(result.hidden, wrong_boxes=boxes[1:]))
    assert {row.variant_id for row in problems} == {boxes[0].pair, boxes[0].box}
    the_money_adds_up(result, store_at(index, options).source["resolved"]["opening_cash_cents"])


def test_with_all_that_sets_shelf_and_record_apart_it_adds_up_and_a_count_puts_it_right() -> None:
    """Boxes, sales and deliveries that are wrong, thefts, late sales and counts, all in one."""
    result = lived(ALL_GOES_WRONG, ALL)
    log, hidden = result.observed, result.hidden
    for table in ("wrong_boxes", "wrong_rings", "receipt_errors", "losses", "late_entries"):
        assert getattr(hidden, table), table
    assert reconcile(log, hidden) == ()
    # In the evening after a count the record of a size is the shelf, unless something went wrong
    # with it again on the same day.
    shelf = {(row.day, row.variant_id): row.physical_units for row in hidden.balances}
    record = {(row.day, row.variant_id): row.recorded_units for row in log.snapshots}
    why = {row.observed_event_id: row.cause for row in hidden.adjustment_causes}
    counted = {
        (row.day, row.variant_id) for row in log.adjustments if why[row.event_id] == "recount"
    }
    day_of = {row.event_id: row.day for row in log.sales}
    again = {
        (day, name)
        for row in hidden.wrong_boxes
        for day in [next(d.day for d in log.store_days if d.opens_at <= row.at < d.closes_at)]
        for name in (row.pair, row.box)
    }
    again |= {
        (day_of[row.observed_event_id], name)
        for row in hidden.wrong_rings
        for name in (row.bought, row.rung_up)
    }
    again |= {(row.day, row.variant_id) for row in hidden.losses}
    again |= {(row.day, row.variant_id) for row in log.receipts}
    late = {row.variant_id for row in hidden.late_entries}
    checked = [key for key in counted - again if key[1] not in late]
    assert len(checked) > 50
    assert all(record[key] == shelf[key] for key in checked)
    # Some of them were wrong since before the first day.
    opened = {row.variant_id: row.physical_units for row in hidden.opening_balances}
    wrong = {r.variant_id for r in log.opening_stock if r.recorded_units != opened[r.variant_id]}
    assert wrong & {name for _, name in checked}


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_twice_is_the_same_and_a_shorter_run_is_the_start_of_a_longer_one(
    options: WorldOptions,
) -> None:
    last = MONDAY + (SHORT - 1) * DAY
    for index in (NEW, CARELESS):
        one, two = (live(index, options, SHORT) for _ in range(2))
        assert one == two
        rows = [rows_of(run, f"store-{index}", last) for run in (one, lived(index, options))]
        # A run can only say who came back for a markdown while it lasted.
        for part in rows:
            part["waiting_shoppers"] = [
                replace(row, came_back_day=None) for row in part["waiting_shoppers"]
            ]
        assert rows[0] == rows[1]


# --- What is hidden ---


def test_nothing_a_store_can_show_says_what_is_in_which_box(tmp_path: Path) -> None:
    """Not the setting, its table or its columns, and no row that names a request of it."""
    said = {"wrong_boxes", "wrong_box", "wrong-box", "opening_record", "put_back"}
    columns = {part.name for part in fields(WrongBox)} - {p.name for p in fields(ObservedSale)}
    assert columns == {"pair", "box"}
    schemas = []
    for number, (name, options) in enumerate((("with", ALL), ("without", ALL_BUT))):
        run_dir = make_dataset(Settings(SEED, 3, SHORT, MONDAY, options), name, tmp_path / name)
        exported = export_run(run_dir, tmp_path / f"export-{number}")
        files = [p for top in (run_dir / "observed", exported) for p in top.rglob("*")]
        files = [path for path in files if path.is_file()]
        for path in files:
            assert not any(word.encode() in path.read_bytes() for word in said), path
        tables = [path for path in files if path.suffix == ".parquet"]
        schemas.append({path.name: pl.read_parquet_schema(path) for path in tables})
        there = [path.name for path in run_dir.rglob("*wrong_boxes*")]
        assert there == (["synthetic_hidden_wrong_boxes.parquet"] if name == "with" else [])
        if name == "without":
            continue
        hidden = read_hidden(run_dir)
        requests = {row.event_id for row in hidden.wrong_boxes}
        assert requests and "wrong_boxes" in (run_dir / "manifest.json").read_text("utf-8")
        for path in tables:
            table = pl.read_parquet(path)
            for column in table.select(pl.col(pl.String)).columns:
                assert not requests & set(table[column].to_list()), (path, column)
        for store_id in {row.store_id for row in hidden.balances}:
            log, truth = read_observed(run_dir).for_store(store_id), hidden.for_store(store_id)
            assert reconcile(log, truth) == ()
            # Its records are numbered without a gap that would show where a pair went.
            numbers = {row.sequence for table in fields(log) if table.name not in
                       ("stores", "store_days") for row in getattr(log, table.name)}  # fmt: skip
            assert numbers == set(range(1, len(numbers) + 1))
    assert schemas[0] == schemas[1] and schemas[0]
    assert not set(FEATURE_ALLOWLIST) & (said | columns)


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2027-09-13"]
NEEDED = ["--stock-counts", "--fixed-costs", "--costs-of-sales"]


def test_the_command_takes_it_and_makes_the_same_files_twice(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    on = parse([*SMALL_RUN, *NEEDED, "--wrong-boxes"])
    assert on.settings.options == ON
    assert on.run_id == default_run_id(on.settings) and "wrong-boxes" in on.run_id
    with pytest.raises(SystemExit):
        parse([*SMALL_RUN, "--wrong-boxes"])
    assert "wrong_boxes is about" in capsys.readouterr().err
    # --check-repeat makes the second one in a fresh Python.
    arguments = [*SMALL_RUN, *NEEDED, "--wrong-boxes", "--check-repeat", "--out", str(tmp_path)]
    assert main(arguments) == 0
