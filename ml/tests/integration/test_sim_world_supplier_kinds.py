"""How many boxes come on time, by kind of brand (ml/docs/world/SUPPLIER-KINDS.md).

The world has the rule (world/supplier_kinds.py) and tests of its own. These tests hold the runtime
to its part: the boxes of a run really come as the kinds say, everything else of a supplier stays,
nothing that a store can show says what kind a brand is, and with the setting off nothing moves.
"""

import json
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import asdict, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import rows_of

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.observed import ObservedOrder
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.cartons import CartonQuote
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.network import deliveries
from jambo_ml.simulate.world.supplier_habits import SupplierHabits, supplier_habits
from jambo_ml.simulate.world.supplier_kinds import SupplierKind, supplier_kind
from jambo_ml.simulate.world.supply import Fulfillment, Order

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
STORES, LONG, SHORT = (1, 3), 240, 60
CARTON_STORES = 0, 6, 10  # their owners take cartons

OFF = WorldOptions(supplier_habits=True, one_shipment=True, owner_habits=True, order_days=True)
ON = replace(OFF, supplier_kinds=True)
# Every setting that is wired. The audit's list can have this one in it one day, so it is switched
# off here and not left to the list.
ALL_BUT = replace(EVERYTHING, steady_start=True, season_orders=True, supplier_kinds=False)
ALL = replace(ALL_BUT, supplier_kinds=True)
BOTH, IDS = [ON, ALL], ["alone", "with everything"]
# Then only the supplier decides what comes of an order, and when.
NOBODY_ELSE = {"late_patience": False, "supplier_stock": False, "cartons": False}

type Boxes = list[tuple[date, int, int]]


def live(index: int, options: WorldOptions = ON, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=16)(live)


def kind_of(name: str) -> SupplierKind:
    return supplier_kind(SEED, name, supplier_habits(SEED, name))


def resolved(index: int, options: WorldOptions) -> dict[str, object]:
    return dict(world_store(SEED, index, MONDAY, 1, options).source["resolved"])


# --- Switched off, or with nothing to work on ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().supplier_kinds is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD


def test_switched_off_nobody_draws_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked what kind a brand is")

    monkeypatch.setattr(assembly_back_office, "supplier_kind", never)
    for options in (WorldOptions(), OFF, ALL_BUT):
        assert "supplier_kinds" not in resolved(3, options)
        live(3, options, 30)


def test_without_an_owner_nothing_is_ordered_and_it_changes_nothing() -> None:
    nobody = replace(OFF, buying=False)
    on = replace(nobody, supplier_kinds=True)
    assert rows_of(live(0, on, SHORT), "store-0") == rows_of(live(0, nobody, SHORT), "store-0")
    assert "supplier_kinds" not in resolved(0, on)


def test_it_is_refused_without_habits_and_without_boxes() -> None:
    says = "supplier_kinds is about .* It needs supplier_habits and one_shipment"
    for given in ({}, {"supplier_habits": True}, {"one_shipment": True}):
        with pytest.raises(ValueError, match=says):
            WorldOptions(supplier_kinds=True, **given)
    office = world_store(SEED, 1, MONDAY, 5, OFF).back_office
    for missing in ("supplier_habits", "one_shipment"):
        with pytest.raises(ValueError, match="kind of brand"):
            replace(office, supplier_kinds=True, **{missing: False})


# --- Written down ---


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_the_manifest_has_the_kind_of_each_supplier_and_nothing_else_moves(
    options: WorldOptions,
) -> None:
    kinds = set()
    for index in range(6):
        now, was = resolved(index, options), resolved(index, replace(options, supplier_kinds=False))
        said, habits = now.pop("supplier_kinds"), now.pop("supplier_habits")
        old = was.pop("supplier_habits")
        assert now == was
        assert json.loads(json.dumps(said)) == said
        assert said.keys() == habits.keys() == old.keys()
        for name, one in said.items():
            drawn = kind_of(name)
            kinds.add(drawn.kind)
            assert one == {"kind": drawn.kind, "short_boxes": drawn.short_boxes}
            assert habits[name] == old[name] | {
                key: value for key, value in asdict(drawn.habits).items() if key in changed(drawn)
            }
    if options is ALL:
        assert kinds == {"established", "small", "badly run"}


def changed(drawn: SupplierKind) -> set[str]:
    if drawn.kind == "badly run":
        return set()
    never_comes = {"cancel_probability", "trouble_cancel_probability"}
    return (
        never_comes
        | {"late_probability", "late_days", "trouble_probability"}
        | {"split_probability"}
    )


# --- The boxes that really come ---


def sent_by(row: ObservedOrder, habits: SupplierHabits, short_boxes: float | None) -> Boxes:
    """What the world's supplier with these habits does with one order of a run."""
    terms = Terms(row.unit_cost_cents, 1, 1, (row.promised_day - row.day).days)
    order = Order(row.order_id, row.variant_id, row.day, row.units, terms)
    events = deliveries(
        SEED, row.supplier_id, order, habits=habits, one_shipment=True, short_boxes=short_boxes
    )
    return [(event.due, event.received, event.cancelled) for event in events]


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_every_box_of_a_run_comes_as_the_kind_of_its_brand_says(options: WorldOptions) -> None:
    """The boxes themselves, not what some object says of a supplier.

    A run in which the habits were changed too late goes on with the old ones and looks all right.
    """
    given = {name: False for name in NOBODY_ELSE if options is ALL}
    result = lived(3, replace(options, **given))
    plans: dict[str, Boxes] = defaultdict(list)
    for plan in result.hidden.delivery_plans:
        plans[plan.order_id].append((plan.arrives_day, plan.units_to_receive, plan.units_to_cancel))
    another = 0
    for row in result.observed.purchase_orders:
        kind = kind_of(row.supplier_id)
        assert plans[row.order_id] == sent_by(row, kind.habits, kind.short_boxes), row
        another += plans[row.order_id] != sent_by(row, supplier_habits(SEED, row.supplier_id), None)
    assert another > 0.2 * len(result.observed.purchase_orders) > 20
    # And the store gets its boxes on those days.
    got = [row for row in result.observed.receipts if row.received_units]
    assert len(got) > 40
    assert all(row.day in {day for day, *_ in plans[row.order_id]} for row in got)


