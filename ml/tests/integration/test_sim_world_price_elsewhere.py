"""Shoppers who know what a shoe costs in other shops, in a run (world/goods.py)."""

from dataclasses import replace
from datetime import date, timedelta
from functools import lru_cache

import pytest

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.observations.hidden import HiddenLog
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world.choice import prepare_kinds

MONDAY = date(2026, 1, 5)
DAYS = 60
WITHOUT = replace(EVERYTHING, goods=True, tag_price=True)
WITH = replace(WITHOUT, price_elsewhere=True)


@lru_cache(maxsize=8)
def ran(known: bool) -> tuple[StoreScenario, ObservedLog, HiddenLog]:
    options = WITH if known else WITHOUT
    scenario = world_store(42, 2, MONDAY, DAYS, options)
    ((observed, hidden),) = run_stores(run_id="elsewhere", scenarios=[scenario])
    return scenario, observed, hidden


def test_it_needs_shoppers_who_mind_the_price() -> None:
    with pytest.raises(ValueError, match="tag_price"):
        WorldOptions(price_elsewhere=True)


def test_every_style_has_a_hidden_price_elsewhere_and_only_with_the_setting() -> None:
    (shop, _, _), (usual, _, _) = ran(True), ran(False)
    known = shop.source["resolved"]["goods"]["elsewhere"]
    assert set(known) == {row.style_id for row in shop.demand.rows}
    assert all(cents > 0 for cents in known.values())
    assert "elsewhere" not in usual.source["resolved"]["goods"]


def test_the_menu_of_a_day_hears_where_the_line_is(monkeypatch: pytest.MonkeyPatch) -> None:
    heard = []

    def menu(*args: object, **given: object) -> object:
        heard.append(given["at_usual"])
        return prepare_kinds(*args, **given)

    monkeypatch.setattr(assembly, "prepare_kinds", menu)
    for known in (True, False):
        demand = ran(known)[0].demand
        demand._prepare(MONDAY + timedelta(days=1), {})
        assert heard.pop() == demand.goods.at_usual
        assert (demand.goods.at_usual is not None) == known


def test_a_run_with_it_adds_up() -> None:
    _, observed, hidden = ran(True)
    assert observed.sales
    assert not reconcile(observed, hidden)
