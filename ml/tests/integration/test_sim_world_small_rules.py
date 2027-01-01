"""Liked brands, picked-over shoes, brands that change, and shoes that are shown and not taken, in a
run (docs/world/THREE-SMALL-RULES.md and LINE-SHEETS.md)."""

from collections import defaultdict
from dataclasses import fields, replace
from datetime import date, timedelta
from functools import lru_cache
from statistics import mean

import pytest

from jambo_ml.simulate import assembly, assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.interfaces import StoreScenario, VariantInfo
from jambo_ml.simulate.core.run import run_batch
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world import brand_turns
from jambo_ml.simulate.world.brand_taste import BrandTaste
from jambo_ml.simulate.world.brand_turns import Turn
from jambo_ml.simulate.world.broken_runs import BrokenRuns
from jambo_ml.simulate.world.lifecycle import lifecycle
from jambo_ml.simulate.world.line_sheets import place_of
from jambo_ml.simulate.world.markdown_steps import shoe_of

SEED, MONDAY = 42, date(2026, 1, 5)
NAMES = "brand_turns", "brand_taste", "broken_runs", "line_sheets"
# keeps_up gives other shops new shoes, and these tests look at shops that have some without it.
BASE = replace(REBUILT, keeps_up=False)
ALL = replace(BASE, **dict.fromkeys(NAMES, True))
NONE = replace(BASE, **dict.fromkeys(NAMES, False))
WALL = WorldOptions(core_styles=True, on_the_wall=True, baskets=True)
BOXES = WorldOptions(
    supplier_habits=True, one_shipment=True, owner_habits=True, supplier_kinds=True, buying=True
)


def live(options: WorldOptions, index: int = 1, days: int = 60, **changes: object):  # noqa: ANN201
    scenario = world_store(SEED, index, MONDAY, days, options)
    if changes:
        scenario = replace(scenario, **changes)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def resolved(options: WorldOptions, index: int = 1) -> dict[str, object]:
    return dict(world_store(SEED, index, MONDAY, 1, options).source["resolved"])


# --- Off ---


