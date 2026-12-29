"""One generated world, lived through again by owners who buy by different rules.

A comparison of rules is only fair when the rest of the world stays the same: the same people
come in at the same moments and want the same things, and a supplier treats the same order the
same way. These tests hold the simulator to that.
"""

import json
from collections import defaultdict
from dataclasses import fields, replace
from datetime import date, timedelta
from functools import cache
from pathlib import Path
from typing import get_args, get_type_hints

import pytest
from test_sim_world_collections import PROPOSED
from test_sim_world_quarter import the_money_adds_up

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_buying_rules import BUYING_RULES
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.generate import default_run_id, main, parse
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_manifest
from jambo_ml.simulate.world.buying import Buyer, Line, Plan, plan
from jambo_ml.simulate.world.shopper import preferences

SEED = 42
MONDAY = date(2026, 1, 5)
QUARTER = 90
DAY = timedelta(days=1)
SIMPLE = ("last_month", "weeks_of_stock")
# With seed 42: stores 0, 3 and 5 are quiet and 2 is busy. Stores 3 and 5 are short of money.
STORES = (0, 2, 3, 5)
# Stores whose shoppers want more of what is cheaper.
PRICED = (2, 4, 7)

NORMAL = WorldOptions()
# The settings proposed for training, price_replay among them, and habits for everybody.
WITH_HABITS = replace(PROPOSED, owner_habits=True, supplier_habits=True)


@cache
def lived(index: int, options: WorldOptions, days: int = QUARTER) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def by(rule: str, index: int, options: WorldOptions = NORMAL) -> RunResult:
    return lived(index, replace(options, buying_rule=rule))


def orders_of(result: RunResult) -> list[tuple[str, int]]:
    return [(row.order_id, row.units) for row in result.observed.purchase_orders]


def visits_of(result: RunResult) -> list[tuple[date, int]]:
    return [(row.day, row.visits) for row in result.hidden.traffic]


# --- The world's owner stays who it was ---


def test_the_worlds_owner_is_the_usual_one() -> None:
    assert BUYING_RULES == ("owner", *SIMPLE)
    assert NORMAL.buying_rule == "owner"


def test_the_worlds_owner_is_asked_once_an_evening_about_every_line_and_obeyed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    normal = lived(3, NORMAL, 60)
    decided: list[Plan] = []

    def watched(
        seed: int, store_id: str, day: date, lines: list[Line], policy: Buyer, **cents: int
    ) -> Plan:
        assert len(lines) == len(normal.observed.catalog)
        decided.append(plan(seed, store_id, day, lines, policy, **cents))
        return decided[-1]

    def never(*_: object, **__: object) -> None:
        raise AssertionError("a simple rule was asked")

    monkeypatch.setattr(assembly_back_office, "plan", watched)
    monkeypatch.setattr(assembly_back_office, "refills", never)
    again = run_batch(
        run_id="run-1",
        seed=SEED,
        scenarios=[world_store(SEED, 3, MONDAY, 60)],
        code_revision="test",
    )
    assert again == normal
    assert len(decided) == 60
    assert orders_of(again) == [(o.order_id, o.units) for p in decided for o in p.orders]
    assert [row.variant_id for row in again.hidden.deferred_orders] == [
        variant for p in decided for variant in p.deferred
    ]


@pytest.mark.parametrize("rule", ["", "Owner", "last month"])
def test_an_unknown_rule_is_refused_in_plain_words(rule: str) -> None:
    with pytest.raises(ValueError, match="no buying rule called"):
        WorldOptions(buying_rule=rule)


# --- The same world under another rule ---


@pytest.mark.parametrize(
    "options",
    [NORMAL, replace(NORMAL, owner_habits=True, supplier_habits=True), WITH_HABITS],
    ids=["usual", "habits", "proposed and habits"],
)
@pytest.mark.parametrize("index", STORES)
def test_the_same_people_ask_for_the_same_things_whatever_rule_buys(
    index: int, options: WorldOptions
) -> None:
    # Without offers, so nothing the owner does can change what anybody wants.
    def asked(result: RunResult) -> list[tuple[object, ...]]:
        return [
            (o.event_id, o.at, o.first_choice, o.alternatives, o.return_after_days)
            for o in result.hidden.outcomes
        ]

    no_offers = replace(options, markdowns=False, campaigns=False)
    results = {rule: by(rule, index, no_offers) for rule in BUYING_RULES}
    owner = results["owner"]
    assert len(asked(owner)) > 100
    for rule in SIMPLE:
        assert visits_of(results[rule]) == visits_of(owner)
        assert asked(results[rule]) == asked(owner)
    # They are also the people who come to owners and suppliers without habits of their own.
    usual = by("owner", index, replace(no_offers, owner_habits=False, supplier_habits=False))
    assert (visits_of(usual), asked(usual)) == (visits_of(owner), asked(owner))
    # The rules really are different: no two of them order the same, or serve everyone the same.
    kinds = list(results.values())
    for number, one in enumerate(kinds):
        for other in kinds[number + 1 :]:
            assert orders_of(one) != orders_of(other) != []
            assert [o.fulfilled_variant for o in one.hidden.outcomes] != [
                o.fulfilled_variant for o in other.hidden.outcomes
            ]


