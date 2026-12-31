"""An owner who marks down for a reason, in a run: what they cannot know on the first evenings.

What the rule says is tested beside it (tests/world/test_reasoned_sales.py). These hold the runtime
to what it hands the rule. The owner has watched the shop since the first day of the run. So a shoe
is too many by a pace only once the days they look back on are there, and a shoe out of season is a
leftover only when a season of it has ended since then. Before this an owner cut a quarter to six
tenths of what the shop held on the first evening.
"""

from dataclasses import replace
from datetime import date, timedelta
from functools import lru_cache

import pytest

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.world.core_styles import in_year, season_of
from jambo_ml.simulate.world.reasoned_sales import reasoned_sales

SEED = 42
MONDAY = date(2026, 1, 5)
DAYS = 150
# No offers, so that every discount in the records is the owner's own markdown.
REASONED = replace(
    EVERYTHING,
    goods=True,
    tag_price=True,
    trades_calendar=True,
    departments=True,
    size_runs=True,
    reasoned_sales=True,
    campaigns=False,
)
SHOPS = (0, 2, 3)


@lru_cache(maxsize=8)
def ran(index: int) -> tuple[StoreScenario, ObservedLog]:
    scenario = world_store(SEED, index, MONDAY, DAYS, REASONED)
    ((observed, _),) = run_stores(run_id="reasoned", scenarios=[scenario])
    return scenario, observed


def first_cuts(index: int) -> list[tuple[date, str, date | None, bool, date | None]]:
    """Each time a size goes from the full price to a cut: the evening it was decided, the size,
    its season's last day that evening, whether it was out of season, and when its last season
    ended. A classic has no season."""
    scenario, observed = ran(index)
    length = scenario.source["resolved"]["core_styles"]["season_days"]
    item_of = {row.variant_id: (row.style_id, row.color) for row in scenario.demand.rows}
    off_now: dict[str, int] = {}
    found = []
    for change in sorted(observed.price_changes, key=lambda change: change.sequence):
        before = off_now.get(change.variant_id, 0)
        off_now[change.variant_id] = change.discount_bps
        if before or not change.discount_bps:
            continue
        evening = change.day - timedelta(days=1)
        begins = scenario.demand.seasons.begins.get(item_of[change.variant_id])
        if begins is None:
            found.append((evening, change.variant_id, None, False, None))
            continue
        start, ends = season_of(begins, length, evening)
        last = in_year(begins, start.year - 1) + timedelta(days=length - 1)
        found.append((evening, change.variant_id, ends, start > evening, last))
    return found


def test_these_shops_have_an_owner_with_a_reason() -> None:
    for index in SHOPS:
        scenario, _ = ran(index)
        assert reasoned_sales(SEED, scenario.store.store_id) is not None


def test_nothing_is_marked_down_on_the_first_evening() -> None:
    for index in SHOPS:
        assert not [cut for cut in first_cuts(index) if cut[0] == MONDAY], index


def test_a_first_cut_in_season_waits_for_the_days_the_owner_looks_back_on() -> None:
    in_season = 0
    for index in SHOPS:
        scenario, _ = ran(index)
        looks_back = scenario.source["resolved"]["owner_habits"]["look_back_days"]
        for evening, name, ends, off, _ in first_cuts(index):
            if ends is not None and not off:
                assert (evening - MONDAY).days + 1 >= looks_back, (index, name, evening)
                in_season += 1
    assert in_season > 10  # and the rule still clears before a season ends


def test_what_a_shop_opened_with_for_a_season_to_come_is_no_leftover() -> None:
    # An owner can take a seasonal shoe for a classic (core_styles.py). Then it is cut as a dead
    # classic and not as a leftover, and the next test holds that to its days.
    leftovers = 0
    for index in SHOPS:
        scenario, _ = ran(index)
        rule = reasoned_sales(SEED, scenario.store.store_id)
        assert rule is not None
        for evening, name, _, off, last_ended in first_cuts(index):
            if off and (evening - MONDAY).days + 1 < rule.classic_dead_days:
                assert last_ended is not None and last_ended >= MONDAY, (index, name, evening)
                leftovers += 1
    assert leftovers > 10  # and what is left of a season that ended in the run is still cut


def test_a_classic_is_dead_by_the_days_the_owner_watched_and_not_by_days_before_the_run() -> None:
    for index in SHOPS:
        scenario, _ = ran(index)
        rule = reasoned_sales(SEED, scenario.store.store_id)
        assert rule is not None
        classics = scenario.demand.seasons.called_core
        for evening, name, ends, _, _ in first_cuts(index):
            if ends is None or name.split("/")[1] in classics:
                watched = (evening - MONDAY).days + 1
                assert watched >= rule.classic_dead_days, (index, name, evening)


def test_the_rule_is_told_how_many_days_the_owner_looks_back_on(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    handed = []
    told = assembly_back_office.cuts_tonight

    def listens(rule, shoes, since, today):  # noqa: ANN001, ANN202
        shoes = list(shoes)
        handed.extend(shoes)
        return told(rule, shoes, since, today)

    monkeypatch.setattr(assembly_back_office, "cuts_tonight", listens)
    scenario = world_store(SEED, 3, MONDAY, 12, REASONED)
    list(run_stores(run_id="listens", scenarios=[scenario]))
    looks_back = scenario.source["resolved"]["owner_habits"]["look_back_days"]
    assert looks_back != 28 and handed
    assert {shoe.days for shoe in handed} == {looks_back}