def test_more_is_there_by_the_promised_day() -> None:
    """The direction only, over the brands of two whole runs. It is no number to tune to."""

    def by_brand(options: WorldOptions) -> Mapping[str, tuple[int, int]]:
        found: dict[str, list[int]] = defaultdict(lambda: [0, 0])
        for index in STORES:
            observed = lived(index, options).observed
            assert reconcile(observed, lived(index, options).hidden) == ()
            last = max(row.day for row in observed.store_days)
            due = {r.order_id: r for r in observed.purchase_orders if r.promised_day <= last}
            for row in due.values():
                found[row.supplier_id][0] += row.units
            for row in observed.receipts:
                if row.order_id in due and row.day <= due[row.order_id].promised_day:
                    found[due[row.order_id].supplier_id][1] += row.received_units
        return {name: (units, there) for name, (units, there) in found.items()}

    def share(counts: Sequence[tuple[int, int]]) -> float:
        return sum(there for _, there in counts) / sum(units for units, _ in counts)

    off, on = by_brand(ALL_BUT), by_brand(ALL)
    assert share(list(on.values())) > share(list(off.values()))
    good = [name for name in on.keys() & off.keys() if kind_of(name).kind == "established"]
    assert len(good) > 2
    assert share([on[name] for name in good]) > share([off[name] for name in good])


def test_the_first_boxes_of_good_brands_are_late_far_less_often() -> None:
    """Whether a box is short has no say in this, so it goes by the days alone."""

    def late(options: WorldOptions) -> float:
        boxes: dict[tuple[str, str, date], bool] = {}
        for index in STORES:
            observed = lived(index, options).observed
            orders = {row.order_id: row for row in observed.purchase_orders}
            for row in sorted(observed.receipts, key=lambda row: row.day):
                order = orders[row.order_id]
                if row.received_units and kind_of(order.supplier_id).kind == "established":
                    # Promised for a day without a box, and there on the next one.
                    grace = max(0, order.promised_day.weekday() - 4) and (
                        7 - order.promised_day.weekday()
                    )
                    box = order.store_id, order.supplier_id, order.day
                    boxes.setdefault(box, (row.day - order.promised_day).days > grace)
        assert len(boxes) > 100
        return sum(boxes.values()) / len(boxes)

    # Far fewer, and not a little: other orders alone move it by a point or two.
    assert late(ALL) < 0.7 * late(ALL_BUT)


def test_a_carton_is_a_box_by_itself(monkeypatch: pytest.MonkeyPatch) -> None:
    asked: list[tuple[str, SupplierHabits]] = []
    sends = assembly_back_office.carton_deliveries_by_habit

    def watched(
        seed: int, quote: CartonQuote, placed: date, *, habits: SupplierHabits, **more: bool
    ) -> tuple[tuple[str, Fulfillment], ...]:
        asked.append((quote.offer.supplier_id, habits))
        return sends(seed, quote, placed, habits=habits, **more)

    monkeypatch.setattr(assembly_back_office, "carton_deliveries_by_habit", watched)
    options = replace(ON, cartons=True, owner_habits=False, order_days=False)
    for index in CARTON_STORES:
        live(index, options, 91)
    assert asked
    assert all(habits == kind_of(name).carton_habits for name, habits in asked)
    assert any(kind_of(name).carton_habits != kind_of(name).habits for name, _ in asked)


# --- What is hidden ---


def test_nothing_that_a_store_can_show_says_what_kind_a_brand_is(tmp_path: Path) -> None:
    said = {"supplier_kind", "short_boxes", "badly run", "established", "late_probability"}
    schemas = []
    for number, options in enumerate((ALL, ALL_BUT)):
        where = tmp_path / str(number)
        run_dir = make_dataset(Settings(SEED, 2, SHORT, MONDAY, options), "saved", where)
        manifest = (run_dir / "manifest.json").read_text(encoding="utf-8")
        assert ('"short_boxes"' in manifest) is options.supplier_kinds
        exported = export_run(run_dir, tmp_path / f"export-{number}")
        files = [p for top in (run_dir / "observed", exported) for p in top.rglob("*")]
        files = [path for path in files if path.is_file()]
        for path in files:
            assert not any(word.encode() in path.read_bytes() for word in said), path
        tables = [path for path in files if path.suffix == ".parquet"]
        schemas.append({path.name: pl.read_parquet_schema(path) for path in tables})
    # The same tables and the same columns.
    assert schemas[0] == schemas[1] and schemas[0]
    assert not set(FEATURE_ALLOWLIST) & said


# --- The command ---


def test_the_command_takes_it_with_what_it_needs() -> None:
    small = ["--seed", "42", "--stores", "1", "--days", "7", "--first-day", "2026-01-05"]
    on = parse([*small, "--supplier-habits", "--one-shipment", "--supplier-kinds"])
    assert on.settings.options == WorldOptions(
        supplier_habits=True, one_shipment=True, supplier_kinds=True
    )
    assert on.run_id == default_run_id(on.settings) and "supplier-kinds" in on.run_id