@pytest.mark.parametrize("index", PRICED)
def test_with_offers_the_same_people_still_come_at_the_same_moments(index: int) -> None:
    results = [by(rule, index) for rule in BUYING_RULES]
    changes = [
        {(row.day, row.variant_id, row.price_cents) for row in result.observed.price_changes}
        for result in results
    ]
    assert changes[0] != changes[1] or changes[0] != changes[2]
    owner = {o.event_id: o.at for o in results[0].hidden.outcomes}
    for result in results[1:]:
        assert visits_of(result) == visits_of(results[0])
        came = {o.event_id: o.at for o in result.hidden.outcomes}
        both = came.keys() & owner.keys()
        assert len(both) > 100
        assert all(came[visit] == owner[visit] for visit in both)


@pytest.mark.parametrize("index", PRICED)
def test_a_lower_price_never_loses_a_buyer(index: int) -> None:
    """Every visitor has one hidden draw for whether they buy, and it is the same at any price.

    So has the size they need and whether they plan to return. Which item they choose is another
    matter: a discount on one item can move a visitor from one full-price item to another.
    """
    scenario = world_store(SEED, index, MONDAY, QUARTER)
    assert preferences(SEED, scenario.store).markdown_response > 0
    size = {row.variant_id: row.size for row in scenario.variants}
    # Something different is on offer each time: a third of the items, by their place in the list.
    items = sorted(size)
    gained = 0
    for offset in range(0, 56, 7):
        (day,) = business_days(scenario.store, MONDAY + offset * DAY, 1)
        cut = dict.fromkeys(items[offset % 3 :: 3], 2500)
        full = {r.request_id: r for r in scenario.demand.requests_for(day, {}).requests}
        offer = {r.request_id: r for r in scenario.demand.requests_for(day, cut).requests}
        assert full.keys() <= offer.keys()
        for visit, request in full.items():
            same = offer[visit]
            assert same.at == request.at
            assert size[same.first_choice] == size[request.first_choice]
            assert same.return_after_days == request.return_after_days
        gained += len(offer) - len(full)
    assert gained > 0


def test_a_supplier_treats_the_same_order_the_same_way_whatever_rule_placed_it() -> None:
    compared = 0
    for index in STORES:
        plans: dict[str, dict[tuple[str, int], list[tuple[object, ...]]]] = {}
        for rule in BUYING_RULES:
            result = by(rule, index)
            sent = defaultdict(list)
            for row in result.hidden.delivery_plans:
                sent[row.order_id].append(
                    (row.delivery_id, row.arrives_day, row.units_to_receive, row.units_to_cancel)
                )
            plans[rule] = {(name, units): sent[name] for name, units in orders_of(result)}
        for rule in SIMPLE:
            shared = plans["owner"].keys() & plans[rule].keys()
            assert all(plans["owner"][order] == plans[rule][order] != [] for order in shared)
            compared += len(shared)
    assert compared > 20


# --- What a simple rule leaves to the world's owner ---


@pytest.mark.parametrize("rule", SIMPLE)
def test_first_buys_counts_and_markdowns_stay_the_worlds(
    monkeypatch: pytest.MonkeyPatch, rule: str
) -> None:
    evenings = defaultdict(list)

    def watched(
        seed: int, store_id: str, day: date, lines: list[Line], policy: Buyer, **cents: int
    ) -> Plan:
        decided = plan(seed, store_id, day, lines, policy, **cents)
        evenings[day].append((lines, cents, decided))
        return decided

    monkeypatch.setattr(assembly_back_office, "plan", watched)
    result = run_batch(
        run_id="run-1",
        seed=SEED,
        scenarios=[world_store(SEED, 3, MONDAY, QUARTER, replace(NORMAL, buying_rule=rule))],
        code_revision="test",
    )
    placed = defaultdict(dict)
    for row in result.observed.purchase_orders:
        assert row.variant_id not in placed[row.day], "two orders for one item in one evening"
        placed[row.day][row.variant_id] = row
    put_off = defaultdict(list)
    for row in result.hidden.deferred_orders:
        put_off[row.day].append(row.variant_id)

    first_buys = refilled = 0
    for day, ((everything, _, owner), (waiting, _, launches)) in evenings.items():
        assert len(everything) == len(result.observed.catalog)
        assert [item for item in everything if item in waiting] == waiting
        assert all(item.announced_launch and not item.launch_ordered for item in waiting)
        names = {item.visible.variant_id for item in waiting}
        bought = {order.variant_id: order.units for order in launches.orders}
        assert {v: row.units for v, row in placed[day].items() if v in names} == bought
        # The first buys are chosen from what the refills left of the owner's free money, to
        # the cent. So a rule never spends more in an evening than the owner may.
        cost = sum(r.units * r.unit_cost_cents for v, r in placed[day].items() if v not in names)
        assert launches.available_cents == owner.available_cents - cost
        spent = sum(row.units * row.unit_cost_cents for row in placed[day].values())
        assert spent <= owner.available_cents
        assert [variant for variant in put_off[day] if variant in names] == list(launches.deferred)
        first_buys += len(bought)
        refilled += len(placed[day]) - len(bought)
    assert first_buys > 5 and refilled > 5
    # Counts are made the morning after the world's owner asks for them, some after a rest.
    asked = {(day + DAY, v) for day, (first, _) in evenings.items() for v in first[2].recounts}
    counted = {(row.day, row.variant_id) for row in result.observed.adjustments}
    assert counted and counted <= asked


