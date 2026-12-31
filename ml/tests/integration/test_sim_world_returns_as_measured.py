"""A shop's returns drawn from what was measured in shops, with returns_as_measured."""

from dataclasses import replace
from datetime import date

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.run import run_batch
from jambo_ml.simulate.rebuilt import REBUILT
from jambo_ml.simulate.world.returns_measured import (
    RETURNER_TIMES,
    RETURNS,
    measured_returns,
    returner_share,
)

SEED = 42
MONDAY = date(2026, 1, 5)
MEASURED = replace(EVERYTHING, returns_as_measured=True)


def test_it_is_off_by_default_and_on_in_the_rebuilt_world() -> None:
    assert WorldOptions().returns_as_measured is False
    assert EVERYTHING.returns_as_measured is False
    assert REBUILT.returns_as_measured is True
    assert (
        "returns_as_measured" not in world_store(SEED, 0, MONDAY, 30, EVERYTHING).source["resolved"]
    )


def test_every_shop_draws_inside_the_range_and_most_are_near_five_in_a_hundred() -> None:
    drawn = sorted(measured_returns(SEED, f"store-{n}") for n in range(400))
    assert drawn[0] >= RETURNS[0] and drawn[-1] <= RETURNS[1]
    assert 0.05 < drawn[200] < 0.07
    assert measured_returns(SEED, "store-0") == measured_returns(SEED, "store-0")
    assert returner_share(0.05, 0.6) == RETURNER_TIMES * 0.05
    assert returner_share(0.12, 0.3) == 0.3


def test_the_manifest_has_the_share_and_fewer_pairs_come_back() -> None:
    back = {}
    for name, options in (("drawn", EVERYTHING), ("measured", MEASURED)):
        returned = sold = 0
        for index in (0, 6):
            scenario = world_store(SEED, index, MONDAY, 75, options)
            if name == "measured":
                share = scenario.source["resolved"]["returns_as_measured"]
                assert share == measured_returns(SEED, scenario.store.store_id)
            result = run_batch(
                run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test"
            )
            returned += len(result.observed.returns)
            sold += len(result.observed.sales)
        back[name] = returned / sold
    # Both shops drew about 20 and 30 of 100 before (the audited run).
    assert back["measured"] < 0.5 * back["drawn"]
    assert back["measured"] < 0.2
