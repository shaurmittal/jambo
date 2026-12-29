"""Shoppers who want two things, with baskets (ml/docs/world/BASKETS.md).

The world says who wants what, and its own tests hold it to its words. What the runtime does with
two wishes is in tests/core/test_sim_demand.py. These tests are about whole generated stores: they
want as much as before, everything adds up, and no record of a store says more than a till would.
"""

import json
from collections import Counter
from collections.abc import Mapping
from dataclasses import asdict, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import rows_of
from test_sim_world_shopper_types import ALL as WITH_SHOPPER_TYPES

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.ceiling import expected_requests
from jambo_ml.simulate.audit.luck import knows_every_day
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, run_fingerprint, run_to_disk
from jambo_ml.simulate.truth import weekly_true_demand
from jambo_ml.simulate.world.baskets import baskets

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
RULES = ("owner", "last_month", "weeks_of_stock")
FILE = "synthetic_hidden_unspoken_wishes.parquet"

OFF = WorldOptions()
ON = WorldOptions(baskets=True)
ALL_BUT = replace(
    WITH_SHOPPER_TYPES,
    careful_refills=True,
    core_styles=True,
    owner_types=True,
    patient_shoppers=True,
)
ALL = replace(ALL_BUT, baskets=True)
LONG = 120


def share_of(index: int) -> float:
    return baskets(SEED, world_store(SEED, index, MONDAY, 1).store).second_wish


OFTEN = max(range(12), key=share_of)
# And the one of the shoe stores among them.
SHOES = max(
    (i for i in range(12) if world_store(SEED, i, MONDAY, 1).store.segment == "footwear"),
    key=share_of,
)


def source(index: int, options: WorldOptions = ON) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, 1, options).source