@pytest.mark.parametrize("index", STORES)
def test_last_month_refills_only_when_four_weeks_are_over(index: int) -> None:
    result = by("last_month", index)
    launch = {row.variant_id: row.launch_day for row in result.observed.catalog}
    refilled = {
        (row.day - MONDAY).days + 1
        for row in result.observed.purchase_orders
        if launch[row.variant_id] <= MONDAY
    }
    assert refilled and refilled <= {28, 56, 84}


# --- Everything still adds up ---


@pytest.mark.parametrize("rule", BUYING_RULES)
@pytest.mark.parametrize("index", [2, 13])
def test_the_stock_and_the_money_add_up_under_every_rule(rule: str, index: int) -> None:
    result = by(rule, index)
    assert reconcile(result.observed, result.hidden) == ()
    the_money_adds_up(result, f"store-{index}")


@pytest.mark.parametrize("rule", SIMPLE)
def test_a_store_that_is_short_of_money_never_spends_what_it_does_not_have(rule: str) -> None:
    result = by(rule, 5)
    assert reconcile(result.observed, result.hidden) == ()
    assert min(row.cash_cents for row in result.observed.cash) >= 0


@pytest.mark.parametrize("rule", SIMPLE)
def test_a_rule_adds_nothing_to_what_the_store_can_see(rule: str) -> None:
    owner, simple = by("owner", 2).observed, by(rule, 2).observed
    assert owner.catalog == simple.catalog
    kinds = get_type_hints(type(owner))
    for table in fields(owner):
        rows = [row for log in (owner, simple) for row in getattr(log, table.name)]
        # By the kind of row and not by a row, since a table that came with a setting can be empty.
        assert not any("rule" in column.name for column in fields(get_args(kinds[table.name])[0]))
        values = {value for row in rows for value in vars(row).values() if isinstance(value, str)}
        assert not values & set(BUYING_RULES)


# --- The command ---

SMALL = ["--seed", "42", "--stores", "2", "--days", "30", "--first-day", "2026-01-05"]


def test_the_command_takes_a_rule_and_names_the_run_after_it() -> None:
    usual = parse(SMALL).settings
    assert usual.options.buying_rule == "owner"
    assert parse([*SMALL, "--buying-rule", "owner"]).run_id == default_run_id(usual)
    for rule in SIMPLE:
        arguments = parse([*SMALL, "--buying-rule", rule])
        assert arguments.settings.options == replace(usual.options, buying_rule=rule)
        assert arguments.run_id == f"{default_run_id(usual)}-buying-{rule.replace('_', '-')}"


def test_the_command_refuses_a_rule_it_does_not_know(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        parse([*SMALL, "--buying-rule", "magic"])
    assert "weeks_of_stock" in capsys.readouterr().err


@pytest.mark.parametrize("rule", SIMPLE)
def test_a_rule_makes_the_same_run_twice_and_the_report_says_which_it_was(
    tmp_path: Path, rule: str
) -> None:
    # --check-repeat makes the second one in a fresh Python.
    arguments = [*SMALL, "--buying-rule", rule, "--check-repeat", "--out", str(tmp_path)]
    assert main(arguments) == 0
    (run_dir,) = tmp_path.iterdir()
    report = json.loads((run_dir / "run_report.json").read_text(encoding="utf-8"))
    assert report["repeat"] == {"same": True, "tables_that_differ": []}
    assert report["settings"]["options"]["buying_rule"] == rule
    text = (run_dir / "run_report.md").read_text(encoding="utf-8")
    assert f"buying rule: {rule}" in text
    # And nobody has to know what None means.
    assert "None" not in text.split("## What it cost")[0]
    assert "styles: as many as fit how busy each store is" in text
    for settings in read_manifest(run_dir)["scenario"]["stores"]:
        assert settings["source"]["options"]["buying_rule"] == rule
