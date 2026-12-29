"""A pair that is rung up as another size or colour of the shoe (ml/docs/world/WRONG-RINGS.md).

The world has the rule (world/wrong_rings.py). These tests hold the runtime to its part: every store
gets a share of its own, the books have what was rung up and the shelf what was bought, a hidden
table says for which sales, the stock and the money still add up, nothing that a store can show says
which sales they are, and with the setting off nothing moves. What happens to one sale is tested by
hand in tests/core/test_sim_wrong_rings.py, and the check of the stock in test_sim_reconcile.py.
"""

import json
import re
from collections import Counter
from dataclasses import astuple, fields, replace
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
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import EXCHANGE, WrongRing
from jambo_ml.simulate.observations.observed import ObservedSale
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, read_observed, run_fingerprint
from jambo_ml.simulate.world.exchanges import asks_instead, exchanges
from jambo_ml.simulate.world.next_size import sizes_beside
from jambo_ml.simulate.world.wrong_rings import all_alike, rung_up_as, wrong_share

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
LONG, SHORT = 120, 60

OFF = WorldOptions(store_operation_rules=True, exchanges=True)
ON = replace(OFF, wrong_rings=True)
# Every setting that is wired. The audit's list can have this one in it one day, so it is switched
# off here and not left to the list. With the shop limits a store can be drawn again and has
# another number then, and these tests ask for stores by their number.
# wrong_boxes uses the same table of what looks alike, and is tested in its own file.
# Nor runs_small: who asks for another size goes by the rule of exchanges alone here.
ALL_BUT = replace(
    EVERYTHING,
    wrong_rings=False,
    wrong_boxes=False,
    runs_small=False,
    smallest_shop=False,
    largest_shop=False,
)
ALL = replace(ALL_BUT, wrong_rings=True)
BOTH, IDS = [ON, ALL], ["alone", "with everything"]


def live(index: int, options: WorldOptions = ON, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=32)(live)


def sale_of(result: RunResult) -> dict[str, ObservedSale]:
    return {row.event_id: row for row in result.observed.sales}


# --- Switched off, or in a store that is never wrong ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().wrong_rings is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD
    assert not list(small.rglob("*wrong_rings*"))


def test_switched_off_nobody_draws_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked what the till is told")

    for name in ("wrong_share", "all_alike", "rung_up_as"):
        monkeypatch.setattr(assembly, name, never)
    for options in (WorldOptions(), OFF, ALL_BUT):
        scenario = world_store(SEED, 0, MONDAY, 1, options)
        assert scenario.till is None
        assert "wrong_rings" not in scenario.source["resolved"]
        assert live(0, options, 30).hidden.wrong_rings == ()


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_a_store_that_scans_every_tag_lives_the_days_it_did_without_it(
    options: WorldOptions,
) -> None:
    assert wrong_share(SEED, "store-2") == 0
    on, off = (live(2, one, SHORT) for one in (options, replace(options, wrong_rings=False)))
    assert rows_of(on, "store-2") == rows_of(off, "store-2")


# --- Written down ---


@pytest.mark.parametrize("options", [OFF, ALL_BUT], ids=IDS)
def test_the_manifest_has_the_share_of_each_store_and_nothing_else_moves(
    options: WorldOptions,
) -> None:
    shares = []
    for index in range(20):
        off = world_store(SEED, index, MONDAY, 1, options)
        on = world_store(SEED, index, MONDAY, 1, replace(options, wrong_rings=True))
        shares.append(wrong_share(SEED, on.store.store_id))
        assert on.source["resolved"] == off.source["resolved"] | {"wrong_rings": shares[-1]}
        assert on.source.get("interim") == off.source.get("interim")
    assert min(shares) == 0 < max(shares) <= 0.04
    json.dumps(on.source["resolved"])


