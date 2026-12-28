"""Shoppers who wait for a markdown: who, for how long, and when they come back."""

from collections.abc import Sequence
from dataclasses import replace
from datetime import date, timedelta
from itertools import pairwise
from statistics import mean

import pytest

from jambo_ml.simulate.world.choice import moved_by_a_discount
from jambo_ml.simulate.world.patient_shoppers import (
    PatientDay,
    PatientShoppers,
    Prices,
    Waiting,
    Wish,
    one_day,
    patient_shoppers,
)
from jambo_ml.simulate.world.product import ProductRules
from jambo_ml.simulate.world.shopper import Preferences

D = date(2026, 3, 2)
RULE = PatientShoppers(0.5, 30.0, longest_days=40, least_bps=2000, notices=0.25)
WISHES = [Wish(f"{D}/visit-{n:05d}", f"shoe-{n % 10}") for n in range(4000)]
ALWAYS_ON_SALE = Prices(1.0, D - timedelta(days=1))


def day(
    known: Prices = ALWAYS_ON_SALE,
    wishes: Sequence[Wish] = WISHES,
    discounts: dict[str, int] | None = None,
    rule: PatientShoppers = RULE,
    today: date = D,
    store: str = "store-1",
) -> PatientDay:
    return one_day(42, store, rule, known, today, wishes, discounts or {}, 10)


def who(result: PatientDay) -> set[str]:
    return {one.visit_id for one in result.waits}


def test_a_store_has_one_answer_and_others_have_their_own() -> None:
    assert patient_shoppers(42, "store-1") == patient_shoppers(42, "store-1")
    rules = [patient_shoppers(seed, f"store-{n}") for seed in (42, 7) for n in range(300)]
    assert 0.27 < mean(rule.strength == 0 for rule in rules) < 0.4
    assert all(0 <= rule.strength <= 0.5 and 14 <= rule.half_life_days <= 90 for rule in rules)
    assert all(14 <= rule.longest_days <= 120 for rule in rules)
    assert all(500 <= rule.least_bps <= 3000 and 0.05 <= rule.notices <= 0.5 for rule in rules)
    for name in ("half_life_days", "notices", "least_bps", "longest_days"):
        middle = sorted(getattr(rule, name) for rule in rules)[300]
        high = [getattr(rule, name) > middle for rule in rules if rule.strength > 0.25]
        low = [getattr(rule, name) > middle for rule in rules if rule.strength <= 0.25]
        assert abs(mean(high) - mean(low)) < 0.15, name


def test_nobody_waits_where_nothing_is_ever_marked_down() -> None:
    assert not day(Prices()).waits
    assert not day(rule=replace(RULE, strength=0.0)).waits


def test_as_many_wait_as_the_rule_says() -> None:
    assert len(who(day())) / 4000 == pytest.approx(0.5, abs=0.03)
    some = replace(ALWAYS_ON_SALE, marked=0.4)
    assert len(who(day(some))) / 4000 == pytest.approx(0.2, abs=0.02)


def test_with_fewer_markdowns_nobody_waits_who_did_not_with_more() -> None:
    """The same people face two owners, so what differs is what the owners did."""
    crowds = [who(day(replace(ALWAYS_ON_SALE, marked=part))) for part in (0.1, 0.3, 0.6, 1)]
    for fewer, more in pairwise(crowds):
        assert fewer < more


def test_two_stores_do_not_have_the_same_people_waiting() -> None:
    both = who(day()) & who(day(store="store-2"))
    assert len(both) / 4000 == pytest.approx(0.25, abs=0.03)


def test_who_finds_it_marked_down_or_does_not_mind_the_price_buys_today() -> None:
    result = day(discounts={"shoe-3": 500})
    assert result.waits
    assert "shoe-3" not in {one.variant_id for one in result.waits}
    # The others wait as they did.
    assert set(result.waits) == {w for w in day().waits if w.variant_id != "shoe-3"}
    assert not day(wishes=[replace(wish, moved=False) for wish in WISHES]).waits


def test_who_waits_goes_by_the_prices_up_to_last_night() -> None:
    everything = {f"shoe-{n}": 5000 for n in range(9)}
    assert not day(Prices(), discounts=everything).waits


def test_nobody_waits_longer_than_the_rule_and_some_wait_that_long() -> None:
    days = [(one.until - D).days for one in day().waits]
    assert set(days) == set(range(1, 41))
    assert mean(days) == pytest.approx(20.5, abs=1)