def test_all_three_are_off_by_default_and_then_nobody_draws_them(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked for a rule that is off")

    for name in (
        "brand_taste",
        "maker_of",
        "broken_runs",
        "passed_over",
        "as_they_see_it",
        "line_sheets",
    ):
        monkeypatch.setattr(assembly, name, never)
    for name in ("as_it_is_now", "turns"):
        monkeypatch.setattr(assembly_back_office, name, never)
    for name in NAMES:
        assert getattr(WorldOptions(), name) is False
        assert name not in resolved(NONE)
    live(NONE, days=25)


@pytest.mark.parametrize(
    ("name", "given"),
    [
        ("brand_turns", {"supplier_habits": True, "one_shipment": True}),
        ("brand_taste", {}),
        ("broken_runs", {}),
        ("line_sheets", {"catalog_habits": True}),
    ],
)
def test_each_is_refused_without_what_it_is_about(name: str, given: dict) -> None:
    with pytest.raises(ValueError, match=f"{name} is about"):
        WorldOptions(**given, **{name: True})


def test_none_of_it_is_in_what_a_model_may_see() -> None:
    hidden = "brand_turns", "brand_taste", "broken_runs", "standing", "overlooked"
    assert not [name for name in FEATURE_ALLOWLIST if any(one in name for one in hidden)]


# --- Liked brands ---


def rows_of(options: WorldOptions, index: int = 1) -> tuple:
    return world_store(SEED, index, MONDAY, 30, options).variants


def test_only_the_name_on_the_box_moves() -> None:
    off, on = rows_of(NONE), rows_of(replace(NONE, brand_taste=True))
    assert len(off) == len(on)
    # With a brand come its price list and the day on which it shows its next season.
    theirs = "supplier_id", "new_prices", "announced_day"
    names = [f.name for f in fields(off[0]) if f.name not in theirs]
    assert all(getattr(a, n) == getattr(b, n) for a, b in zip(off, on, strict=True) for n in names)
    assert any(a.supplier_id != b.supplier_id for a, b in zip(off, on, strict=True))
    makers = defaultdict(set)
    for row in on:
        makers[row.style_id].add(row.supplier_id)
    assert all(len(found) == 1 for found in makers.values())


def test_a_longer_run_has_the_same_makers() -> None:
    options = replace(NONE, brand_taste=True)
    short = {row.variant_id: row.supplier_id for row in rows_of(options)}
    more = world_store(SEED, 1, MONDAY, 120, options).variants
    long = {row.variant_id: row.supplier_id for row in more}
    assert all(long[name] == maker for name, maker in short.items() if name in long)


def world_id(row: VariantInfo) -> str:
    return row.variant_id.split("/")[0]


def test_the_liked_brands_have_the_wanted_shoes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(assembly, "brand_taste", lambda seed: BrandTaste(0.6))
    good, bad = [], []
    for index in range(5):
        options = replace(NONE, brand_taste=True)
        said = resolved(options, index)["brand_taste"]
        assert said["part"] == 0.6
        for row in rows_of(options, index):
            appeal = lifecycle(SEED, world_id(row), row.style_id, row.color).appeal
            (good if said["standing"][row.supplier_id] > 0 else bad).append(appeal)
    assert mean(good) > 1.3 * mean(bad)


# --- Picked-over shoes ---


@lru_cache
def wall(still_seen: float | None):  # noqa: ANN201
    """A shop where a shoe is picked over once one size of it is missing."""
    scenario = world_store(SEED, 1, MONDAY, 60, WALL)
    rule = None if still_seen is None else BrokenRuns(1.0, still_seen)
    done = live(WALL, wall=replace(scenario.wall, broken=rule))
    return scenario, done.observed, done.hidden


def there_and_missed(still_seen: float | None) -> list:
    _, _, hidden = wall(still_seen)
    there = {(r.day, shoe_of(r.variant_id)) for r in hidden.balances if r.physical_units > 0}
    return [
        row
        for row in hidden.not_on_the_wall
        if (row.at.date() - timedelta(days=1), shoe_of(row.wanted)) in there
    ]


def test_a_shoe_with_holes_is_passed_over_though_it_is_there() -> None:
    few, some = len(there_and_missed(None)), len(there_and_missed(0.6))
    assert few < some < len(there_and_missed(0.0))


def test_with_everything_on_a_run_adds_up() -> None:
    done = live(ALL, index=3, days=90)
    assert reconcile(done.observed, done.hidden) == ()


def test_what_people_wanted_is_the_same_whatever_is_on_the_shelf() -> None:
    """Else a shoe with holes would look as if fewer had wanted it, and no two rules compare."""

    def wanted(still_seen: float | None) -> dict[str, str]:
        _, _, hidden = wall(still_seen)
        asked = {row.event_id: row.first_choice for row in hidden.outcomes}
        seen = asked | {row.event_id: row.wanted for row in hidden.not_on_the_wall}
        return {name: shoe for name, shoe in seen.items() if not name.endswith("/2")}

    assert wanted(None) == wanted(0.6) == wanted(0.0)


def test_who_finds_another_shoe_gets_one_that_is_there() -> None:
    instead = [row for row in there_and_missed(0.0) if row.asked_for is not None]
    assert instead and all(row.asked_for != row.wanted for row in instead)


def test_it_sells_less_when_nobody_finds_another_and_as_many_people_come() -> None:
    scenario = world_store(SEED, 1, MONDAY, 60, WALL)
    firm = replace(scenario.wall.rule, finds=0.0, by_name=0.0)

    def done(broken: BrokenRuns | None):  # noqa: ANN202
        return live(WALL, wall=replace(scenario.wall, rule=firm, broken=broken)).observed

    some, none = done(None), done(BrokenRuns(1.0, 0.0))
    assert sum(r.units for r in none.sales) < 0.9 * sum(r.units for r in some.sales)
    assert none.store_days == some.store_days


def test_where_it_makes_no_difference_nothing_moves() -> None:
    assert wall(1.0)[1].sales == wall(None)[1].sales
    assert wall(1.0)[2].not_on_the_wall == wall(None)[2].not_on_the_wall


def test_nobody_can_say_they_missed_a_shoe_they_never_thought_of() -> None:
    scenario = world_store(SEED, 1, MONDAY, 20, WALL)
    real = scenario.wall

    class Liar:
        def who_asks(self, day, demand, discount_bps, last_there):  # noqa: ANN001, ANN202
            said = real.who_asks(day, demand, discount_bps, last_there)
            return replace(said, overlooked={r.request_id: {"x"} for r in demand.requests})

    with pytest.raises(ValueError):
        live(WALL, days=20, wall=Liar())


# --- Brands that change ---


def boxes_of(options: WorldOptions) -> tuple[dict, dict]:
    """Every order of a run, and the day its last box came. None: it has not come."""
    done = live(options, index=3, days=150)
    came = {box.order_id: box.day for box in done.observed.receipts if box.received_units}
    return {order.order_id: order for order in done.observed.purchase_orders}, came


def test_from_the_day_of_the_turn_on_the_boxes_are_late(monkeypatch: pytest.MonkeyPatch) -> None:
    day = MONDAY + timedelta(days=60)
    turned = (Turn(day, 200.0),)
    monkeypatch.setattr(
        brand_turns, "turns", lambda seed, name, first, last: turned if last >= day else ()
    )
    (was, came), (now, comes) = boxes_of(BOXES), boxes_of(replace(BOXES, brand_turns=True))

    def before(orders: dict) -> dict:
        return {name: order for name, order in orders.items() if order.day < day}

    def late(orders: dict, boxes: dict) -> float:
        """Of what was ordered after the turn and promised within the run, what was not there."""
        due = [
            order
            for order in orders.values()
            if order.day >= day and order.promised_day < MONDAY + timedelta(days=150)
        ]
        assert len(due) > 30
        return mean(boxes.get(o.order_id, date.max) > o.promised_day for o in due)

    assert before(now) == before(was)
    assert {n: comes.get(n) for n in before(now)} == {n: came.get(n) for n in before(was)}
    assert late(now, comes) > 0.8 > late(was, came) + 0.3


def test_the_manifest_has_the_days_and_they_come_from_the_rule(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    day = MONDAY + timedelta(days=30)
    monkeypatch.setattr(
        assembly_back_office, "turns", lambda seed, name, first, last: (Turn(day, 3.0),)
    )
    said = resolved(replace(BOXES, brand_turns=True))
    assert said["brand_turns"].keys() == said["supplier_kinds"].keys()
    assert all(v == [{"day": "2026-02-04", "times": 3.0}] for v in said["brand_turns"].values())


# --- Shoes that are shown and not taken ---


@lru_cache
def picked(*instead: str):  # noqa: ANN201
    options = replace(NONE, line_sheets=True)
    scenario = world_store(SEED, 2, MONDAY, 120, options, instead=instead)
    return scenario, run_batch(
        run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test"
    )


def test_what_is_left_is_written_down_with_what_was_taken_for_it() -> None:
    scenario, done = picked()
    left = done.observed.passed_over
    mine = {row.style_id: row for row in done.observed.catalog}
    assert left and not {row.style_id for row in left} & mine.keys()
    for row in left:
        assert place_of(row.style_id) == place_of(row.instead_of)
        assert MONDAY <= row.day <= row.launch_day and row.at.date() == row.day
    # A shoe of a season to come is not told of before its brand shows it.
    assert len({row.day for row in left}) > 1
    assert reconcile(done.observed, done.hidden) == ()


def test_nobody_asks_for_what_was_left_and_nobody_orders_it() -> None:
    _, done = picked()
    left = {row.style_id for row in done.observed.passed_over}
    asked = {row.first_choice.split("/")[1] for row in done.hidden.outcomes}
    bought = {row.variant_id.split("/")[1] for row in done.observed.purchase_orders}
    assert not left & (asked | bought)


def test_another_run_takes_it_instead_and_only_that_moves() -> None:
    first, done = picked()
    other = done.observed.passed_over[0]
    second, _ = picked(other.style_id)
    place = place_of(other.style_id)

    def rest(scenario: StoreScenario) -> list[VariantInfo]:
        return [row for row in scenario.variants if place_of(row.style_id) != place]

    assert rest(first) == rest(second)
    assert {r.style_id for r in second.variants} - {r.style_id for r in first.variants} == {
        other.style_id
    }
    assert second.source["resolved"]["line_sheets"]["instead"] == [other.style_id]
    with pytest.raises(ValueError, match="take something else"):
        world_store(SEED, 2, MONDAY, 120, NONE, instead=(other.style_id,))