# --- What the till was told ---


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_the_world_says_which_sale_is_rung_up_as_what(options: WorldOptions) -> None:
    seen: Counter[str] = Counter()
    for index in (0, 1):
        result, scenario = lived(index, options), world_store(SEED, index, MONDAY, LONG, options)
        name, sales = scenario.store.store_id, sale_of(result)
        share, alike = wrong_share(SEED, name), all_alike(scenario.demand.rows)
        late = {row.observed_event_id: row for row in result.hidden.late_entries}
        said = {}
        for row in result.hidden.outcomes:
            if row.sale_event_id is None:
                continue
            sale, bought = sales[row.sale_event_id], row.fulfilled_variant
            assert sale.variant_id == rung_up_as(share, SEED, name, row.event_id, bought, alike)
            assert sale.at == row.at
            if sale.event_id in late:
                assert late[sale.event_id].variant_id == bought
            if sale.variant_id != bought:
                said[sale.event_id] = (row.event_id, row.at, bought, sale.variant_id)
                seen["late"] += sale.event_id in late
                seen["in an exchange"] += row.event_id.endswith(EXCHANGE)
        rings = result.hidden.wrong_rings
        assert len(rings) == len(said)
        assert said == {
            row.observed_event_id: (row.event_id, row.at, row.bought, row.rung_up) for row in rings
        }
        shoe = {row.variant_id: (row.style_id, row.launch_day) for row in result.observed.catalog}
        assert all(shoe[row.bought] == shoe[row.rung_up] for row in rings)
        seen["wrong"] += len(rings)
        seen["sales"] += len(sales)
    # Also some that were rung up in an exchange, and some that were keyed in a day late.
    assert seen["in an exchange"] and (seen["late"] or options == ALL)
    assert 0.01 < seen["wrong"] / seen["sales"] < 0.05


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_who_pays_for_another_size_pays_its_price_of_that_day(options: WorldOptions) -> None:
    """The price that everybody else pays on that day for what was rung up."""
    compared = 0
    for index in (0, 1):
        result = lived(index, options)
        wrong = {row.observed_event_id for row in result.hidden.wrong_rings}
        others = {
            (row.day, row.variant_id): (row.paid_cents, row.discount_bps)
            for row in result.observed.sales
            if row.event_id not in wrong
        }
        for row in result.observed.sales:
            if row.event_id in wrong and (row.day, row.variant_id) in others:
                compared += 1
                assert (row.paid_cents, row.discount_bps) == others[row.day, row.variant_id]
    assert compared


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_what_comes_back_is_in_the_books_as_it_was_rung_up_and_the_shopper_knows_better(
    options: WorldOptions, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Half of all sales, or too few of them come back in so short a time.
    monkeypatch.setattr(assembly, "wrong_share", lambda *_: 0.5)
    result, scenario = live(0, options), world_store(SEED, 0, MONDAY, LONG, options)
    assert reconcile(result.observed, result.hidden) == ()
    sales, rows = sale_of(result), {row.event_id: row for row in result.hidden.outcomes}
    wrong = {row.observed_event_id: row for row in result.hidden.wrong_rings}
    why = {row.observed_event_id: row for row in result.hidden.return_reasons}
    rule, beside = exchanges(SEED, scenario.store), sizes_beside(scenario.demand.rows)
    came_back = 0
    for back in result.observed.returns:
        sale, reason = sales[back.sale_id], why[back.event_id]
        assert (back.variant_id, back.refund_cents) == (sale.variant_id, sale.paid_cents)
        bought = rows[reason.request_id].fulfilled_variant
        assert reason.variant_id == bought
        came_back += back.sale_id in wrong
        if back.restocked:
            came_for = rows[reason.request_id].first_choice
            wants = asks_instead(
                SEED, scenario.store.store_id, rule, reason.request_id, came_for, bought, beside
            )
            asked = rows.get(f"{reason.request_id}{EXCHANGE}")
            assert (None if asked is None else asked.first_choice) == wants
    assert came_back > 5


# --- It stays a world that adds up ---


@pytest.mark.parametrize("options", BOTH, ids=IDS)
@pytest.mark.parametrize("index", [0, 1])
def test_stock_and_money_add_up(index: int, options: WorldOptions) -> None:
    result = lived(index, options)
    assert result.hidden.wrong_rings
    assert reconcile(result.observed, result.hidden) == ()
    # And the check does look: with one of the hidden rows missing it does not add up.
    fewer = replace(result.hidden, wrong_rings=result.hidden.wrong_rings[1:])
    gone = result.hidden.wrong_rings[0]
    problems = reconcile(result.observed, fewer)
    assert {row.variant_id for row in problems} == {gone.bought, gone.rung_up}
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0}
    signs |= {"clearing": 1, "loan": 1, "owner": -1}
    cash: Counter[date] = Counter()
    for row in result.observed.postings:
        cash[row.day] += signs[row.kind] * row.cents
    bank = world_store(SEED, index, MONDAY, 1, options).source["resolved"]["opening_cash_cents"]
    assert result.observed.cash
    for row in result.observed.cash:
        bank += cash[row.day]
        assert row.cash_cents == bank


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_twice_is_the_same_and_a_shorter_run_is_the_start_of_a_longer_one(
    options: WorldOptions,
) -> None:
    last = MONDAY + (SHORT - 1) * DAY
    for index in range(2):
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


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_no_observed_row_tells_which_sale_was_rung_up_wrong(options: WorldOptions) -> None:
    for index in (0, 1):
        result = lived(index, options)
        wrong = {row.observed_event_id: row for row in result.hidden.wrong_rings}
        requests = {row.event_id for row in result.hidden.wrong_rings}
        assert wrong
        about: Counter[str] = Counter()
        for table in fields(result.observed):
            for row in getattr(result.observed, table.name):
                values = {value for value in astuple(row) if isinstance(value, str)}
                assert not values & requests, table.name
                # Every row that names such a sale, in any column: the sale, its return, the money.
                for sale_id in values & wrong.keys():
                    about[table.name] += 1
                    # The whole name of the variant. A size 1 is not a part of a size 10.
                    bought = re.compile(re.escape(wrong[sale_id].bought) + r"(?![\w.])")
                    assert not any(map(bought.search, values)), table.name
        assert about["sales"] == len(wrong) and about["postings"] >= len(wrong)
        # Its number is the next one in the store's records, like that of any other sale.
        numbers = [row.event_id for row in result.observed.sales]
        assert len(set(numbers)) == len(numbers)
        assert {len(name) for name in wrong} <= {len(name) for name in numbers}


