"""Whom an owner pays first, and who keeps their boxes (world/pays_first.py)."""

from collections import Counter
from collections.abc import Collection, Mapping
from datetime import date, timedelta
from statistics import median

import pytest

from jambo_ml.simulate.world.pays_first import (
    AS_IT_LIES,
    CASH_AFTER,
    LETS_WAIT_DAYS,
    LOOKS_AHEAD_DAYS,
    MAIN_BRANDS,
    STOP_AFTER_MORE,
    Owed,
    PaysFirst,
    lives_on,
    pays_first,
    trust_of_its_kind,
    waits_tonight,
)
from jambo_ml.simulate.world.supplier_credit import SupplierCredit, supplier_credit

TODAY = date(2026, 3, 10)
RULE = PaysFirst(main_brands=1, looks_ahead_days=14, lets_wait_days=20)


def bill(name: str, cents: int = 100, *, late: int = 0, who: str | None = None) -> Owed:
    return Owed(name, who or f"supplier-{name}", cents, TODAY - timedelta(days=late))


def waits(
    *bills: Owed,
    has: int = 0,
    a_day: float = 0,
    first: Mapping[int, int] | None = None,
    on_time: Collection[str] = (),
) -> set[str]:
    """first: what rent and wages cost, by the days from today."""
    found = waits_tonight(
        RULE,
        TODAY,
        bills,
        on_time=on_time,
        has_cents=has,
        a_day_cents=a_day,
        comes_first={TODAY + timedelta(days=n): cents for n, cents in (first or {}).items()},
    )
    return set(found)


# --- How one owner does it ---


def test_one_owner_in_five_pays_the_pile_as_it_lies() -> None:
    drawn = [pays_first(42, f"store-{n}") for n in range(4000)]
    assert sum(rule is None for rule in drawn) / 4000 == pytest.approx(AS_IT_LIES, abs=0.02)


def test_every_part_of_it_fills_its_range() -> None:
    drawn = [rule for n in range(4000) if (rule := pays_first(7, f"store-{n}")) is not None]
    for name, (low, high) in (
        ("main_brands", MAIN_BRANDS),
        ("looks_ahead_days", LOOKS_AHEAD_DAYS),
        ("lets_wait_days", LETS_WAIT_DAYS),
    ):
        assert set(Counter(getattr(rule, name) for rule in drawn)) == set(range(low, high + 1))


def test_the_same_shop_is_drawn_the_same_and_another_seed_is_not() -> None:
    first = [pays_first(42, f"store-{n}") for n in range(50)]
    assert first == [pays_first(42, f"store-{n}") for n in range(50)]
    assert first != [pays_first(43, f"store-{n}") for n in range(50)]


def test_each_part_has_dice_of_its_own() -> None:
    drawn = [rule for n in range(3000) if (rule := pays_first(11, f"store-{n}")) is not None]
    for one, other in (
        ("looks_ahead_days", "lets_wait_days"),
        ("main_brands", "lets_wait_days"),
        ("main_brands", "looks_ahead_days"),
    ):
        middle = median(getattr(rule, one) for rule in drawn)
        low = [getattr(rule, other) for rule in drawn if getattr(rule, one) < middle]
        high = [getattr(rule, other) for rule in drawn if getattr(rule, one) >= middle]
        if low:
            gap = sum(low) / len(low) - sum(high) / len(high)
            assert abs(gap) < 0.1 * sum(high) / len(high)


@pytest.mark.parametrize("name", ["", "  ", None])
def test_a_shop_needs_a_name(name: str) -> None:
    with pytest.raises(ValueError, match="identity"):
        pays_first(42, name)


@pytest.mark.parametrize("numbers", [(-1, 7, 7), (1, -7, 7), (1, 7, -1), (1.5, 7, 7), (1, True, 7)])
def test_an_impossible_way_to_pay_is_refused(numbers: tuple) -> None:
    with pytest.raises(ValueError, match="impossible way"):
        PaysFirst(*numbers)


# --- The brands the shop lives on ---


def test_a_shop_lives_on_those_it_buys_most_from() -> None:
    plan = {"a": 10, "b": 50, "c": 30}
    assert lives_on(RULE, plan) == {"b"}
    assert lives_on(PaysFirst(2, 14, 20), plan) == {"b", "c"}


def test_it_lives_on_nobody_it_buys_nothing_from() -> None:
    assert lives_on(PaysFirst(2, 14, 20), {"a": 0, "b": 5}) == {"b"}
    assert lives_on(RULE, {}) == frozenset()


def test_two_brands_of_one_size_go_by_their_name_and_not_by_the_order_of_the_list() -> None:
    assert lives_on(RULE, {"b": 5, "a": 5}) == lives_on(RULE, {"a": 5, "b": 5}) == {"a"}


# --- Who waits tonight ---

BIG = {"big"}


def big(cents: int = 100, *, late: int = 0, name: str = "b") -> Owed:
    return bill(name, cents, late=late, who="big")


def test_nobody_waits_while_the_money_covers_all() -> None:
    assert waits(bill("a"), bill("b"), has=200) == set()
    assert waits(bill("a"), bill("b"), has=300, first={3: 100}) == set()


def test_a_small_supplier_waits_for_the_wages_of_friday() -> None:
    """The money for it is there tonight."""
    assert waits(bill("a"), has=150, first={3: 51}) == {"a"}
    assert waits(bill("a"), has=150, first={3: 50}) == set()


def test_one_payday_after_the_other_adds_up() -> None:
    assert waits(bill("a"), has=200, first={1: 51, 3: 50}) == {"a"}
    assert waits(bill("a"), has=200, first={1: 50, 3: 50}) == set()


