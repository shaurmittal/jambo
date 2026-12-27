"""Guard the budget and the first-buy boundary in the offline carton trial."""

from collections import Counter
from dataclasses import replace
from datetime import date
from importlib.util import find_spec

import pytest
from launch_carton_trial import alternative, choose, initial_sizes, measure

from jambo_ml.simulate.world.buying import Line
from jambo_ml.simulate.world.cartons import CartonOffer
from jambo_ml.simulate.world.merchant import Snapshot, Terms
from jambo_ml.simulate.world.supply import Order

D = date(2026, 1, 5)
TERMS = Terms(100)
OFFER = CartonOffer("s", "maker", (("s/a", 1), ("s/b", 1)), 100, 7, 30, 1)
LINES = (Order("a", "s/a", D, 5, TERMS), Order("b", "s/b", D, 6, TERMS))
RUNTIME = find_spec("jambo_ml.simulate.assembly_buying_rules") is not None


def test_premium_requires_free_cash_and_complete_coverage() -> None:
    assert alternative(OFFER, LINES, "reference", 5000) is None
    assert alternative(OFFER, LINES, "premium", 99) is None
    assert alternative(OFFER, LINES, "premium", 100) == OFFER.quote(6)
    assert alternative(OFFER, LINES[:1], "premium", 5000) is None
    assert alternative(OFFER, (replace(LINES[0], units=4), LINES[1]), "premium", 5000) is None
    with pytest.raises(ValueError):
        alternative(OFFER, LINES, "premium", -1)


def test_rebalance_protects_every_size_and_respects_minimum() -> None:
    assert alternative(OFFER, LINES, "rebalance", 0) == OFFER.quote(5)
    assert alternative(replace(OFFER, minimum_cartons=6), LINES, "rebalance", 5000) is None
    uneven = replace(OFFER, contents=(("s/a", 1), ("s/b", 4)))
    assert alternative(uneven, LINES, "rebalance", 5000) is None
    assert alternative(replace(OFFER, unit_cents=120), LINES, "rebalance", 5000) is None


def test_only_announced_unsold_sizes_without_stock_or_prior_order() -> None:
    visible = Snapshot("s/a", D, 0, 0, 0, 0, 50000)
    line = Line(visible, TERMS, announced_launch=D)
    assert initial_sizes([line]) == {"s/a"}
    assert not initial_sizes([replace(line, launch_ordered=True)])
    assert not initial_sizes([replace(line, announced_launch=None)])
    for field in ("sold_28d", "on_order", "recorded"):
        assert not initial_sizes([replace(line, visible=replace(visible, **{field: 1}))])


@pytest.mark.skipif(not RUNTIME, reason="needs shared simulator")
def test_two_quotes_cannot_spend_the_same_spare_cash() -> None:
    from jambo_ml.simulate.assembly_buying_rules import CartonChoice

    other = replace(OFFER, contents=(("s/c", 1), ("s/d", 1)))
    more = (Order("c", "s/c", D, 5, TERMS), Order("d", "s/d", D, 6, TERMS))
    offers = {v: q for q in (OFFER, other) for v, _ in q.contents}
    incumbent = CartonChoice((), LINES + more, (), 100)
    chosen = choose(incumbent, offers, set(offers), "premium", Counter())
    assert chosen.quotes == (OFFER.quote(6),)
    assert chosen.free_cents == 1200
    assert chosen.orders == more
    assert choose(incumbent, offers, {"s/a", "s/c"}, "premium", Counter()) == incumbent
    adjusted = choose(incumbent, offers, set(offers), "rebalance", Counter())
    assert adjusted.deferred == ("s/b", "s/d")
    assert len(adjusted.quotes) == 2 and not adjusted.orders


@pytest.mark.skipif(not RUNTIME, reason="needs shared simulator")
def test_replay_does_not_carry_over_between_scenarios() -> None:
    original = measure((42, 0, "reference", 7))
    alternate = measure((42, 0, "rebalance", 7))
    assert alternate["added"] > 0 and alternate["extra_cents"] <= 0
    assert original["visits"] == alternate["visits"]
    assert original == measure((42, 0, "reference", 7))


def test_no_silent_mismatches_in_comparison() -> None:
    from launch_carton_trial import MODES
    from summarize_launch_trial import pair

    cases = [
        dict(
            mode=m,
            seed="42",
            index="0",
            currency="USD",
            days="365",
            visits="20",
            requests="10",
            misses="2",
            walks="1",
        )
        for m in MODES
    ]
    assert pair(cases, 1, 365) == pair(reversed(cases), 1, 365)
    for bad in (
        cases[:2],
        cases + cases,
        cases[:2] + [dict(cases[2], currency="CAD")],
        cases[:2] + [dict(cases[2], visits="21")],
        cases[:2] + [dict(cases[2], walks="3")],
    ):
        with pytest.raises(ValueError):
            pair(bad, 1, 365)
    with pytest.raises(ValueError):
        pair(cases, 2, 365)


def test_screen_distinguishes_full_coverage_from_affording_the_minimum() -> None:
    from launch_carton_trial import screen

    from jambo_ml.simulate.world.buying import Plan

    offers = {v: OFFER for v, _ in OFFER.contents}
    plan = Plan(1200, 100, LINES, (), (), ())
    counts = Counter()
    screen(plan, offers, set(offers), counts)
    assert counts == {"launch_groups": 1, "launch_minimum": 1, "launch_10": 1}
    screen(plan, offers, set(), counts)
    assert counts["other_10"] == 1 and counts["other_0"] == 0
    screen(replace(plan, remaining_cents=99), offers, set(offers), counts)
    assert counts["launch_10"] == 1 and counts["launch_minimum"] == 2