def test_who_waits_comes_for_their_own_shoe_when_enough_is_off() -> None:
    waiting = tuple(Waiting(f"v{n}", f"shoe-{n % 2}", D + timedelta(5)) for n in range(2000))
    known = replace(ALWAYS_ON_SALE, waiting=waiting)

    def comes(**discounts: int) -> tuple[Waiting, ...]:
        deals = {name.replace("_", "-"): bps for name, bps in discounts.items()}
        result = day(known, [], deals)
        # Nobody is lost and nobody is there twice.
        assert set(result.comes) | set(result.tonight.waiting) == set(waiting)
        assert len(result.comes) + len(result.tonight.waiting) == 2000
        return result.comes

    assert not comes()
    assert not comes(shoe_1=1999)
    came = comes(shoe_1=2000)
    assert {one.variant_id for one in came} == {"shoe-1"}
    assert len(came) / 1000 == pytest.approx(0.25, abs=0.04)


def test_a_sale_brings_a_wave_that_gets_smaller() -> None:
    waiting = tuple(Waiting(f"v{n}", "shoe-1", D + timedelta(60)) for n in range(2000))
    known, waves = replace(ALWAYS_ON_SALE, waiting=waiting), []
    for n in range(6):
        result = day(known, [], {"shoe-1": 3000}, today=D + timedelta(n))
        known = result.tonight
        waves.append(len(result.comes))
    # Each evening a quarter of those who are left has noticed.
    for n, wave in enumerate(waves):
        assert wave == pytest.approx(500 * 0.75**n, rel=0.2)


def test_who_waited_too_long_is_gone() -> None:
    known = replace(ALWAYS_ON_SALE, waiting=(Waiting("v", "shoe-1", D),))
    eager = replace(RULE, notices=1.0)
    deal = {"shoe-1": 9000}
    assert [one.visit_id for one in day(known, [], deal, eager).comes] == ["v"]
    late = day(known, [], deal, eager, today=D + timedelta(1))
    assert not late.comes
    assert not late.tonight.waiting


def test_who_starts_to_wait_today_is_there_tomorrow_and_not_today() -> None:
    eager = replace(RULE, notices=1.0)
    result = day(rule=eager)
    assert result.tonight.waiting == result.waits
    assert not result.comes
    tomorrow = day(result.tonight, [], {"shoe-1": 5000}, eager, today=D + timedelta(1))
    assert set(tomorrow.comes) == {one for one in result.waits if one.variant_id == "shoe-1"}


def test_old_markdowns_are_forgotten() -> None:
    known = Prices()
    for n in range(30):
        known = day(known, [], {f"shoe-{i}": 1000 for i in range(4)}, today=D + timedelta(n))
        known = known.tonight
    assert known.marked == pytest.approx(0.2)  # half of the 4 in 10, after one half-life
    # Thirty days on which the store was shut or nothing was marked down halve it again.
    shut = day(known, [], today=D + timedelta(59)).tonight
    assert shut.marked == pytest.approx(0.1)


def test_a_day_that_is_split_or_told_twice_is_refused() -> None:
    with pytest.raises(ValueError, match="in order"):
        day(replace(ALWAYS_ON_SALE, day=D))
    with pytest.raises(ValueError, match="twice"):
        day(wishes=[WISHES[0], WISHES[0]])
    with pytest.raises(ValueError, match="more is marked down"):
        day(discounts={f"shoe-{n}": 500 for n in range(11)})


@pytest.mark.parametrize(
    "wrong",
    [
        {"strength": 1.1},
        {"strength": float("nan")},
        {"half_life_days": 0.0},
        {"longest_days": 0},
        {"longest_days": 2.5},
        {"least_bps": 0},
        {"least_bps": 10_000},
        {"notices": 0.0},
    ],
)
def test_impossible_shoppers_are_refused(wrong: dict[str, float]) -> None:
    with pytest.raises(ValueError, match="impossible"):
        replace(RULE, **wrong)


def test_impossible_names_and_memories_are_refused() -> None:
    with pytest.raises(ValueError, match="store identity"):
        patient_shoppers(42, " ")
    with pytest.raises(ValueError, match="impossible"):
        Prices(1.2)


def test_only_who_is_moved_by_a_discount_has_a_reason_to_wait() -> None:
    cold, warm = Preferences(0.2, 0.0, 0.5, 0.1), Preferences(0.2, 1.0, 0.5, 0.1)
    nothing_works = ProductRules(False, None, "none", 3000)
    deep_ones_work = ProductRules(False, None, "threshold", 3000)
    assert not moved_by_a_discount(cold, None)
    assert moved_by_a_discount(warm, None)
    assert moved_by_a_discount(warm, deep_ones_work)
    assert not moved_by_a_discount(warm, nothing_works)
    assert moved_by_a_discount(replace(warm, comes_for_the_price=True), nothing_works)