def test_what_the_shop_takes_until_then_counts() -> None:
    assert waits(bill("a"), has=100, a_day=10, first={3: 31}) == {"a"}
    assert waits(bill("a"), has=100, a_day=10, first={3: 30}) == set()


def test_what_it_takes_after_payday_does_not_help_on_payday() -> None:
    """Over the two weeks there is plenty."""
    assert waits(bill("a"), has=100, a_day=100, first={1: 150}) == {"a"}
    assert waits(bill("a"), has=100, a_day=100, first={2: 150}) == set()


def test_what_is_late_of_the_rent_is_missing_tonight() -> None:
    assert waits(bill("a"), has=150, a_day=100, first={0: 51}) == {"a"}


def test_a_rent_that_is_further_off_than_the_owner_looks_is_not_seen() -> None:
    assert waits(bill("a"), has=100, first={14: 1}) == {"a"}
    assert waits(bill("a"), has=100, first={15: 1}) == set()


def test_a_small_supplier_waits_for_the_bill_of_a_main_brand_that_is_still_to_come() -> None:
    assert waits(bill("a"), big(60, late=-5), has=150, on_time=BIG) == {"a"}
    assert waits(bill("a"), big(50, late=-5), has=150, on_time=BIG) == set()
    assert waits(bill("a"), big(60, late=-15), has=150, on_time=BIG) == set()


def test_a_main_brand_waits_for_nobody_but_the_rent_and_the_wages() -> None:
    assert waits(big(), bill("a", late=5), has=100, on_time=BIG) == {"a"}
    assert waits(big(), has=100, first={3: 1}, on_time=BIG) == {"b"}
    next_week = big(500, late=-7, name="c")
    assert waits(big(), next_week, has=100, on_time=BIG) == set()


def test_after_some_weeks_a_small_one_waits_for_no_brand() -> None:
    soon = big(100, late=-5)
    assert waits(bill("a", late=19), soon, has=100, on_time=BIG) == {"a"}
    assert waits(bill("a", late=20), soon, has=100, on_time=BIG) == set()
    assert waits(bill("a", late=20), has=100, first={3: 1}) == {"a"}


def test_what_has_waited_long_enough_takes_its_money_from_the_younger() -> None:
    assert waits(bill("a", 90, late=25), bill("b", 80, late=1), has=100) == {"b"}
    assert waits(bill("a", 90, late=25), bill("b", 10, late=1), has=100) == set()


def test_a_main_brand_that_is_paid_tonight_is_not_kept_money_for_twice() -> None:
    assert waits(big(), bill("a"), has=200, on_time=BIG) == set()
    assert waits(big(), bill("a"), has=199, on_time=BIG) == {"a"}


def test_two_main_brands_share_what_there_is() -> None:
    old, new = big(80, late=3), big(80, late=1, name="c")
    assert waits(new, old, has=100, on_time=BIG) == {"c"}


def test_the_oldest_gets_the_money_that_is_there() -> None:
    old, new = bill("z", late=5), bill("a", late=1)
    assert waits(new, old, has=150) == waits(old, new, has=150) == {"a"}


def test_one_too_large_waits_and_a_smaller_one_after_it_is_paid() -> None:
    assert waits(bill("a", 500, late=5), bill("b", 80, late=1), has=100) == {"a"}


def test_a_bill_whose_day_has_not_come_is_not_paid_and_does_not_wait() -> None:
    early = bill("a", late=-1)
    assert waits(early) == set()
    assert waits(early, bill("b"), has=100) == set()
    assert waits(big(late=-1), on_time=BIG) == set()


@pytest.mark.parametrize("plan", [{"a_day": float("nan")}, {"first": {2: -1}}])
def test_an_impossible_plan_is_refused(plan: dict) -> None:
    with pytest.raises(ValueError, match="impossible plan"):
        waits(bill("a"), **plan)


# --- How long a brand waits ---


def trust(kind: str, n: int = 3000) -> list[SupplierCredit]:
    names = [f"supplier-{i}" for i in range(n)]
    return [trust_of_its_kind(42, name, supplier_credit(42, name), kind) for name in names]


@pytest.mark.parametrize("kind", ["established", "small"])
def test_the_patience_of_a_kind_fills_its_range(kind: str) -> None:
    drawn = trust(kind)
    days = [rule.cash_after for rule in drawn]
    more = [rule.stop_after - rule.cash_after for rule in drawn]
    assert (min(days), max(days)) == CASH_AFTER[kind]
    assert (min(more), max(more)) == STOP_AFTER_MORE[kind]
    low, high = CASH_AFTER[kind]
    assert median(days) == pytest.approx((low * high) ** 0.5, rel=0.1)


def test_a_large_brand_loses_patience_sooner() -> None:
    large, small = trust("established"), trust("small")
    assert median(r.cash_after for r in large) < median(r.cash_after for r in small) / 2
    assert median(r.stop_after for r in large) < median(r.stop_after for r in small) / 1.5


def test_a_badly_run_brand_is_as_before() -> None:
    assert trust("badly run", 50) == [supplier_credit(42, f"supplier-{i}") for i in range(50)]


def test_only_the_patience_changes() -> None:
    for i, rule in enumerate(trust("established", 50)):
        before = supplier_credit(42, f"supplier-{i}")
        assert (rule.limit_weeks, rule.trust_days) == (before.limit_weeks, before.trust_days)


def test_how_soon_it_stops_says_nothing_about_when_it_wants_cash() -> None:
    drawn = trust("small")
    middle = median(rule.cash_after for rule in drawn)
    more = {True: [], False: []}
    for rule in drawn:
        more[rule.cash_after < middle].append(rule.stop_after - rule.cash_after)
    assert median(more[True]) == pytest.approx(median(more[False]), rel=0.15)
