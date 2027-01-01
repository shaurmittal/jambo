"""Brands offer what they want to be rid of, and some owners take some of it."""

from dataclasses import replace
from datetime import date
from functools import cache
from pathlib import Path

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import run_batch, run_stores
from jambo_ml.simulate.observations.hidden import HiddenLog
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.storage.parquet import read_hidden, read_observed, write_run

FIRST = date(2026, 1, 5)
OFF = WorldOptions(buying=True, core_styles=True)
ON = replace(OFF, closeouts=True)
SHOPS = range(6)


@cache
def lived(on: bool) -> tuple[list[StoreScenario], list[tuple[ObservedLog, HiddenLog]]]:
    shops = [world_store(42, index, FIRST, 240, ON if on else OFF) for index in SHOPS]
    return shops, list(run_stores(run_id="closeouts", scenarios=shops))


def test_there_are_offers_and_not_everybody_takes_them() -> None:
    shops, lives = lived(True)
    offers = [row for observed, _ in lives for row in observed.supplier_offers]
    assert offers
    assert any(row.ordered for row in offers)
    assert any(row.ordered == 0 for row in offers)
    for shop, (observed, _) in zip(shops, lives, strict=True):
        if not shop.back_office.deals.takes_closeouts:
            assert not any(row.ordered for row in observed.supplier_offers)


def test_what_is_taken_is_ordered_at_the_price_of_the_offer() -> None:
    for observed, _ in lived(True)[1]:
        orders = {(row.day, row.variant_id): row for row in observed.purchase_orders}
        cost = {row.variant_id: row.cost_cents for row in observed.catalog}
        for row in observed.supplier_offers:
            assert 0 <= row.ordered <= row.units_left
            assert row.day <= row.until_day
            assert row.unit_cost_cents < cost[row.variant_id]
            if row.ordered:
                order = orders[row.day, row.variant_id]
                assert (order.units, order.unit_cost_cents) == (row.ordered, row.unit_cost_cents)


def test_an_owner_is_offered_a_thing_once() -> None:
    for observed, _ in lived(True)[1]:
        seen = [(row.offer_id, row.variant_id) for row in observed.supplier_offers]
        assert len(seen) == len(set(seen))


def test_without_it_there_is_no_offer() -> None:
    assert not any(observed.supplier_offers for observed, _ in lived(False)[1])


def test_a_run_with_offers_survives_the_disk(tmp_path: Path) -> None:
    shops = [world_store(42, 1, FIRST, 215, ON)]
    result = run_batch(run_id="closeouts", seed=42, scenarios=shops)
    assert result.observed.supplier_offers
    folder = write_run(result, tmp_path)
    assert (read_observed(folder), read_hidden(folder)) == (result.observed, result.hidden)