def test_the_observed_tables_and_an_export_have_the_columns_they_had(tmp_path: Path) -> None:
    said = {"wrong_rings", "wrong_ring", *(part.name for part in fields(WrongRing))}
    said -= {part.name for part in fields(ObservedSale)} | {"observed_event_id"}
    assert said == {"wrong_rings", "wrong_ring", "bought", "rung_up"}
    columns = []
    for number, (name, options) in enumerate((("with", ALL), ("without", ALL_BUT))):
        run_dir = make_dataset(Settings(SEED, 3, SHORT, MONDAY, options), name, tmp_path / name)
        exported = export_run(run_dir, tmp_path / f"export-{number}")
        files = [p for top in (run_dir / "observed", exported) for p in top.rglob("*")]
        files = [path for path in files if path.is_file()]
        for path in files:
            assert not any(word.encode() in path.read_bytes() for word in said), path
        columns.append(
            {path.name: pl.read_parquet_schema(path) for path in files if path.suffix == ".parquet"}
        )
        there = [path.name for path in run_dir.rglob("*wrong_rings*")]
        assert there == (["synthetic_hidden_wrong_rings.parquet"] if name == "with" else [])
    assert columns[0] == columns[1] and columns[0]
    assert not set(FEATURE_ALLOWLIST) & said


def test_the_table_survives_the_disk(tmp_path: Path) -> None:
    run_dir = make_dataset(Settings(SEED, 2, SHORT, MONDAY, ON), "saved", tmp_path)
    hidden = read_hidden(run_dir)
    lived_again = [live(index, ON, SHORT).hidden.wrong_rings for index in range(2)]
    rows = [replace(row, run_id="saved") for rows in lived_again for row in rows]
    assert list(hidden.wrong_rings) == rows and rows
    for index in range(2):
        name = f"store-{index}"
        assert reconcile(read_observed(run_dir).for_store(name), hidden.for_store(name)) == ()


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_makes_the_same_files_twice(tmp_path: Path) -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--wrong-rings"])
    assert on.settings.options == WorldOptions(wrong_rings=True)
    assert on.run_id == f"{default_run_id(usual.settings)}-with-wrong-rings"
    # --check-repeat makes the second one in a fresh Python.
    assert main([*SMALL_RUN, "--wrong-rings", "--check-repeat", "--out", str(tmp_path)]) == 0
