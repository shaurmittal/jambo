"""How an owner keeps the stock record right (ml/docs/world/STOCK-COUNTS.md).

The world has the rule (world/stock_counts.py). These tests hold the runtime to its part: every
owner gets a way of their own to count, they are told what is odd by the store's own records and
what somebody asked for that was gone, what they put down is counted before the shop opens again,
the stock and the money still add up, nothing that a store can show says what kind of owner it has,
and with the setting off nothing moves. What the owner hears of an empty shelf is tested by hand in
tests/core/test_sim_back_office.py.
"""

import json
from collections import Counter, defaultdict
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, field, fields, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import WrittenView, days_from, rows_of

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.core.store_run import RECOUNT
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.merchant import Snapshot
from jambo_ml.simulate.world.stock_counts import StockCounts, counts_tonight, stock_counts

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
LONG, SHORT = 120, 60

OFF = WorldOptions(owner_habits=True, store_operation_rules=True)
ON = replace(OFF, stock_counts=True)
# Every setting that is wired. The audit's list can have this one in it one day, so it is switched
# off here and not left to the list. With the shop limits a store can be drawn again and has
# another number then, and these tests ask for stores by their number. A pair that is rung up wrong
# moves the record of a size that nobody asked for, and is tested in its own file. So is a pair in
# the wrong box, which cannot be on without this one.
ALL_BUT = replace(
    EVERYTHING,
    stock_counts=False,
    smallest_shop=False,
    largest_shop=False,
    wrong_rings=False,
    wrong_boxes=False,
)
ALL = replace(ALL_BUT, stock_counts=True)


def live(index: int, options: WorldOptions = ON, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=32)(live)


def recounts(result: RunResult) -> dict[date, set[str]]:
    """What was counted on each day and moved the record or not, from the store's own rows."""
    counted = {
        row.observed_event_id for row in result.hidden.adjustment_causes if row.cause == RECOUNT
    }
    found: dict[date, set[str]] = defaultdict(set)
    for row in result.observed.adjustments:
        if row.event_id in counted:
            found[row.day].add(row.variant_id)
    return found


# --- Switched off, or with nothing to work on ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().stock_counts is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD


