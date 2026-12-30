"""The catalog: the list of products a store carries, as the store itself would know it."""

from dataclasses import replace

import pytest
from sim_fixture import DAY_ONE, DAY_TWO, SIZE_8, SIZE_9, at, two_size_store

from jambo_ml.simulate.core.interfaces import StoreScenario, VariantInfo
from jambo_ml.simulate.core.run import run_batch
from jambo_ml.simulate.observations.observed import CatalogRow


def boot(size: str, index: int, variant_id: str) -> VariantInfo:
    return VariantInfo(
        variant_id=variant_id,
        style_id="boot",
        color="black",
        size=size,
        size_index=index,
        supplier_id="supplier-1",
        launch_day=DAY_ONE,
        cost_cents=5000,
        list_price_cents=12000,
    )


def with_catalog() -> StoreScenario:
    return replace(two_size_store(), variants=(boot("9", 1, SIZE_9), boot("8", 0, SIZE_8)))


def test_a_scenario_with_a_catalog_writes_one_observed_row_per_variant_at_first_opening() -> None:
    result = run_batch(run_id="run-1", seed=1, scenarios=[with_catalog()], code_revision="test")
    assert result.observed.catalog == (
        CatalogRow(
            run_id="run-1",
            store_id="store-0",
            event_id="obs-000001",
            sequence=1,
            at=at(DAY_ONE, 10),
            available_at=at(DAY_ONE, 10),
            variant_id=SIZE_8,
            style_id="boot",
            color="black",
            size="8",
            size_index=0,
            supplier_id="supplier-1",
            launch_day=DAY_ONE,
            cost_cents=5000,
            list_price_cents=12000,
        ),
        replace(
            result.observed.catalog[0],
            event_id="obs-000002",
            sequence=2,
            variant_id=SIZE_9,
            size="9",
            size_index=1,
        ),
    )
    # The sales come after the catalog in the store's records.
    assert [sale.sequence for sale in result.observed.sales] == [3, 4]


def test_a_scenario_without_a_catalog_writes_no_catalog_rows() -> None:
    result = run_batch(run_id="run-1", seed=1, scenarios=[two_size_store()], code_revision="test")
    assert result.observed.catalog == ()
    assert result.observed.for_store("store-0").catalog == ()


def test_the_catalog_is_part_of_what_a_forecast_may_see_from_the_first_opening() -> None:
    observed = run_batch(
        run_id="run-1", seed=1, scenarios=[with_catalog()], code_revision="test"
    ).observed
    assert observed.visible_before(at(DAY_ONE, 10)).catalog == ()
    assert len(observed.visible_before(at(DAY_ONE, 10, 1)).catalog) == 2
    assert len(observed.for_store("store-0").catalog) == 2
    assert observed.for_store("store-9").catalog == ()


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda v: v[:1], "catalog"),
        (lambda v: (*v, boot("10", 2, "boot-black-10")), "catalog"),
        (lambda v: (v[0], replace(v[1], list_price_cents=9900)), "price"),
        (lambda v: (v[0], replace(v[1], launch_day=DAY_TWO)), "launch"),
        (lambda v: (v[0], replace(v[1], cost_cents=-1)), "cost"),
    ],
    ids=["a variant missing", "an extra variant", "another price", "another launch day", "cost"],
)
def test_a_catalog_that_disagrees_with_the_rest_of_the_scenario_is_refused(
    change: object, message: str
) -> None:
    scenario = with_catalog()
    broken = replace(scenario, variants=change(scenario.variants))
    with pytest.raises(ValueError, match=message):
        run_batch(run_id="run-1", seed=1, scenarios=[broken], code_revision="test")
