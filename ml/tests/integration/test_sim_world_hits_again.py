"""Seasonal hits that are ordered again by how large the hit is (ml/docs/world/HITS-AGAIN.md).

Without it one throw for each shoe decides, whatever the size of the hit. The world has the rule
(world/hits_again.py) and tests of its own. These tests hold the runtime to its part: the pace is
worked out from the store's own records and against this owner's plan, a yes holds for the rest of
the season, an order ahead for another season is not there for this one, what was on the shelf on
the first day counts as bought for the days that were left, every yes is in a hidden table and in no
record of the store, and with the setting off nothing moves.
"""

import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import WrittenView, days_from, rows_of
from test_sim_world_wrong_boxes import the_money_adds_up

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.audit import dice
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.interfaces import Delivery, Evening, StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import HitAgain
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import (
    read_hidden,
    read_observed,
    run_fingerprint,
    run_to_disk,
    write_run,
)
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.buying import Line, Plan
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.core_styles import CoreRule, StyleSeasons, season_of
from jambo_ml.simulate.world.rescues import Trouble
from jambo_ml.simulate.world.supply import Order

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)

# --- One shoe, by hand ---

# The shoe comes in three sizes. Its season lasts 120 days, and its owner bought for all of it. An
# owner whose share is 1 orders every hit again that sells faster than planned, and one whose share
# is 0 none, so no test has to look for lucky dice.
SEASON = 120
WILLING = CoreRule(0.4, 0.0, 0.1, SEASON, 1.0, 1.0, 0.9)
NEVER = replace(WILLING, refilled_share=0.0)
# 30 days of the season were over before the first day, so 90 are left.
BEGAN = MONDAY - 30 * DAY
LEFT = SEASON - 30
BEFORE = MONDAY - 200 * DAY  # the shoe was in the shop long before that
OPENING = 4  # pairs of each size


