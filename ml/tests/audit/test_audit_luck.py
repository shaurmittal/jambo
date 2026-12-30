"""The yardsticks of luck.py have to say what the simulator's shoppers really do."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from math import sqrt
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.simulate.assembly import WorldDemand, WorldOptions, world_store
from jambo_ml.simulate.audit import luck
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.audit.tables import Truth, first_wishes
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.run import run_batch
from jambo_ml.simulate.storage.parquet import write_run
from jambo_ml.simulate.world.lost_shoppers import lost_shoppers

# Everything on that the yardstick knows. Who stays at home needs a run, and has a test of its own.
OPTIONS = replace(
    EVERYTHING,
    lost_shoppers=False,
    patient_shoppers=False,
    baskets=False,
    exchanges=False,
    supplier_stock=False,
    rescues=False,
)
MONDAY = date(2026, 1, 5)
FIRST = MONDAY + timedelta(days=210)
WEEKS = [FIRST + timedelta(days=n) for n in range(28)]


def shoppers(index: int, options: WorldOptions = OPTIONS) -> WorldDemand:
    return world_store(42, index, MONDAY, 300, options).demand


def asked(store: WorldDemand, discounts: dict[str, int]) -> Counter[str]:
    return Counter(
        request.first_choice
        for day in business_days(store.store, FIRST, 28)
        for request in store.requests_for(day, discounts).requests
    )


@pytest.mark.parametrize(
    ("discount", "seasons"), [(0, False), (4000, False), (0, True), (4000, True)]
)
def test_what_is_left_after_knowing_every_day_is_the_luck_of_counting(
    discount: int, seasons: bool
) -> None:
    """With every setting on. A count by pure luck is off by the root of what was expected."""
    options = replace(OPTIONS, core_styles=seasons, season_orders=seasons, hits_again=seasons)
    off, spread = [], []
    for index in (0, 1, 2, 3, 4, 5, 8, 9):
        store = shoppers(index, options)
        # Every third size is marked down, so that a discount has to move the shoppers.
        deals = {v.variant_id: discount for v in store.rows[::3] if discount}
        told = luck.knows_every_day(store, WEEKS, lambda day, deals=deals: deals)
        real = asked(store, deals)
        assert set(real) <= set(told)
        expected = sum(told.values())
        off.append((sum(real.values()) - expected) / sqrt(expected))
        spread += [(real[v] - units) ** 2 / units for v, units in told.items() if units >= 1]
    assert max(map(abs, off)) < 4
    assert abs(sum(off)) / sqrt(len(off)) < 3
    assert len(spread) > 300
    assert sum(spread) / len(spread) == pytest.approx(1, abs=0.2)


def test_the_morning_is_told_nothing_that_comes_later() -> None:
    """Weather, shocks and how busy a day is come out as averages, and never as they were."""
    store = shoppers(0)
    one = luck.knows_the_morning(store, WEEKS, {})
    every = luck.knows_every_day(store, WEEKS, lambda day: {})
    assert set(one) == set(every)
    assert one != every
    longer = luck.knows_the_morning(store, WEEKS[:7], {})
    assert 0 < sum(longer.values()) < sum(one.values())


def test_over_many_stores_the_morning_is_right_on_average() -> None:
    # By how much each store is off, as a ratio. The middle must not lean to one side.
    ratios = []
    for index in range(40):
        store = shoppers(index)
        told = sum(luck.knows_the_morning(store, WEEKS, {}).values())
        real = sum(luck.knows_every_day(store, WEEKS, lambda day: {}).values())
        ratios.append(told / real)
    assert sorted(ratios)[20] == pytest.approx(1, abs=0.1)


def test_it_has_to_be_told_how_many_stay_at_home() -> None:
    store = shoppers(0, EVERYTHING)
    with pytest.raises(ValueError, match="stay at home"):
        luck.knows_the_morning(store, WEEKS, {})
    with pytest.raises(ValueError, match="rules per store"):
        luck.knows_the_morning(shoppers(0, WorldOptions()), WEEKS, {})


def test_it_refuses_shoppers_who_wait_for_a_markdown() -> None:
    store = shoppers(0, replace(OPTIONS, patient_shoppers=True))
    with pytest.raises(ValueError, match="patient_shoppers"):
        luck.knows_every_day(store, WEEKS, lambda day: {})


def test_it_refuses_shoppers_who_want_two_things() -> None:
    store = shoppers(0, replace(OPTIONS, baskets=True))
    with pytest.raises(ValueError, match="baskets"):
        luck.knows_every_day(store, WEEKS, lambda day: {})


def test_it_refuses_shoppers_who_ask_for_another_size() -> None:
    store = shoppers(0, replace(OPTIONS, exchanges=True))
    with pytest.raises(ValueError, match="exchanges"):
        luck.knows_every_day(store, WEEKS, lambda day: {})


def test_it_refuses_shoes_that_are_not_made_any_more() -> None:
    store = shoppers(0, replace(OPTIONS, supplier_stock=True))
    with pytest.raises(ValueError, match="supplier_stock"):
        luck.knows_every_day(store, WEEKS, lambda day: {})


def test_it_refuses_owners_who_win_people_back() -> None:
    store = shoppers(0, replace(OPTIONS, rescues=True))
    with pytest.raises(ValueError, match="rescues"):
        luck.knows_every_day(store, WEEKS, lambda day: {})


def test_the_memory_hears_of_each_person_once(tmp_path: Path) -> None:
    """The worked case: one of two who left with nothing comes again on the next two days."""
    scenario = next(
        store
        for store in (world_store(42, index, MONDAY, 5, EVERYTHING) for index in range(20))
        if lost_shoppers(42, store.demand.store.store_id).strength > 0.2
    )
    folder = write_run(run_batch(run_id="once", seed=42, scenarios=(scenario,)), tmp_path)
    plain, again = Truth(folder), Truth(folder)
    outcomes = plain.table("outcomes")
    lost = outcomes.filter(pl.col("fulfilled_variant").is_null()).head(1)
    assert lost.height == 1
    more = [
        lost.with_columns(
            event_id=pl.col("event_id") + f"/again-{n}", at=pl.col("at") + timedelta(days=n)
        )
        for n in (1, 2)
    ]
    tables = {"outcomes": pl.concat([outcomes, *more])}
    again.table = lambda name: tables[name] if name in tables else plain.table(name)
    one = luck.who_stays_at_home(scenario.demand, plain)
    two = luck.who_stays_at_home(scenario.demand, again)
    days = [MONDAY + timedelta(days=n) for n in range(6)]
    assert [one(day) for day in days] == [two(day) for day in days]
    assert one(days[-1]) > 0


def test_two_wishes_are_one_person_who_is_let_down_only_when_both_are_missed() -> None:
    rows = pl.DataFrame(
        {
            "store_id": ["store-0"] * 9 + ["store-1"],
            "event_id": [
                *("v-1", "v-1/2", "v-2", "v-2/2", "v-3", "v-3/again-1", "v-4/2"),
                *("v-1/2/exchange", "v-4/2/exchange"),  # brought it back for another size
                "v-1",
            ],
            "fulfilled_variant": [None, "b", None, None, None, "a", "b", None, None, None],
        }
    )
    people = first_wishes(rows).select("store_id", "event_id", "nothing")
    assert people.rows() == [
        ("store-0", "v-1", False),
        ("store-0", "v-2", True),
        ("store-0", "v-3", True),
        ("store-0", "v-4/2", False),  # not a word of the first
        ("store-1", "v-1", True),
    ]


def test_a_miss_is_all_the_errors_as_a_share_of_the_units() -> None:
    made = pl.DataFrame(
        {
            "cutoff": [MONDAY, MONDAY],
            "store_id": ["s", "s"],
            "variant_id": ["s/a/red/S", "s/a/red/M"],
            "own": [3.0, 1.0],
            "curve": [2.0, 2.0],
            "morning": [1.0, 3.0],
            "day": [1.0, 3.0],
            "wanted": [1, 3],
        }
    )
    found = luck.levels(made)
    assert found["a size"] == {"own": 1.0, "curve": 0.5, "morning": 0.0, "day": 0.0}
    assert found["a style in a colour"]["own"] == 0


def test_the_middle_count_is_the_guess_with_the_smallest_miss() -> None:
    assert luck.middle_counts([0.0, 0.2, 0.69, 0.7, 1.0, 5.0, 1000.0]) == [0, 0, 0, 1, 1, 5, 1000]


def test_a_lasting_loss_is_known_from_the_day_it_begins_and_not_before() -> None:
    store = next(s for s in map(shoppers, range(60)) if s.loss and s.loss.sets_in_days == 0)
    begins = store.loss.begins
    calm = replace(store, loss=None)

    def told(who: WorldDemand, first: date) -> float:
        days = [first + timedelta(days=n) for n in range(7)]
        return sum(luck.knows_the_morning(who, days, {}).values())

    before, after = begins - timedelta(days=3), begins + timedelta(days=1)
    assert told(store, before) == told(calm, before)
    assert told(store, after) == pytest.approx(
        told(calm, after) * (1 - store.loss.share_lost), rel=1e-6
    )
    days = [before + timedelta(days=n) for n in range(7)]
    assert sum(luck.knows_every_day(store, days, lambda day: {}).values()) < sum(
        luck.knows_every_day(calm, days, lambda day: {}).values()
    )


def test_who_stays_at_home_is_worked_out_as_the_run_did_it(tmp_path: Path) -> None:
    """The chance times everybody who would have come has to give those who did not."""
    scenarios = tuple(world_store(42, index, MONDAY, 100, EVERYTHING) for index in range(6))
    folder = write_run(run_batch(run_id="home", seed=42, scenarios=scenarios), tmp_path)
    truth = Truth(folder)
    expected = missing = 0.0
    for scenario in scenarios:
        chance = luck.who_stays_at_home(scenario.demand, truth)
        here = pl.col("store_id") == scenario.demand.store.store_id
        came = dict(truth.table("traffic").filter(here).select("day", "visits").rows())
        for day, home in truth.table("stayed_home").filter(here).select("day", "visits").rows():
            expected += chance(day) * (came[day] + home)
            missing += home
    assert missing > 100
    assert missing == pytest.approx(expected, abs=4 * sqrt(expected))
