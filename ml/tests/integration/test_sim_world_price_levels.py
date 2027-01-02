"""price_levels in a whole shop (PRICE-LEVELS.md)."""

from dataclasses import replace
from datetime import date
from statistics import median

import pytest

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.world.price_levels import (
    CHEAP_PLACE,
    SELF_SERVICE,
    PriceLevel,
    price_level,
)

SEED, FIRST = 42, date(2026, 1, 5)
ON, OFF = replace(REBUILT, price_levels=True), replace(REBUILT, price_levels=False)


def test_it_is_off_and_says_what_it_needs() -> None:
    assert not WorldOptions().price_levels
    with pytest.raises(ValueError, match="price_levels is about"):
        WorldOptions(price_levels=True)


def test_the_tags_follow_the_level_that_the_manifest_names() -> None:
    for index in range(4):
        scenario = world_store(SEED, index, FIRST, 7, ON)
        level = price_level(SEED, scenario.store.store_id)
        assert scenario.source["resolved"]["price_levels"]["markup"] == level.markup
        rows = {row.style_id: row for row in scenario.variants}.values()
        middle = median(row.list_price_cents / row.cost_cents for row in rows)
        assert middle == pytest.approx(level.markup, rel=0.15)
        assert "price_levels" not in world_store(SEED, index, FIRST, 7, OFF).source["resolved"]


def lived_by(monkeypatch: pytest.MonkeyPatch, level: PriceLevel) -> tuple:
    monkeypatch.setattr(assembly, "price_level", lambda seed, store_id: level)
    # sound_shops cuts the costs of an older shop to what its goods can bear, whatever they were.
    scenario = world_store(SEED, 2, FIRST, 7, replace(ON, sound_shops=False))
    return scenario.back_office.fixed_costs, scenario.demand.goods


def test_a_shop_that_asks_little_has_the_rent_and_the_staff_for_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    plain, goods = lived_by(monkeypatch, PriceLevel("brands", 1.75))
    cheap, _ = lived_by(monkeypatch, PriceLevel("cheap place", 1.75, *CHEAP_PLACE))
    few, _ = lived_by(monkeypatch, PriceLevel("self-service", 1.75, *SELF_SERVICE))
    own, label = lived_by(monkeypatch, PriceLevel("own label", 1.75))
    assert cheap.rent_cents < 0.6 * plain.rent_cents
    assert cheap.wages_cents < 0.95 * plain.wages_cents
    assert few.wages_cents < 0.6 * plain.wages_cents
    assert cheap.rent_cents < few.rent_cents < plain.rent_cents
    assert (own.rent_cents, own.wages_cents) == (plain.rent_cents, plain.wages_cents)
    # At 1.75 the trade asks more for the same brand, and nobody else has the shop's own label.
    assert median(label.elsewhere.values()) < 0.98 * median(goods.elsewhere.values())


def test_no_older_shop_rents_its_place_for_next_to_nothing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked = []
    real = assembly.real_rent

    def noted(*args: object, **more: object) -> object:
        asked.append((args[2], more["week_cents"], more["cheap_place"], real(*args, **more)))
        return asked[-1][-1]

    monkeypatch.setattr(assembly, "real_rent", noted)
    for level in (PriceLevel("cheap place", 1.6, *CHEAP_PLACE), PriceLevel("brands", 1.6)):
        monkeypatch.setattr(assembly, "price_level", lambda *_, level=level: level)
        for index in range(6):
            before = len(asked)
            costs = world_store(SEED, index, FIRST, 7, ON).back_office.fixed_costs
            # A new opening signed for what its owner hoped, and is not asked.
            assert [one[-1].rent_cents for one in asked[before:]] in ([], [costs.rent_cents])
    shares = {cheap: [] for cheap in (True, False)}
    for before, week_cents, cheap, after in asked:
        if before.rent_cents:
            shares[cheap].append(after.rent_cents * 12 / (week_cents * 365 / 7))
            assert after.rent_cents >= before.rent_cents
    assert min(shares[True]) > 0.019
    assert min(shares[False]) > 0.039
    assert median(shares[True]) < median(shares[False])
    # Without price_levels nothing is asked, and every run from before stays as it was.
    asked.clear()
    world_store(SEED, 2, FIRST, 7, OFF)
    assert not asked
