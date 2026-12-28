import polars as pl
import pytest

from jambo_ml.simulate.realism.forms import acting_forms, count_forms, markdown
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.shopper import preferences


def resolved(**traffic: object) -> dict:
    return {
        "traffic_rules": {"weekly": True, "counts": "poisson", "annual": "none", "shape": 4.0}
        | traffic,
        "product_rules": {"mix": [1, 7, 1, 1], "response": "threshold", "threshold_bps": 2000},
        "operation_rules": {"returns": True, "shrinkage": False},
        "trends": True,
        "weekly_requests": 10.0,
    }


@pytest.mark.parametrize(
    ("weekly", "weight", "form"),
    [
        (True, 1.0, "like weekdays, drawn so"),
        (False, 1.0, "like weekdays, switched off"),
        (False, 2.0, "like weekdays, switched off"),
        (True, 2.0, "busier"),
        (True, 0.5, "quieter"),
    ],
)
def test_a_kept_weekend_factor_of_one_is_still_a_flat_week(
    weekly: bool, weight: float, form: str
) -> None:
    assert acting_forms(resolved(weekly=weekly), weight, 1.0)["weekends"] == form


def test_a_rule_that_cannot_act_is_not_counted_as_its_form() -> None:
    assert acting_forms(resolved(), 1.0, 0.0)["markdowns"] == "none, shoppers never react"
    assert acting_forms(resolved(), 1.0, 0.5)["markdowns"] == "from 20% off"


def test_the_shape_is_named_only_where_it_is_used() -> None:
    assert acting_forms(resolved(), 1.0, 1.0)["daily counts"] == "poisson"
    uneven = acting_forms(resolved(counts="gamma_poisson"), 1.0, 1.0)
    assert uneven["daily counts"] == "gamma_poisson, shape 4"


def a_run(stores: int) -> dict:
    made = []
    for index in range(stores):
        source = {
            "seed": 42,
            "index": index,
            "options": {"traffic_floor": True},
            "resolved": resolved() | {"weekly_requests": float(index + 1)},
        }
        made.append({"store_id": f"store-{index}", "source": source})
    return {"seed": 42, "scenario": {"stores": made}}


def test_stores_and_requests_are_counted_for_every_mechanism() -> None:
    table = count_forms(a_run(30))
    totals = table.group_by("mechanism").agg(pl.col("stores", "requests").sum())
    assert set(totals["stores"]) == {30}
    assert totals["requests"].to_list() == pytest.approx([1.0] * totals.height)
    flat = [i for i in range(30) if business(42, i, traffic_floor=True).weekend_weight == 1]
    row = table.filter(pl.col("form") == "like weekdays, drawn so").row(0, named=True)
    assert row["stores"] == len(flat) > 0
    assert row["requests"] == pytest.approx(sum(i + 1 for i in flat) / sum(range(1, 31)))
    still = [i for i in range(30) if not preferences(42, business(42, i)).markdown_response]
    row = table.filter(pl.col("form") == "none, shoppers never react").row(0, named=True)
    assert row["stores"] == len(still) > 0


def test_a_store_that_is_not_the_one_of_its_index_is_refused() -> None:
    run = a_run(2)
    run["scenario"]["stores"][0]["store_id"] = "store-1"
    with pytest.raises(ValueError, match="store of its index"):
        count_forms(run)


def test_a_form_that_a_run_does_not_have_is_shown_as_zero() -> None:
    one = pl.DataFrame({"mechanism": ["year"], "form": ["none"], "stores": [3], "requests": [1.0]})
    two = one.with_columns(form=pl.lit("additive"))
    assert "| year | additive | 0 | 3 (100%) |" in markdown({42: one, 7: two})