@dataclass
class Shop(WrittenView):
    """The records of the shop on one evening. More than was sold by then is not in them."""

    entered: Mapping[tuple[str, date], int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.sold = {(name, day): n for (name, day), n in self.entered.items() if n}


@dataclass
class Lived:
    office: WorldBackOffice
    names: list[str]
    item: tuple[str, str]
    evenings: list[Evening]
    asked: list[dict[str, Line]]  # what the buying policy was asked each evening
    boxes: list[Delivery]

    def refilled(self) -> list[bool]:
        """On which evenings the policy may order the shoe again: all sizes of it, or none."""
        told = [{lines[name].at_most for name in self.names} for lines in self.asked]
        assert all(limits in ({0}, {None}) for limits in told)
        return [limits == {None} for limits in told]

    def yeses(self) -> list[tuple[int, float]]:
        """The evenings on which the owner said yes, with the pace."""
        found = []
        for number, evening in enumerate(self.evenings):
            for wish in evening.wants_more:
                assert (wish.style_id, wish.color) == self.item
                found.append((number, wish.pace))
        return found

    def told(self) -> list[tuple[int, date]]:
        """What else is kept of each yes: the pairs sold until then, and when the season began."""
        return [(w.sold, w.season_began) for e in self.evenings for w in e.wants_more]


def the_shoe(launch: date = BEFORE) -> tuple[Variant, ...]:
    rows = catalog(SEED, business(SEED, 1), MONDAY)
    first = [r for r in rows if (r.style_id, r.color) == (rows[0].style_id, rows[0].color)][:3]
    return tuple(
        replace(r, launch=launch, cost_cents=1000, price_cents=2600, opening_units=OPENING)
        for r in first
    )


def nobody_orders(*_: object) -> list[tuple[str, int]]:
    return []


def live(
    monkeypatch: pytest.MonkeyPatch,
    days: int,
    sells: Mapping[int, int],
    *,
    rule: CoreRule = WILLING,
    begins: date = BEGAN,
    launch: date = BEFORE,
    fast_from: int | None = None,
    fast_until: int = 10_000,
    orders: Callable[[int, Mapping[str, Line]], Sequence[tuple[str, int]]] = nobody_orders,
    before: Callable[[WorldBackOffice, list[str]], None] | None = None,
    opening: Sequence[int] = (OPENING,) * 3,
    core: bool = False,
    **changes: object,
) -> Lived:
    """The evenings of a shop with one shoe. sells has the pairs of each size by the day's number.

    The proof of a fast seller is the world's, and here it is there from the day fast_from on, and
    gone again on the day fast_until. The buy for the season was made before the first day.
    """
    rows = the_shoe(launch)
    names, item = [r.variant_id for r in rows], (rows[0].style_id, rows[0].color)
    called = frozenset([item[0]]) if core else frozenset()
    today = [0]
    asked: list[dict[str, Line]] = []

    def fast(*_: object) -> frozenset[tuple[str, str]]:
        there = fast_from is not None and fast_from <= today[0] < fast_until
        return frozenset([item]) if there else frozenset()

    def plan(seed: int, store: str, day: date, lines: Sequence[Line], *_: object, **m: int) -> Plan:
        told = {line.visible.variant_id: line for line in lines}
        asked.append(told)
        placed = tuple(
            Order(f"{day}/{name}", name, day, units, replace(told[name].terms, pack=1, minimum=1))
            for name, units in orders(today[0], told)
        )
        return Plan(m["cash_cents"], m["cash_cents"], placed, (), (), (), ())

    monkeypatch.setattr(WorldBackOffice, "_what_sells_fast", fast)
    monkeypatch.setattr(assembly_back_office, "plan", plan)
    monkeypatch.setattr(assembly_back_office, "season_buy", lambda *_: None)
    store = business(SEED, 1)
    office = WorldBackOffice(
        seed=SEED,
        store_id=store.store_id,
        currency=store.currency,
        first_day=MONDAY,
        rows=rows,
        opening_cash=100_000_000,
        campaigns=False,
        markdowns=False,
        style_seasons=StyleSeasons(rule, called, called, {item: begins}),
        **{"hits_again": True, **changes},
    )
    if before is not None:
        before(office, names)
    stock, sold = dict(zip(names, opening, strict=True)), {}
    evenings, boxes = [], []
    for number, day in enumerate(days_from(MONDAY, days)):
        today[0] = number
        morning = office.morning(day, Shop(dict(stock), entered=sold))
        for box in morning.deliveries:
            stock[box.variant_id] += box.received
            boxes.append(box)
        for name in names:
            units = min(stock[name], sells.get(number, 0))
            stock[name] -= units
            sold[name, day.day] = units
        evenings.append(office.evening(day, Shop(dict(stock), entered=dict(sold))))
    return Lived(office, names, item, evenings, asked, boxes)


# Two pairs of each size on two days: all of it is gone on the evening of day 3.
GONE_ON_DAY_3 = {1: 2, 3: 2}


def test_a_shoe_that_is_gone_in_days_is_ordered_again_and_needs_no_other_proof(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """And it was on the shelf on the first day, so it was bought for the 90 days that were left."""
    shop = live(monkeypatch, 7, GONE_ON_DAY_3)
    # All 12 pairs in 4 of 90 days.
    assert shop.yeses() == [(3, pytest.approx(LEFT / 4))]
    assert shop.told() == [(12, BEGAN)]
    assert shop.refilled() == [False] * 3 + [True] * 4


def test_an_owner_who_wants_no_more_of_it_orders_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    shop = live(monkeypatch, 7, GONE_ON_DAY_3, rule=NEVER)
    assert shop.yeses() == [] and not any(shop.refilled())


def test_the_throw_is_the_worlds_with_the_owners_share_and_the_days_a_box_would_have(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    told = []

    def throws(*about: object, days_left: int) -> bool:
        told.append((*about, days_left))
        return len(told) == 3

    monkeypatch.setattr(assembly_back_office, "asks_again", throws)
    shop = live(monkeypatch, 9, GONE_ON_DAY_3, rule=replace(WILLING, refilled_share=0.3))
    comes = shop.office.terms[shop.names[0]].lead_days
    # Asked every evening until it is yes, and always about the first day of the season. The pace is
    # that of the days on which there was something to sell.
    assert told == [
        (SEED, "store-1", shop.item, BEGAN, 0.3, pytest.approx(LEFT / 4), LEFT - day - comes)
        for day in (3, 4, 5)
    ]
    assert [day for day, _ in shop.yeses()] == [5]


def test_two_pairs_that_are_sold_are_no_hit(monkeypatch: pytest.MonkeyPatch) -> None:
    for opening, yes in (((1, 1, 0), []), ((1, 1, 1), [(0, pytest.approx(LEFT))])):
        shop = live(monkeypatch, 5, {0: 1}, opening=opening)
        assert shop.yeses() == yes and any(shop.refilled()) is bool(yes)


@pytest.mark.parametrize(("sells", "times"), [(2, 2 / 4 * LEFT / 21), (1, 1 / 4 * LEFT / 21)])
def test_a_fast_seller_is_asked_about_by_how_it_sells_against_the_plan(
    sells: int, times: float, monkeypatch: pytest.MonkeyPatch
) -> None:
    shop = live(monkeypatch, 24, {5: sells}, fast_from=20)
    assert shop.yeses() == [(20, pytest.approx(times))]
    assert shop.refilled() == [False] * 20 + [True] * 4


def test_nobody_orders_a_fast_seller_again_that_sells_slower_than_planned(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Fast beside the other shoes of the shop is not yet faster than its owner planned."""
    shop = live(monkeypatch, 60, {5: 1}, fast_from=30)
    assert shop.yeses() == [] and not any(shop.refilled())


def test_who_bought_for_half_a_season_meant_to_be_out_by_then(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    shop = live(monkeypatch, 22, {5: 2}, fast_from=20, rule=replace(WILLING, depth=0.6))
    assert shop.yeses() == [(20, pytest.approx(0.6 * 2 / 4 * LEFT / 21))]


def test_yes_is_yes_for_the_rest_of_the_season_and_not_for_the_next_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """After the first refill the pace says nothing any more: far more was there."""

    def many(number: int, told: Mapping[str, Line]) -> list[tuple[str, int]]:
        return [(name, 50) for name in told] if number == 20 else []

    shop = live(monkeypatch, 380, {5: 2}, fast_from=20, orders=many)
    last = LEFT - 1
    lead = shop.office.terms[shop.names[0]].lead_days
    # A box that comes in the last two weeks of a season is worth nobody's trouble, as before.
    until = last - lead - 13
    assert [day for day, _ in shop.yeses()] == [20]
    assert [day for day, may in enumerate(shop.refilled()) if may] == list(range(20, until + 1))
    # By then the store had 150 pairs more, and sold none of them.
    assert sum(order.units for e in shop.evenings for order in e.orders) == 150


def one_pair_of_the_first_size(number: int, told: Mapping[str, Line]) -> list[tuple[str, int]]:
    return [(next(iter(told)), 1)] if number == 3 else []


def test_a_yes_holds_when_the_shoe_no_longer_sells_fast_and_one_size_is_there(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Half of its sizes are gone, so it sells less and its proof lapses. No owner forgets a yes."""
    # Fast on one evening only. All sizes are there and none is ordered.
    shop = live(monkeypatch, 24, {5: 2}, fast_from=20, fast_until=21)
    assert [day for day, _ in shop.yeses()] == [20]
    assert shop.refilled() == [False] * 20 + [True] * 4
    # Gone in every size on day 3 and never fast. A pair of the first size is ordered that evening,
    # and it is on its way at first and on the shelf later.
    shop = live(monkeypatch, 40, GONE_ON_DAY_3, orders=one_pair_of_the_first_size)
    assert [day for day, _ in shop.yeses()] == [3]
    assert sum(box.received for box in shop.boxes) == 1
    assert shop.refilled() == [False] * 3 + [True] * 37


def buys_little(office: WorldBackOffice, _: list[str]) -> None:
    """The effort "light season" of rescues."""
    office._trouble = Trouble(on=frozenset(["light season"]))


@pytest.mark.parametrize("before", [None, buys_little], ids=["as usual", "light season"])
def test_a_yes_is_no_proof_for_the_next_season(
    before: Callable[[WorldBackOffice, list[str]], None] | None, monkeypatch: pytest.MonkeyPatch
) -> None:
    shop = live(monkeypatch, 343, {5: 2}, before=before, fast_from=20, fast_until=21)
    until = LEFT - 1 - shop.office.terms[shop.names[0]].lead_days - 13
    assert [day for day, _ in shop.yeses()] == [20]
    # Nor in the last two weeks of its own, when a box would come too late.
    assert [day for day, may in enumerate(shop.refilled()) if may] == list(range(20, until + 1))


def test_a_yes_is_no_reason_to_buy_a_dropped_shoe_again(monkeypatch: pytest.MonkeyPatch) -> None:
    def drops(self: WorldBackOffice, today: date, _: object) -> None:
        if today == MONDAY + 22 * DAY:
            self._dropped.update(dict.fromkeys(self._seasons_begin, today))

    monkeypatch.setattr(WorldBackOffice, "_look_at_the_range", drops)
    shop = live(monkeypatch, 24, {5: 2}, fast_from=20, fast_until=21)
    assert [day for day, _ in shop.yeses()] == [20]
    assert shop.refilled() == [False] * 20 + [True] * 2 + [False] * 2


def test_a_careful_owner_with_a_yes_puts_back_what_was_sold_and_no_more(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only the proof of a fast seller lifts that limit. The yes does not."""
    shop = live(
        monkeypatch,
        6,
        GONE_ON_DAY_3,
        orders=one_pair_of_the_first_size,
        careful_refills=True,
        fast_from=5,
    )
    most = [[lines[name].at_most for name in shop.names] for lines in shop.asked]
    assert most == [[0, 0, 0]] * 3 + [[4, 4, 4], [3, 4, 4], [None] * 3]


def test_without_the_setting_the_proof_can_lapse_as_before(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    shop = live(monkeypatch, 24, {5: 2}, fast_from=20, fast_until=21, hits_again=False)
    assert shop.office._wants_more == {}
    assert shop.refilled() == [False] * 20 + [True] + [False] * 3


def test_the_next_season_is_asked_about_anew(monkeypatch: pytest.MonkeyPatch) -> None:
    shop = live(monkeypatch, 343, {3: 4, 340: 4}, fast_from=3, opening=(8, 8, 8))
    # The next season begins on day 335, and all that was left is gone on its sixth day.
    assert shop.yeses() == [(3, pytest.approx(LEFT / 2 / 4)), (340, pytest.approx(SEASON / 6))]
    # 24 pairs in all, and only those of the season that is on count.
    assert shop.told() == [(12, BEGAN), (12, BEGAN.replace(year=2026))]
    assert shop.refilled()[334:] == [False] * 6 + [True] * 3


def test_an_order_ahead_for_the_next_season_is_not_there_for_this_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    next_season = date(2026, 12, 6)
    assert next_season == BEGAN.replace(year=2026)

    def ahead(starts: date, units: int) -> Callable[[WorldBackOffice, list[str]], None]:
        def place(office: WorldBackOffice, names: list[str]) -> None:
            for name in names:
                terms = replace(office.terms[name], pack=1, minimum=1, lead_days=60)
                office._place_ahead(Order(f"ahead/{name}", name, MONDAY, units, terms), starts)

        return place

    monkeypatch.setattr(WorldBackOffice, "_order_ahead", lambda *_: [])
    with_books = {"season_orders": True}
    far = live(monkeypatch, 7, GONE_ON_DAY_3, before=ahead(next_season, 100), **with_books)
    assert far.yeses() == [(3, pytest.approx(LEFT / 4))]
    assert far.refilled() == [False] * 3 + [True] * 4
    # One for the season that is on is on its way to this shelf. So the shoe is not gone, and
    # what comes counts as bought for this season.
    this = live(monkeypatch, 7, GONE_ON_DAY_3, before=ahead(BEGAN, 2), **with_books)
    assert this.yeses() == [] and not any(this.refilled())
    fast = live(monkeypatch, 7, GONE_ON_DAY_3, before=ahead(BEGAN, 2), fast_from=3, **with_books)
    assert fast.yeses() == [(3, pytest.approx(12 / 18 * LEFT / 4))]


def test_an_order_for_the_shelf_counts_as_bought_for_this_season(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def some(number: int, told: Mapping[str, Line]) -> list[tuple[str, int]]:
        return [(name, 2) for name in told] if number == 1 else []

    shop = live(monkeypatch, 4, GONE_ON_DAY_3, orders=some, fast_from=3)
    # 12 of 18 pairs, and it is not gone. The shelf is empty since tonight.
    assert shop.yeses() == [(3, pytest.approx(12 / 18 * LEFT / 4))]


def test_when_nothing_is_there_the_days_end_with_the_last_sale(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def one(number: int, told: Mapping[str, Line]) -> list[tuple[str, int]]:
        return [(name, 1) for name in told] if number == 0 else []

    # Sold out on day 3 with a pair of each size on its way, and fast from day 6 on.
    shop = live(monkeypatch, 7, GONE_ON_DAY_3, orders=one, fast_from=6)
    assert shop.yeses() == [(6, pytest.approx(12 / 15 * LEFT / 4))]
    # The first size is gone on day 1 and the others on day 3.
    shop = live(monkeypatch, 4, GONE_ON_DAY_3, opening=(2, 4, 4))
    assert shop.yeses() == [(3, pytest.approx(LEFT / 4))]


def test_a_season_counts_from_its_first_day_or_from_the_launch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    starts = MONDAY + 10 * DAY
    # The shoe was there before. What sold of it before its season says nothing.
    shop = live(monkeypatch, 13, {2: 1, 11: 3}, begins=starts)
    assert shop.yeses() == [(11, pytest.approx(SEASON / 2))]
    assert shop.told() == [(9, starts)]
    # It comes ten days into its season, so its owner bought it for the other 110.
    shop = live(monkeypatch, 23, {21: 4}, begins=starts, launch=starts + 10 * DAY)
    assert shop.yeses() == [(21, pytest.approx((SEASON - 10) / 2))]
    assert shop.told() == [(12, starts)]


def test_a_shoe_that_was_dropped_is_never_asked_about(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> bool:
        raise AssertionError("somebody asked about a shoe that is out of the range")

    monkeypatch.setattr(assembly_back_office, "asks_again", never)

    def drop(office: WorldBackOffice, names: list[str]) -> None:
        row = office._row[names[0]]
        office._dropped[row.style_id, row.color] = MONDAY

    shop = live(monkeypatch, 7, GONE_ON_DAY_3, before=drop, fast_from=2)
    assert shop.yeses() == [] and not any(shop.refilled())


def test_nobody_asks_out_of_season_or_when_a_box_would_come_too_late(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    over = live(monkeypatch, 7, GONE_ON_DAY_3, begins=MONDAY - 130 * DAY)
    assert over.yeses() == [] and not any(over.refilled())
    lead = over.office.terms[over.names[0]].lead_days
    left = []

    def yes(*_: object, days_left: int) -> bool:
        left.append(days_left)
        return True

    monkeypatch.setattr(assembly_back_office, "asks_again", yes)
    # A box that is ordered on day 3 has 13 days of the season, or 14.
    for days in (13, 14):
        begins = MONDAY + (3 + lead + days - SEASON) * DAY
        shop = live(monkeypatch, 5, GONE_ON_DAY_3, begins=begins)
        assert [day for day, _ in shop.yeses()] == ([3] if days == 14 else [])
        assert shop.refilled() == [False] * 3 + [days == 14, False]
    assert left == [14]


def test_a_shoe_that_the_owner_takes_for_core_is_refilled_as_before(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    shop = live(monkeypatch, 7, GONE_ON_DAY_3, core=True)
    assert shop.yeses() == [] and all(shop.refilled())


def test_who_bought_little_for_the_season_refills_every_hit_as_before(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The effort "light season" of rescues. It asks for no yes."""
    for on in (True, False):
        shop = live(
            monkeypatch, 24, {5: 1}, before=buys_little, fast_from=20, rule=NEVER, hits_again=on
        )
        assert shop.yeses() == []
        assert shop.refilled() == [False] * 20 + [True] * 4
        # They too stop when it no longer sells fast. Only a yes outlives that.
        shop = live(
            monkeypatch,
            24,
            {5: 1},
            before=buys_little,
            fast_from=20,
            fast_until=22,
            rule=NEVER,
            hits_again=on,
        )
        assert shop.refilled() == [False] * 20 + [True] * 2 + [False] * 2
        # With the setting a shoe that is gone in every size needs no proof here either.
        shop = live(monkeypatch, 7, GONE_ON_DAY_3, before=buys_little, rule=NEVER, hits_again=on)
        assert shop.yeses() == [] and shop.refilled() == [False] * 3 + [on] * 4


# --- Switched off, and refused ---


def test_switched_off_nobody_works_out_a_pace(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> bool:
        raise AssertionError("somebody asked how large a hit is")

    for name in ("pace", "asks_again", "gone_early"):
        monkeypatch.setattr(assembly_back_office, name, never)
    # The old throw: all or none by the owner's share, once the shoe has proved itself.
    for rule, may in ((WILLING, True), (NEVER, False)):
        shop = live(monkeypatch, 24, {5: 1}, rule=rule, fast_from=20, hits_again=False)
        assert shop.yeses() == []
        assert shop.refilled() == [False] * 20 + [may] * 4


def test_it_is_off_by_default_and_refused_without_seasons() -> None:
    assert WorldOptions().hits_again is False
    with pytest.raises(ValueError, match=r"hits_again is about .* It needs core_styles"):
        WorldOptions(hits_again=True)
    store = business(SEED, 1)
    with pytest.raises(ValueError, match="needs to know what is seasonal"):
        WorldBackOffice(
            seed=SEED,
            store_id=store.store_id,
            currency=store.currency,
            first_day=MONDAY,
            rows=the_shoe(),
            opening_cash=0,
            hits_again=True,
        )


# --- In a world ---

OFF = WorldOptions(core_styles=True, careful_refills=True)
ON = replace(OFF, hits_again=True)
# Every setting that is wired. The audit's list can have this one in it one day, so it is switched
# off here and not left to the list.
ALL_BUT = replace(EVERYTHING, hits_again=False)
ALL = replace(ALL_BUT, hits_again=True)
BOTH, IDS = [ON, ALL], ["with core styles only", "with everything"]
LONG, SHORT = 120, 70
# With seed 42 the owners in these places want more of some hit in the first 70 days.
PLACE, PLACE_WITH_ALL = 2, 1


@lru_cache(maxsize=16)
def lived(options: WorldOptions, days: int = LONG) -> tuple[StoreScenario, RunResult]:
    return run_again(options, days)


def run_again(options: WorldOptions, days: int) -> tuple[StoreScenario, RunResult]:
    place = PLACE_WITH_ALL if options.fixed_costs else PLACE
    scenario = world_store(SEED, place, MONDAY, days, options)
    result = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    return scenario, result


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_every_yes_is_a_hidden_row_and_the_store_orders_some_of_them(options: WorldOptions) -> None:
    scenario, result = lived(options)
    rows = result.hidden.hits_again
    office = scenario.back_office
    item_of = {row.variant_id: (row.style_id, row.color) for row in scenario.variants}
    ordered = {(item_of[row.variant_id], row.day) for row in result.observed.purchase_orders}
    assert rows and any(((row.style_id, row.color), row.day) in ordered for row in rows)
    assert all(row.pace > 1 and row.sold > 0 for row in rows)
    # At most one for an item and its season, and only for what this owner takes for seasonal.
    seen = [(row.style_id, row.color, row.season_began) for row in rows]
    assert [row.season_began for row in rows] == [season_begins(office, row) for row in rows]
    assert len(seen) == len(set(seen))
    # Without it there is no such row, and the store lives another life.
    _, without = lived(replace(options, hits_again=False))
    assert without.hidden.hits_again == ()
    assert without.observed.purchase_orders != result.observed.purchase_orders


def season_begins(office: WorldBackOffice, row: HitAgain) -> date:
    begins = office.style_seasons.begins[row.style_id, row.color]
    start, end = season_of(begins, office.style_seasons.rule.season_days, row.day)
    assert start <= row.day <= end
    return start


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_it_adds_up_and_a_shorter_run_is_the_start_of_a_longer_one(options: WorldOptions) -> None:
    scenario, result = lived(options)
    assert reconcile(result.observed, result.hidden) == ()
    the_money_adds_up(result, scenario.source["resolved"]["opening_cash_cents"])
    one, two = (run_again(options, SHORT)[1] for _ in range(2))
    assert one == two and one.hidden.hits_again
    name, last = scenario.store.store_id, MONDAY + (SHORT - 1) * DAY
    rows = [rows_of(run, name, last) for run in (one, result)]
    # A run can only say who came back for a markdown while it lasted.
    for part in rows:
        part["waiting_shoppers"] = [
            replace(row, came_back_day=None) for row in part["waiting_shoppers"]
        ]
    assert rows[0] == rows[1]


def test_a_run_with_the_wishes_survives_the_disk(tmp_path: Path) -> None:
    scenario, result = run_again(ON, SHORT)
    streamed = run_to_disk(
        run_id="run-1", seed=SEED, scenarios=[scenario], root=tmp_path / "a", code_revision="test"
    )
    assert read_hidden(streamed).hits_again == result.hidden.hits_again != ()
    assert read_hidden(streamed) == result.hidden
    assert read_observed(streamed) == result.observed
    saved_whole = write_run(result, tmp_path / "b")
    assert run_fingerprint(streamed) == run_fingerprint(saved_whole)


def test_a_small_world_without_it_is_the_one_it_was(tmp_path: Path) -> None:
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD


def test_no_two_stores_and_no_two_effects_share_its_dice() -> None:
    made = dice.dice_of_stores(SEED, 3, LONG, MONDAY, ALL)
    assert dice.shared_by_stores(made, SEED) == {}
    assert dice.used_in_two_places(made) == {}
    assert any(name.startswith("hits-again-v1/") for names in made for name in names)


def test_nothing_a_store_can_show_tells_of_the_wish(tmp_path: Path) -> None:
    """The store shows what it orders. The setting, the wish and the pace are nowhere."""
    schemas = []
    for number, (name, options) in enumerate((("one", ALL), ("two", ALL_BUT))):
        run_dir = make_dataset(Settings(SEED, 2, LONG, MONDAY, options), name, tmp_path)
        wishes = read_hidden(run_dir).hits_again
        assert bool(wishes) is options.hits_again
        assert (run_dir / "hidden/synthetic_hidden_hits_again.parquet").exists() is bool(wishes)
        exported = export_run(run_dir, tmp_path / f"export-{number}")
        files = [p for top in (run_dir / "observed", exported) for p in top.rglob("*")]
        tables = {}
        for path in (path for path in files if path.is_file()):
            assert "hits" not in path.name
            if path.suffix != ".parquet":
                assert "hits_again" not in path.read_text(encoding="utf-8"), path
                continue
            table = pl.read_parquet(path)
            assert not {"pace", "season_began", "wants_more"} & set(table.columns)
            for column in table.select(pl.col(pl.String)).columns:
                assert not table[column].str.contains("hits.again").any(), (path, column)
            tables[f"{path.is_relative_to(exported)}/{path.name}"] = table.schema
        schemas.append(tables)
        manifest = json.loads((run_dir / "manifest.json").read_text("utf-8"))
        stores = [store["source"] for store in manifest["scenario"]["stores"]]
        assert {store["options"]["hits_again"] for store in stores} == {options.hits_again}
        assert all("hits_again" not in store["resolved"] for store in stores)
    # Which table has rows can differ, and what a table looks like cannot.
    assert schemas[0] and all(
        schemas[0][name] == schemas[1][name] for name in schemas[0].keys() & schemas[1].keys()
    )
    assert not [name for name in FEATURE_ALLOWLIST if "hit" in name or "pace" in name]


SMALL_RUN = ["--seed", "42", "--stores", "1", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_makes_the_same_files_twice(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    arguments = [*SMALL_RUN, "--core-styles", "--careful-refills", "--hits-again"]
    on = parse(arguments)
    assert on.settings.options == ON
    assert on.run_id == default_run_id(on.settings) and "hits-again" in on.run_id
    with pytest.raises(SystemExit):
        parse([*SMALL_RUN, "--hits-again"])
    assert "hits_again is about" in capsys.readouterr().err
    # --check-repeat makes the second one in a fresh Python.
    assert main([*arguments, "--check-repeat", "--out", str(tmp_path)]) == 0
