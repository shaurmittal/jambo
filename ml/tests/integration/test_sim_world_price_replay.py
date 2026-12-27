"""The same visitors at another price (ml/docs/world/PRICE.md).

Usually a visitor's one draw is laid over the whole list of items, so a discount on one item can
move somebody from one full-price item to another. That is no answer to "what would these people
have asked for without the offer?". With price_replay every visitor has a fixed taste for each
item, and only an item that got cheaper can win anybody over.
"""

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import date, timedelta
from functools import cache

import pytest
from test_sim_world_quarter import the_money_adds_up

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.generate import default_run_id, parse
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world.choice import Offers, prepare
from jambo_ml.simulate.world.shopper import preferences

SEED = 42
MONDAY = date(2026, 1, 5)
QUARTER = 90
DAY = timedelta(days=1)
# With seed 42: stores whose shoppers want more of what is cheaper.
PRICED = (2, 4, 7)

NORMAL = WorldOptions()
REPLAY = WorldOptions(price_replay=True)


@dataclass(frozen=True)
class Lived:
    """One run, and what was on offer to its shoppers on each day."""

    result: RunResult
    discounts: Mapping[date, Mapping[str, int]]
    price_replay: frozenset[object]  # every value the shoppers' menu was asked for with

    def first_choices(self) -> dict[str, str]:
        return {row.event_id: row.first_choice for row in self.result.hidden.outcomes}


@cache
def lived(index: int, options: WorldOptions, days: int = QUARTER) -> Lived:
    discounts: dict[date, dict[str, int]] = {}
    asked_with = set()

    def watched(seed: int, store: object, day: date, *rest: object, **settings: object) -> Offers:
        assert day not in discounts, "the shoppers of one day were made twice"
        discounts[day] = dict(settings["discounts"] or {})
        asked_with.add(settings.get("price_replay", False))
        return prepare(seed, store, day, *rest, **settings)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(assembly, "prepare", watched)
        scenario = world_store(SEED, index, MONDAY, days, options)
        result = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    return Lived(result, discounts, frozenset(asked_with))


def moves(index: int, options: WorldOptions) -> Counter[str]:
    """Where the visitors who ask with and without offers went because of the offers."""
    with_offers = lived(index, options)
    without = lived(index, replace(options, markdowns=False, campaigns=False))
    assert not any(without.discounts.values())
    offered, full_price = with_offers.first_choices(), without.first_choices()
    counted: Counter[str] = Counter()
    for visit in offered.keys() & full_price.keys():
        # A visit's name starts with the store's own local day.
        on_offer = with_offers.discounts[date.fromisoformat(visit.split("/")[0])]
        if offered[visit] == full_price[visit]:
            counted["stayed"] += 1
        elif offered[visit] in on_offer:
            counted["to an offer"] += 1
        else:
            counted["to full price"] += 1
            counted["between full prices"] += full_price[visit] not in on_offer
    return counted


# --- Switched off ---


def test_it_is_off_unless_asked_for() -> None:
    assert NORMAL.price_replay is False
    assert parse(["--seed=42", "--stores=2", "--days=7", "--first-day=2026-01-05"]).settings == (
        parse(
            ["--seed=42", "--stores=2", "--days=7", "--first-day=2026-01-05", "--no-price-replay"]
        ).settings
    )


def test_the_shoppers_menu_is_made_with_it_only_when_it_is_on() -> None:
    assert lived(2, NORMAL).price_replay == {False}
    assert lived(2, REPLAY).price_replay == {True}


# --- What it is for ---


@pytest.mark.parametrize("index", PRICED)
def test_an_offer_only_wins_visitors_for_what_is_on_offer(index: int) -> None:
    moved = moves(index, REPLAY)
    assert moved["to full price"] == 0
    # Offers did win some people over, so there was something to get wrong.
    assert moved["to an offer"] > 0
    assert moved["stayed"] > 100


def test_without_it_offers_move_visitors_between_full_price_items() -> None:
    # The test above can fail: this is what it finds in the usual run.
    assert any(moves(index, NORMAL)["between full prices"] > 0 for index in PRICED)


@pytest.mark.parametrize("index", PRICED)
def test_a_lower_price_never_loses_a_buyer(index: int) -> None:
    scenario = world_store(SEED, index, MONDAY, QUARTER, REPLAY)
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
            assert same.first_choice == request.first_choice or same.first_choice in cut
        gained += len(offer) - len(full)
    assert gained > 0


# --- The same people, and everything still adds up ---


def test_it_changes_what_people_ask_for_and_not_who_asks_or_when() -> None:
    # Without offers, because those follow from what was sold.
    usual, replayed = (
        lived(2, replace(options, markdowns=False, campaigns=False)).result.hidden
        for options in (NORMAL, REPLAY)
    )
    assert [(row.day, row.visits) for row in usual.traffic] == [
        (row.day, row.visits) for row in replayed.traffic
    ]
    assert [(o.event_id, o.at) for o in usual.outcomes] == [
        (o.event_id, o.at) for o in replayed.outcomes
    ]
    assert [o.first_choice for o in usual.outcomes] != [o.first_choice for o in replayed.outcomes]


def test_the_stock_and_the_money_add_up() -> None:
    result = lived(2, REPLAY).result
    assert reconcile(result.observed, result.hidden) == ()
    the_money_adds_up(result, "store-2")


def test_the_same_run_twice_is_the_same() -> None:
    scenario = world_store(SEED, 2, MONDAY, 30, REPLAY)
    again = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    assert again == lived(2, REPLAY, 30).result


# --- Written down ---


@pytest.mark.parametrize("options", [NORMAL, REPLAY])
def test_the_manifest_says_whether_it_was_on(options: WorldOptions) -> None:
    (settings,) = lived(2, options).result.manifest.scenario["stores"]
    assert settings["source"]["options"]["price_replay"] is options.price_replay
    assert settings["source"]["resolved"]["price_replay"] is options.price_replay


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    small = ["--seed", "42", "--stores", "2", "--days", "7", "--first-day", "2026-01-05"]
    usual, on = parse(small), parse([*small, "--price-replay"])
    assert on.settings.options == REPLAY
    assert on.run_id == f"{default_run_id(usual.settings)}-with-price-replay"
