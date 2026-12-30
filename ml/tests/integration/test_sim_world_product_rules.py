"""Stores whose products and offers follow rules of their own (ml/docs/world/MECHANISMS.md).

Without store_product_rules every store has the same mix of steady, fading, slowly growing and
seasonal styles, trends can reach all of them, and a deeper discount always pulls a bit more. With
it each store draws whether it has trends, which kind of style it has most of, and how its
shoppers react to a discount.
"""

import json
from collections import Counter
from dataclasses import asdict, replace
from datetime import date, timedelta
from functools import cache

import pytest
from test_sim_world_quarter import the_money_adds_up

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.interfaces import Request, StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.generate import default_run_id, parse
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world import markdown
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.choice import Offers, prepare
from jambo_ml.simulate.world.product import ProductRules, product_rules
from jambo_ml.simulate.world.shopper import preferences

SEED = 42
MONDAY = date(2026, 1, 5)
QUARTER = 90
DAY = timedelta(days=1)
# With seed 42: the shoppers of store 4 like a discount, and its own rule says they do not react
# to one. Store 7 has a rule against trends. Store 2 is busy and has discounts that pull less
# and less the deeper they are.
UNMOVED, TRENDLESS, BUSY = 4, 7, 2

COMMON = WorldOptions()
OWN = WorldOptions(store_product_rules=True)


def store(index: int, options: WorldOptions = OWN, days: int = 1) -> StoreScenario:
    return world_store(SEED, index, MONDAY, days, options)


@cache
def run_of(index: int, options: WorldOptions = OWN, days: int = QUARTER) -> RunResult:
    scenario = store(index, options, days)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def resolved(scenario: StoreScenario) -> dict[str, object]:
    return scenario.source["resolved"]


def requests(scenario: StoreScenario, offset: int, bps: int = 0) -> tuple[Request, ...]:
    """Who asks for what on one day, with this discount on a third of the items."""
    (day,) = business_days(scenario.store, MONDAY + offset * DAY, 1)
    cut = dict.fromkeys(sorted(row.variant_id for row in scenario.variants)[::3], bps)
    return scenario.demand.requests_for(day, cut if bps else {}).requests


def products_given(monkeypatch: pytest.MonkeyPatch, scenario: StoreScenario) -> object:
    """The product rules the shoppers' menu of this store is made with."""
    given = []

    def watched(*args: object, **settings: object) -> Offers:
        given.append(settings.get("products"))
        return prepare(*args, **settings)

    monkeypatch.setattr(assembly, "prepare", watched)
    assert requests(scenario, 0)
    (products,) = given
    return products


# --- Switched off ---


def test_switched_off_no_store_has_product_rules(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object) -> None:
        raise AssertionError("the stores' own rules were asked for")

    monkeypatch.setattr(markdown, "product_rules", never)
    assert COMMON.store_product_rules is False
    scenario = store(BUSY, COMMON)
    assert "product_rules" not in resolved(scenario)
    assert products_given(monkeypatch, scenario) is None


# --- Switched on ---


def test_the_shoppers_menu_is_made_with_the_stores_own_rules(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rules = product_rules(SEED, f"store-{BUSY}")
    assert isinstance(rules, ProductRules)
    assert products_given(monkeypatch, store(BUSY)) == rules


def test_the_stores_of_one_seed_get_different_rules_and_the_manifest_has_them() -> None:
    drawn = []
    for index in range(30):
        rules = resolved(store(index))["product_rules"]
        assert rules == json.loads(json.dumps(asdict(product_rules(SEED, f"store-{index}"))))
        drawn.append(rules)
    assert {rules["trends"] for rules in drawn} == {True, False}
    assert {rules["response"] for rules in drawn} == {"none", "linear", "saturating", "threshold"}
    assert len({tuple(rules["mix"]) for rules in drawn}) == 5


def test_the_manifest_of_a_run_has_them_too() -> None:
    (settings,) = run_of(BUSY).manifest.scenario["stores"]
    assert settings["source"]["options"]["store_product_rules"] is True
    rules = settings["source"]["resolved"]["product_rules"]
    assert json.loads(json.dumps(rules)) == rules


def test_they_change_what_people_ask_for_and_not_who_walks_in() -> None:
    usual, own = run_of(BUSY, COMMON).hidden, run_of(BUSY).hidden
    assert [(row.day, row.visits) for row in usual.traffic] == [
        (row.day, row.visits) for row in own.traffic
    ]
    assert [o.first_choice for o in usual.outcomes] != [o.first_choice for o in own.outcomes]


def test_a_store_whose_rule_is_no_response_has_shoppers_who_ignore_a_discount() -> None:
    assert preferences(SEED, business(SEED, UNMOVED)).markdown_response > 0
    assert resolved(store(UNMOVED))["product_rules"]["response"] == "none"
    assert requests(store(UNMOVED), 5, 4000) == requests(store(UNMOVED), 5) != ()
    assert requests(store(UNMOVED, COMMON), 5, 4000) != requests(store(UNMOVED, COMMON), 5)


def test_a_store_has_trends_only_when_the_run_and_its_own_rule_allow_them() -> None:
    no_trends = replace(OWN, trends=False)
    assert resolved(store(TRENDLESS))["product_rules"]["trends"] is False
    assert resolved(store(BUSY))["product_rules"]["trends"] is True
    # The manifest says what the store really got, whichever of the two took it away.
    assert resolved(store(TRENDLESS))["trends"] is False
    assert resolved(store(BUSY))["trends"] is True
    assert resolved(store(BUSY, no_trends))["trends"] is False

    differs: Counter[int] = Counter()
    for index in (TRENDLESS, BUSY):
        for offset in range(0, 26 * 14, 14):  # one day in each fortnight of a year
            on, off = (requests(store(index, options), offset) for options in (OWN, no_trends))
            differs[index] += on != off
    assert differs[TRENDLESS] == 0 < differs[BUSY]


# --- Everything still adds up ---


@pytest.mark.parametrize("options", [OWN, replace(OWN, price_replay=True)])
@pytest.mark.parametrize("index", [BUSY, UNMOVED])
def test_the_stock_and_the_money_add_up(index: int, options: WorldOptions) -> None:
    result = run_of(index, options)
    assert reconcile(result.observed, result.hidden) == ()
    the_money_adds_up(result, f"store-{index}")


def test_the_same_run_twice_is_the_same() -> None:
    again = run_batch(
        run_id="run-1", seed=SEED, scenarios=[store(BUSY, days=30)], code_revision="test"
    )
    assert again == run_of(BUSY, days=30)


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    small = ["--seed", "42", "--stores", "2", "--days", "7", "--first-day", "2026-01-05"]
    usual, on = parse(small), parse([*small, "--store-product-rules"])
    assert on.settings.options == OWN
    assert on.run_id == f"{default_run_id(usual.settings)}-with-store-product-rules"