def test_switched_off_nobody_draws_it_or_asks_what_was_gone(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked how this owner counts")

    monkeypatch.setattr(assembly_back_office, "stock_counts", never)
    monkeypatch.setattr(assembly_back_office, "counts_tonight", never)
    monkeypatch.setattr("jambo_ml.simulate.core.owner_view.OwnerView.found_empty_on", never)
    for options in (WorldOptions(), OFF, ALL_BUT):
        assert "stock_counts" not in world_store(SEED, 0, MONDAY, 1, options).source["resolved"]
        live(0, options, 30)


def test_without_an_owner_it_changes_nothing() -> None:
    nobody = replace(OFF, buying=False)
    on = replace(nobody, stock_counts=True)
    assert rows_of(live(0, on, SHORT), "store-0") == rows_of(live(0, nobody, SHORT), "store-0")


# --- Written down ---


@pytest.mark.parametrize("options", [OFF, ALL_BUT], ids=["alone", "with everything"])
def test_the_manifest_has_the_way_of_each_owner_and_nothing_else_moves(
    options: WorldOptions,
) -> None:
    times, looks = set(), set()
    for index in range(20):
        off = world_store(SEED, index, MONDAY, 1, options)
        on = world_store(SEED, index, MONDAY, 1, replace(options, stock_counts=True))
        drawn = stock_counts(SEED, on.store.store_id)
        says = {part.name: getattr(drawn, part.name) for part in fields(StockCounts)}
        if drawn.times_a_year == 0:
            # On which day and how much at a time is no number that somebody could go by then.
            says |= {"begins": None, "sizes_a_morning": None}
        assert on.source["resolved"] == off.source["resolved"] | {"stock_counts": says}
        assert on.source.get("interim") == off.source.get("interim")
        assert on.back_office.policy == off.back_office.policy
        times.add(drawn.times_a_year)
        looks.add(drawn.odd_a_night == 0)
    assert times == {0, 1, 2, 4} and looks == {True, False}
    json.dumps(on.source["resolved"])


# --- By hand ---

STORE = business(SEED, 1)
NEVER = StockCounts(0, 0, 200, 0, 0.0)


@dataclass
class ShopView(WrittenView):
    """The same, with what somebody asked for on each day that was gone."""

    gone: Mapping[date, Collection[str]] = field(default_factory=dict)

    def found_empty_on(self, day: date) -> frozenset[str]:
        return frozenset(self.gone.get(day, ()))


def sizes(launches: Sequence[date] = (MONDAY,) * 12) -> tuple[Variant, ...]:
    rows = sorted(catalog(SEED, STORE, MONDAY), key=lambda row: row.variant_id)
    return tuple(
        replace(row, launch=launch, cost_cents=1000, price_cents=2600)
        for row, launch in zip(rows, launches, strict=False)
    )


def by_hand(
    monkeypatch: pytest.MonkeyPatch,
    rule: StockCounts | None,
    days: int,
    *,
    rows: Sequence[Variant] | None = None,
    recorded: Mapping[str, int] | None = None,
    sold: Mapping[tuple[str, date], int] | None = None,
    gone: Mapping[date, Collection[str]] | None = None,
    **changes: object,
) -> dict[int, tuple[str, ...]]:
    """What is counted, by the number of the day, in a store with 3 of each size that sells none."""
    if rule is not None:
        monkeypatch.setattr(assembly_back_office, "stock_counts", lambda *_: rule)
    rows = sizes() if rows is None else rows
    office = WorldBackOffice(
        seed=SEED, store_id=STORE.store_id, currency=STORE.currency, first_day=MONDAY, rows=rows,
        opening_cash=10**8, markdowns=False, campaigns=False, stock_counts=rule is not None,
        **changes,
    )  # fmt: skip
    stock = {row.variant_id: 3 for row in rows} | dict(recorded or {})
    counted = {}
    for number, day in enumerate(days_from(MONDAY, days)):
        past = {key: units for key, units in (sold or {}).items() if key[1] <= day.day}
        view = ShopView(stock, past, gone=gone or {})
        counted[number] = office.morning(day, view).recounts
        office.evening(day, view)
    return {number: names for number, names in counted.items() if names}


def test_the_whole_shop_is_counted_over_some_mornings_once_and_without_what_is_not_there_yet(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = sizes((*(MONDAY,) * 11, MONDAY + 60 * DAY))
    names = [row.variant_id for row in rows][:11]
    rule = replace(NEVER, times_a_year=1, begins=(MONDAY + 9 * DAY).toordinal() % 365)
    # They go through it on the evening of day 9, and count on the mornings after it.
    assert by_hand(monkeypatch, replace(rule, sizes_a_morning=5), 50, rows=rows) == {
        10: tuple(names[:5]),
        11: tuple(names[5:10]),
        12: tuple(names[10:]),
    }


def test_an_owner_looks_into_a_few_odd_sizes_an_evening_and_leaves_what_was_just_counted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    everything = by_hand(monkeypatch, None, 90)
    first = min(everything)
    assert set(everything[first]) == {row.variant_id for row in sizes()}
    few = by_hand(monkeypatch, replace(NEVER, odd_a_night=2), 90)
    assert min(few) == first and {len(names) for names in few.values()} == {2}
    # Each morning two others, until all twelve had their turn. Then nobody looks for a while.
    six = [name for day in range(first, first + 6) for name in few[day]]
    assert sorted(six) == sorted(everything[first])
    days = sorted(few)
    assert days[:7] == [*range(first, first + 6), first + 28]
    assert by_hand(monkeypatch, NEVER, 90) == {}


def test_what_was_counted_with_the_whole_shop_is_not_odd_again_a_few_days_later(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    looks = replace(NEVER, odd_a_night=12)
    first = min(by_hand(monkeypatch, looks, 90))
    begins = (MONDAY + (first - 5) * DAY).toordinal() % 365
    found = by_hand(monkeypatch, replace(looks, times_a_year=1, begins=begins), 90)
    # The whole shop on the morning before, and what is odd 28 days after that.
    assert sorted(found)[:2] == [first - 4, first + 24]


def test_a_record_below_zero_is_counted_the_next_morning_by_everybody(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    name = sizes()[4].variant_id
    found = by_hand(monkeypatch, NEVER, 4, recorded={name: -1})
    # It stays below zero in this view, and every morning somebody goes and looks.
    assert found == {1: (name,), 2: (name,), 3: (name,)}


def test_what_somebody_asked_for_and_was_gone_is_counted_the_next_morning(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = sizes((*(MONDAY,) * 11, MONDAY + 60 * DAY))
    gone = {MONDAY + 3 * DAY: {rows[2].variant_id, rows[11].variant_id}}
    asked = {"rows": rows, "gone": gone}
    # What is not on sale yet is no part of the shop.
    assert by_hand(monkeypatch, replace(NEVER, writes_down=1.0), 10, **asked) == {
        4: (rows[2].variant_id,)
    }
    assert by_hand(monkeypatch, NEVER, 10, **asked) == {}
    # And nobody asks for the day before.
    assert by_hand(monkeypatch, replace(NEVER, writes_down=1.0), 4, **asked) == {}


def test_what_leaves_the_shop_in_the_morning_is_not_counted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    going = sizes()[0].variant_id
    monkeypatch.setattr(WorldBackOffice, "_leftovers", lambda *_: (going,))
    monkeypatch.setattr(WorldBackOffice, "_sell_the_leftovers", lambda *_: ())
    whole = replace(NEVER, times_a_year=1, begins=MONDAY.toordinal() % 365, writes_down=1.0)
    found = by_hand(monkeypatch, whole, 2, gone={MONDAY: {going}}, recorded={going: 3})
    assert set(found[1]) == {row.variant_id for row in sizes()} - {going}


# --- In whole stores ---


def asked_for_and_gone(result: RunResult) -> dict[date, set[str]]:
    """Worked out from the tables: the record at the moment of each request, and what they got."""
    log, moves = result.observed, []
    moves += [(row.at, row.variant_id, row.received_units) for row in log.receipts]
    moves += [(row.at, row.variant_id, 1) for row in log.returns if row.restocked]
    moves += [(row.at, row.variant_id, row.delta_units) for row in log.adjustments]
    late = {row.event_id for row in log.sales if row.available_at > row.at}
    moves += [(row.available_at, row.variant_id, -1) for row in log.sales if row.event_id in late]
    moves.sort()
    record = Counter({row.variant_id: row.recorded_units for row in log.opening_stock})
    closes = [(row.at, row.day) for row in log.cash]
    found: dict[date, set[str]] = defaultdict(set)
    for row in sorted(result.hidden.outcomes, key=lambda row: row.sequence):
        while moves and moves[0][0] <= row.at:
            _, name, units = moves.pop(0)
            record[name] += units
        day = next(day for at, day in closes if row.at < at)
        for name in (row.first_choice, *row.alternatives):
            if name == row.fulfilled_variant:
                # One who wants two things asks for the second when the first is off the record.
                record[name] -= row.sale_event_id not in late
                break
            if record[name] > 0:
                found[day].add(name)
    return found


@pytest.mark.parametrize(
    ("index", "options", "least"), [(2, ON, 10), (4, ALL, 10)], ids=["alone", "with everything"]
)
def test_the_owner_goes_by_the_records_and_by_what_somebody_asked_for(
    index: int, options: WorldOptions, least: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    told: dict[date, tuple[Collection[Snapshot], Collection[str], tuple[str, ...]]] = {}

    def counting(
        rule: StockCounts, seed: int, day: date, *, odd: Collection[Snapshot], **more: object
    ) -> tuple[str, ...]:
        told[day] = odd, more["empty"], counts_tonight(rule, seed, day, odd=odd, **more)
        return told[day][2]

    monkeypatch.setattr(assembly_back_office, "counts_tonight", counting)
    result = live(index, options)
    recorded = {(row.day, row.variant_id): row.recorded_units for row in result.observed.snapshots}
    launch = {row.variant_id: row.launch_day for row in result.observed.catalog}
    gone, counted = asked_for_and_gone(result), recounts(result)
    cleared = {(row.day, row.variant_id) for row in result.hidden.clearances}
    assert sum(map(len, gone.values())) >= least and any(odd for odd, _, _ in told.values())
    closed = {row.day for row in result.hidden.closings}
    for day, (odd, empty, names) in told.items():
        for seen in odd:
            assert seen.recorded == recorded[day, seen.variant_id]
        # Without what leaves the shop tomorrow.
        assert set(empty) == {v for v in gone[day] if (day + DAY, v) not in cleared}
        assert all(launch[name] <= day for name in names)
        if day + DAY in told and day not in closed and options == ON:
            # What suppliers were right about is counted too, with pays_by_record.
            assert counted[day + DAY] == set(names)


def test_there_are_fewer_counts_and_more_of_them_find_something() -> None:
    for options, stores in ((ON, 4), (ALL, 2)):
        counts, wrong = [], []
        for one in (replace(options, stock_counts=False), options):
            runs = [lived(index, one) for index in range(stores)]
            counts.append(sum(len(names) for run in runs for names in recounts(run).values()))
            wrong.append(
                sum(
                    shelf.physical_units != record.recorded_units
                    for run in runs
                    for shelf, record in zip(
                        run.hidden.balances, run.observed.snapshots, strict=True
                    )
                )
            )
        assert counts[1] < counts[0] / 2
        assert wrong[1] > wrong[0]


# --- It stays a world that adds up ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
@pytest.mark.parametrize("index", [0, 1])
def test_stock_and_money_add_up(index: int, options: WorldOptions) -> None:
    result = lived(index, options)
    assert reconcile(result.observed, result.hidden) == ()
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0}
    signs |= {"clearing": 1, "loan": 1, "owner": -1}
    cash: Counter[date] = Counter()
    for row in result.observed.postings:
        cash[row.day] += signs[row.kind] * row.cents
    source = world_store(SEED, index, MONDAY, 1, options).source
    bank = source["resolved"]["opening_cash_cents"]
    assert result.observed.cash
    for row in result.observed.cash:
        bank += cash[row.day]
        assert row.cash_cents == bank


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_twice_is_the_same_and_a_shorter_run_is_the_start_of_a_longer_one(
    options: WorldOptions,
) -> None:
    last = MONDAY + (SHORT - 1) * DAY
    for index in range(2):
        scenario = world_store(SEED, index, MONDAY, SHORT, options)
        one, two = (
            run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
            for _ in range(2)
        )
        assert one == two
        rows = [rows_of(run, f"store-{index}", last) for run in (one, lived(index, options))]
        # A run can only say who came back for a markdown while it lasted.
        for part in rows:
            part["waiting_shoppers"] = [
                replace(row, came_back_day=None) for row in part["waiting_shoppers"]
            ]
        assert rows[0] == rows[1]


# --- What is hidden ---


def test_nothing_of_it_is_in_an_observed_row_an_export_or_a_feature(tmp_path: Path) -> None:
    run_dir = make_dataset(Settings(SEED, 3, SHORT, MONDAY, ALL), "saved", tmp_path / "run")
    said = {"stock_counts", "found_empty", *(part.name for part in fields(StockCounts))}
    manifest = (run_dir / "manifest.json").read_text(encoding="utf-8")
    assert all(name in manifest for name in said - {"found_empty"})
    exported = export_run(run_dir, tmp_path / "export")
    files = [*(run_dir / "observed").iterdir(), *(p for p in exported.rglob("*") if p.is_file())]
    assert files
    for path in files:
        content = path.read_bytes()
        assert not any(name.encode() in content for name in said), path
        if path.suffix == ".parquet":
            assert not set(pl.read_parquet_schema(path)) & said, path
    assert not set(FEATURE_ALLOWLIST) & said


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_makes_the_same_files_twice(tmp_path: Path) -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--stock-counts"])
    assert on.settings.options == WorldOptions(stock_counts=True)
    assert on.run_id == f"{default_run_id(usual.settings)}-with-stock-counts"
    # --check-repeat makes the second one in a fresh Python.
    assert main([*SMALL_RUN, "--stock-counts", "--check-repeat", "--out", str(tmp_path)]) == 0