@lru_cache(maxsize=16)
def lived(index: int = OFTEN, options: WorldOptions = ALL, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


# --- Switched off, and written down ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.baskets is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    assert not (run_dir / "hidden" / FILE).exists()


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_manifest_has_what_the_store_drew_and_nothing_else_moves(options: WorldOptions) -> None:
    """The range, the money, the rent and what suppliers allow are those of the store without it."""
    for index in range(12):
        with_it = world_store(SEED, index, MONDAY, 1, options)
        without = world_store(SEED, index, MONDAY, 1, replace(options, baskets=False))
        says = with_it.source["resolved"]
        assert says["baskets"] == asdict(baskets(SEED, with_it.store))
        assert says == without.source["resolved"] | {"baskets": says["baskets"]}
        assert with_it.opening_units == without.opening_units
        for name in ("opening_cash", "expected_buying", "fixed_costs"):
            assert getattr(with_it.back_office, name) == getattr(without.back_office, name)
    json.dumps(says)


# --- What shoppers want ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_a_store_wants_as_many_units_from_fewer_people(options: WorldOptions) -> None:
    on, off = (
        world_store(SEED, OFTEN, MONDAY, 200, replace(options, baskets=given)).demand
        for given in (True, False)
    )
    counts = Counter()
    for day in business_days(world_store(SEED, OFTEN, MONDAY, 1).store, MONDAY, 200):
        with_it, without = on.requests_for(day, {}), off.requests_for(day, {})
        assert with_it.visits == without.visits
        before = {request.request_id: request for request in without.requests}
        for request in with_it.requests:
            first = replace(request, second=None, second_anyway=False)
            assert first == before[request.request_id]
            counts["two"] += request.second is not None
        counts["people"] += len(with_it.requests)
        counts["before"] += len(without.requests)
    assert counts["two"] / counts["people"] == pytest.approx(share_of(OFTEN), abs=0.03)
    assert counts["people"] < 0.9 * counts["before"]
    # One quiet store, so chance alone moves this by 2%. Over 16 stores it was 1.001.
    wanted = counts["people"] + counts["two"]
    assert wanted / counts["before"] == pytest.approx(1, abs=0.06)


# --- What happens to them ---


def test_every_second_wish_is_asked_or_unspoken_and_never_both() -> None:
    hidden = lived().hidden
    outcomes = {row.event_id: row for row in hidden.outcomes}
    seconds = {name for name in outcomes if name.endswith("/2")}
    unspoken = {row.event_id for row in hidden.unspoken_wishes}
    assert seconds and unspoken and not seconds & unspoken
    for name in unspoken:
        assert outcomes[name.removesuffix("/2")].fulfilled_variant is None
    alone = [n for n in seconds if outcomes[n.removesuffix("/2")].fulfilled_variant is None]
    assert alone  # some stand by themselves
    assert len(hidden.shopper_kinds) == len(outcomes)
    # The traffic is of people.
    assert sum(row.requests for row in hidden.traffic) == len(outcomes) - len(seconds)


def test_who_goes_home_to_wait_takes_both_wishes_along_and_comes_back_for_one() -> None:
    options = replace(WITH_SHOPPER_TYPES, baskets=True, patient_shoppers=True)
    hidden = lived(388, options).hidden  # a store where some wait, and some of them come back
    waited = {row.visit_id for row in hidden.waiting_shoppers}
    asked = {row.event_id for row in hidden.outcomes}
    assert any(name.endswith("/2") for name in asked)
    for name in waited:
        assert not {name, f"{name}/2"} & asked
    back = {name for name in asked if "/waited/" in name}
    assert len(back) == sum(row.came_back_day is not None for row in hidden.waiting_shoppers) > 0
    assert not any(name.endswith("/2") for name in back)
    spoken_of = waited | {row.event_id.removesuffix("/2") for row in hidden.unspoken_wishes}
    assert len(spoken_of) == len(waited) + len(hidden.unspoken_wishes)


@pytest.mark.parametrize("rule", RULES)
def test_stock_adds_up(rule: str) -> None:
    result = lived(options=replace(ALL, buying_rule=rule))
    assert reconcile(result.observed, result.hidden) == ()


def test_a_shorter_run_is_the_start_of_a_longer_one() -> None:
    short, long = lived(days=70), lived()
    name, last = f"store-{OFTEN}", MONDAY + 69 * DAY
    assert short.hidden.unspoken_wishes
    assert rows_of(short, name, last) == rows_of(long, name, last)


def test_two_buying_rules_meet_the_same_people() -> None:
    options = replace(ALL, lost_shoppers=False)
    ways = [replace(options, buying_rule=rule) for rule in RULES]
    made = [world_store(SEED, OFTEN, MONDAY, 60, way) for way in ways]
    for day in business_days(made[0].store, MONDAY, 60)[::10]:
        first, *others = (scenario.demand.requests_for(day, {}) for scenario in made)
        assert all(other == first for other in others)


# --- What a store sees ---


def test_two_sales_at_one_moment_are_one_receipt_and_nothing_else_is() -> None:
    result = lived()
    buyer = {row.sale_event_id: row.event_id for row in result.hidden.outcomes}
    at: dict[object, list[str]] = {}
    for sale in result.observed.sales:
        at.setdefault(sale.at, []).append(buyer[sale.event_id])
    receipts = [names for names in at.values() if len(names) > 1]
    assert receipts
    assert all(b == f"{a}/2" for a, b in receipts)
    # Both were sold, so nothing was left out.
    sold = [row for row in result.hidden.outcomes if row.sale_event_id is not None]
    names = {row.event_id for row in sold}
    assert len(receipts) == sum(name.removesuffix("/2") in names - {name} for name in names)
    # It reaches the records as a whole, also when it is keyed in late.
    assert len({(sale.at, sale.available_at) for sale in result.observed.sales}) == len(at)


@pytest.mark.parametrize("index", [OFTEN, SHOES])
def test_nobody_goes_home_with_the_same_thing_twice_who_did_not_want_two(index: int) -> None:
    outcomes = {row.event_id: row for row in lived(index).hidden.outcomes}
    pairs = [(outcomes[n.removesuffix("/2")], row) for n, row in outcomes.items() if n[-2:] == "/2"]
    twice = [
        first.first_choice == second.first_choice
        for first, second in pairs
        if first.fulfilled_variant and first.fulfilled_variant == second.fulfilled_variant
    ]
    assert len(pairs) > 20
    assert all(twice)
    assert bool(twice) == (index != SHOES)  # no shoe store has people who want two pairs of one


def test_what_was_never_said_is_saved_and_in_no_export_and_no_demand(tmp_path: Path) -> None:
    scenario = world_store(SEED, OFTEN, MONDAY, 63, ALL)
    run_dir = run_to_disk(run_id="on", seed=SEED, scenarios=[scenario], root=tmp_path)
    hidden = read_hidden(run_dir)
    assert hidden.unspoken_wishes
    exported = export_run(run_dir, tmp_path / "export")
    assert not [*exported.rglob("*wish*")]
    assert weekly_true_demand(run_dir)["first_choice_requests"].sum() == len(hidden.outcomes)


def test_the_yardsticks_that_take_a_request_for_a_person_say_so() -> None:
    options = replace(ON, store_traffic_rules=True, store_product_rules=True)
    demand = world_store(SEED, OFTEN, MONDAY, 30, options).demand
    with pytest.raises(ValueError, match="this run has baskets"):
        expected_requests(demand, MONDAY, 7, MONDAY)
    with pytest.raises(ValueError, match="this run has baskets"):
        knows_every_day(demand, [MONDAY], lambda day: {})


def test_the_policy_table_counts_the_second_wishes_that_nobody_heard(tmp_path: Path) -> None:
    run_dir = make_dataset(Settings(SEED, 2, 30, MONDAY, ON), "on", tmp_path)
    table = compare_policies([run_dir, run_dir], labels=["one", "other"])
    ones = [one for one, _ in table.currencies.values()]
    hidden = read_hidden(run_dir)
    assert sum(money.unspoken_requests for money in ones) == len(hidden.unspoken_wishes) > 0
    wishes = len(hidden.outcomes) + len(hidden.unspoken_wishes)
    assert sum(money.requests for money in ones) == wishes


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--baskets"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-baskets"


def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path) -> None:
    arguments = [*SMALL_RUN, "--baskets", "--check-repeat", "--jobs", "2"]
    assert main([*arguments, "--out", str(tmp_path)]) == 0
