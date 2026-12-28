"""How many stores have shoppers who react to a discount, with markdown_response_share."""

from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.assembly import WorldDemand, WorldOptions, world_store
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.generate import default_run_id, parse
from jambo_ml.simulate.realism.forms import count_forms
from jambo_ml.simulate.realism.gate import drawn_stores
from jambo_ml.simulate.world.markdown import markdown_profile

SEED = 42
MONDAY = date(2026, 1, 5)
RULES = WorldOptions(store_product_rules=True, store_traffic_rules=True, price_replay=True)
WORDS = ["--seed", "42", "--stores", "1", "--days", "7", "--first-day", "2026-01-05"]


def shoppers(index: int, options: WorldOptions) -> WorldDemand:
    demand = world_store(SEED, index, MONDAY, 30, options).demand
    assert isinstance(demand, WorldDemand)
    return demand


def reacts(demand: WorldDemand) -> bool:
    rules = demand.products
    return demand.policy.markdown_response > 0 and (rules is None or rules.response != "none")


@pytest.mark.parametrize("share", [None, 0, 0.5, 1])
def test_the_store_and_its_manifest_have_the_two_that_were_drawn_together(
    share: float | None,
) -> None:
    options = replace(RULES, markdown_response_share=share)
    for index in range(30):
        made = world_store(SEED, index, MONDAY, 30, options)
        policy, rules = markdown_profile(
            SEED, made.store, store_product_rules=True, markdown_response_share=share
        )
        assert (made.demand.policy, made.demand.products) == (policy, rules)
        assert made.source["resolved"]["product_rules"]["response"] == rules.response


def test_more_stores_react_with_a_higher_share_and_none_stops() -> None:
    sets = [
        {i for i in range(60) if reacts(shoppers(i, replace(RULES, markdown_response_share=s)))}
        for s in (0, 0.25, None, 0.6, 1)
    ]
    assert [len(sets[0]), len(sets[-1])] == [0, 60]
    assert all(fewer <= more for fewer, more in zip(sets, sets[1:], strict=False))
    assert len(sets[1]) < len(sets[2]) < len(sets[3])


def test_at_full_price_the_same_people_ask_for_the_same_things() -> None:
    changed = 0
    for index in range(6):
        usual = shoppers(index, RULES)
        all_react = shoppers(index, replace(RULES, markdown_response_share=1))
        on_offer = {row.variant_id: 3000 for row in usual.rows if row.style_id == "style-0"}
        for day in business_days(usual.store, MONDAY, 14):
            assert usual.requests_for(day, {}) == all_react.requests_for(day, {})
            changed += usual.requests_for(day, on_offer) != all_react.requests_for(day, on_offer)
    assert changed > 0


@pytest.mark.parametrize("share", [-0.1, 1.1, float("nan"), float("inf"), True, "0.5"])
def test_an_impossible_share_is_refused(share: object) -> None:
    with pytest.raises(ValueError, match="0 to 1"):
        WorldOptions(markdown_response_share=share)


def test_zero_is_not_the_same_as_leaving_it_out() -> None:
    left_out = parse(WORDS).settings
    zero = parse([*WORDS, "--markdown-response-share", "0"]).settings
    half = parse([*WORDS, "--markdown-response-share", "0.5"]).settings
    assert left_out.options.markdown_response_share is None
    assert zero.options.markdown_response_share == 0
    assert len({default_run_id(settings) for settings in (left_out, zero, half)}) == 3
    with pytest.raises(SystemExit):
        parse([*WORDS, "--markdown-response-share", "2"])


def test_the_reports_make_the_same_stores_again() -> None:
    """The gate and the count of forms, on stores with every habit and a share of their own."""
    options = replace(
        RULES,
        store_range=True,
        low_traffic_floor=True,
        store_operation_rules=True,
        flat_weekends_27=True,
        collections=True,
        catalog_habits=True,
        demand_habits=True,
        drawn_spells=True,
        owner_habits=True,
        supplier_habits=True,
        markdown_response_share=0,
    )
    stores = [
        {"store_id": made.store.store_id, "source": made.source}
        for made in (world_store(SEED, index, MONDAY, 30, options) for index in range(40))
    ]
    again = drawn_stores(stores)
    assert again is not None
    assert [one.requests for one in again] == pytest.approx(
        [store["source"]["resolved"]["weekly_requests"] for store in stores]
    )
    forms = count_forms({"seed": SEED, "scenario": {"stores": stores}})
    reactions = forms.filter(mechanism="markdowns")
    # With a share of 0 nobody reacts, and the count says why: a store that would have reacted has
    # shoppers who no longer do, and a store whose own rule already stopped it keeps that rule.
    by_rule = sum(
        made.demand.policy.markdown_response > 0
        for made in (world_store(SEED, index, MONDAY, 30, options) for index in range(40))
    )
    assert 0 < by_rule < 40
    assert dict(reactions.select("form", "stores").iter_rows()) == {
        "none, by the store's rule": by_rule,
        "none, shoppers never react": 40 - by_rule,
    }
