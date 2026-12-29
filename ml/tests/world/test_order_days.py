"""Most owners order everything from a brand on one evening. Off, each size has one of its own."""

from collections import Counter, defaultdict
from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.buying import Buyer, Line, plan
from jambo_ml.simulate.world.core_styles import SeasonBuy
from jambo_ml.simulate.world.merchant import Snapshot, Terms, decide
from jambo_ml.simulate.world.order_days import (
    KINDS,
    OrderDays,
    days_until,
    order_days,
    phase_of,
)

D = date(2026, 3, 2)
BEFORE = Buyer(5, 0, 1, 0, adaptive=True)
BY_BRAND = replace(BEFORE, order_days=OrderDays("by brand", 14))
ONE_EVENING = replace(BEFORE, order_days=OrderDays("one evening", 14))
AS_THEY_NOTICE = replace(BEFORE, order_days=OrderDays("as they notice", 14))
BRANDS = [f"brand-{n}" for n in range(6)]


def orders(owner: Buyer, sold: int = 4, days: int = 56) -> dict[tuple[str, int], int]:
    """Lines ordered, by brand and day. Each evening every size is short of what it should have."""
    found: dict[tuple[str, int], int] = Counter()
    brand_of = {f"s/{brand}-{n}/x/8": brand for brand in BRANDS for n in range(10)}
    for n in range(days):
        day = D + timedelta(n)
        lines = [
            Line(Snapshot(vid, day, 0, 0, sold, 0, 10**8, 28), Terms(100), supplier_id=brand)
            for vid, brand in brand_of.items()
        ]
        made = plan(1, "s", day, lines, owner, cash_cents=10**9, due_cents=0, reserved_cents=0)
        for order in made.orders:
            found[brand_of[order.variant_id], n] += 1
    return found


def evenings(found: dict[tuple[str, int], int]) -> dict[str, list[int]]:
    by_brand = defaultdict(list)
    for brand, n in sorted(found):
        by_brand[brand].append(n)
    return by_brand


def test_off_the_sizes_of_a_brand_are_ordered_on_different_evenings() -> None:
    assert BEFORE.order_days is None
    off = orders(BEFORE)
    assert max(off.values()) < 10
    assert all(len(days) > 30 for days in evenings(off).values())
    assert orders(AS_THEY_NOTICE) == off


def test_by_brand_each_brand_gets_one_order_with_everything_in_it() -> None:
    found = orders(BY_BRAND)
    assert set(found.values()) == {10}
    days = evenings(found)
    for own in days.values():
        assert [b - a for a, b in zip(own, own[1:], strict=False)] == [14] * 3
    assert len({own[0] for own in days.values()}) > 1


def test_on_one_evening_all_brands_get_theirs() -> None:
    days = evenings(orders(ONE_EVENING))
    assert len(days) == 6 and len({tuple(own) for own in days.values()}) == 1


def test_what_sells_fast_is_looked_at_every_week_on_the_same_weekday() -> None:
    slow, fast = (evenings(orders(ONE_EVENING, sold))["brand-0"] for sold in (4, 28))
    assert len(slow) == 4 and len(fast) == 8 and set(slow) < set(fast)
    assert {n % 7 for n in fast} == {slow[0] % 7}


def test_an_order_has_to_last_until_the_next_one() -> None:
    evening = D + timedelta(evenings(orders(ONE_EVENING))["brand-0"][0])
    seen = Snapshot("s/a/x/8", evening, 0, 0, 14, 0, 10**8, 28)
    line = Line(seen, Terms(100), supplier_id="b")

    def bought(every: int) -> int:
        owner = replace(BEFORE, adaptive=False, order_days=OrderDays("one evening", every))
        for n in range(every):
            now = replace(line, visible=replace(seen, as_of=evening + timedelta(n)))
            made = plan(
                1, "s", now.visible.as_of, [now], owner,
                cash_cents=10**8, due_cents=0, reserved_cents=0,
            )  # fmt: skip
            if made.orders:
                return made.orders[0].units
        return 0

    # Half a unit a day, for a week's wait and one, two or four weeks more.
    assert [bought(every) for every in (7, 14, 28)] == [7, 11, 18]


def test_a_first_buy_has_to_last_until_the_next_order_too() -> None:
    old = Line(Snapshot("s/a/x/8", D, 99, 0, 56, 0, 10**8, 28), Terms(100), supplier_id="b")
    new = Line(
        Snapshot("s/new/x/8", D, 0, 0, 0, 0, 10**8, 0),
        Terms(100),
        announced_launch=D + timedelta(7),
        supplier_id="b",
    )

    def bought(every: int) -> int:
        owner = replace(BEFORE, first_buy_by_sales=True, order_days=OrderDays("one evening", every))
        made = plan(1, "s", D, [old, new], owner, cash_cents=10**8, due_cents=0, reserved_cents=0)
        return {order.variant_id: order.units for order in made.orders}["s/new/x/8"]

    # Two a day are sold of this size.
    assert bought(28) - bought(7) == 42


@pytest.mark.parametrize("again", [False, True])
def test_what_is_bought_for_a_day_waits_for_the_evening_if_there_is_time(
    again: bool,
) -> None:
    owner = replace(ONE_EVENING, launch_buffer_days=30, first_buy_by_sales=True)
    rule, lead = owner.order_days, Terms(100).lead_days
    phase = phase_of(rule, 1, "s", "b")
    for n in range(14):
        day = D + timedelta(n)
        sells = Line(Snapshot("s/a/x/8", day, 99, 0, 4, 0, 10**8, 28), Terms(100), supplier_id="b")
        later = days_until(rule, phase, day)
        for spare in range(16):
            starts = day + timedelta(lead + spare)
            line = Line(
                Snapshot("s/new/x/8", day, 0, 0, 0, 0, 10**8, 0),
                Terms(100),
                announced_launch=None if again else starts,
                supplier_id="b",
                season=SeasonBuy(starts, 60, 1.0) if again else None,
            )
            made = plan(
                1, "s", day, [sells, line], owner,
                cash_cents=10**8, due_cents=0, reserved_cents=0,
            )  # fmt: skip
            bought = any(order.variant_id == "s/new/x/8" for order in made.orders)
            assert bought == (later == 0 or later > spare)
            off = plan(
                1, "s", day, [sells, line], replace(owner, order_days=None),
                cash_cents=10**8, due_cents=0, reserved_cents=0,
            )  # fmt: skip
            assert any(order.variant_id == "s/new/x/8" for order in off.orders)


def test_each_owner_has_their_own_way() -> None:
    owners = [order_days(seed, f"store-{n}", 7) for seed in range(20) for n in range(200)]
    kinds = Counter(owner.kind for owner in owners)
    for kind, share in KINDS.items():
        assert kinds[kind] / 4000 == pytest.approx(share, abs=0.03)
    assert order_days(42, "store-1", 7) == order_days(42, "store-1", 7)
    assert len({order_days(seed, "store-1", 7) for seed in range(60)}) == 3
    rule = OrderDays("one evening", 7)
    phases = Counter(phase_of(rule, 42, f"store-{n}", "b") for n in range(700))
    assert set(phases) == set(range(7)) and min(phases.values()) > 60
    monthly = OrderDays("one evening", 28)
    assert {phase_of(monthly, 42, f"store-{n}", "b") for n in range(700)} == set(range(28))


def test_the_days_until_an_evening_end_on_an_evening() -> None:
    evenings_of_a = evenings(orders(BY_BRAND))["brand-0"]
    phase = phase_of(BY_BRAND.order_days, 1, "s", "brand-0")
    for n in range(evenings_of_a[-1] + 1):
        later = days_until(BY_BRAND.order_days, phase, D + timedelta(n))
        assert n + later == min(own for own in evenings_of_a if own >= n)


def test_an_owner_keeps_their_own_pace_in_whole_weeks() -> None:
    weeks = {days: order_days(1, "s", days).every_days // 7 for days in range(1, 22)}
    assert [days for days in weeks if weeks[days] == 2] == list(range(11, 18))
    assert set(weeks.values()) == {1, 2, 3} and weeks[1] == 1 and weeks[21] == 3


def test_what_cannot_be_is_refused() -> None:
    for wrong in (("weekly", 7), ("by brand", 0), ("by brand", 10), ("by brand", 7.0)):
        with pytest.raises(ValueError, match="impossible order days"):
            OrderDays(*wrong)
    with pytest.raises(ValueError, match="missing store"):
        order_days(1, "", 7)
    with pytest.raises(ValueError, match="whole days"):
        order_days(1, "s", 0)
    with pytest.raises(ValueError, match="missing supplier"):
        phase_of(OrderDays("by brand", 7), 1, "s", " ")
    with pytest.raises(ValueError, match="invalid buyer policy"):
        replace(BEFORE, order_days=7)
    seen = Snapshot("s/a/x/8", D, 0, 0, 4, 0, 10**8, 28)
    line = Line(seen, Terms(100))
    with pytest.raises(ValueError, match="whom from"):
        plan(1, "s", D, [line], BY_BRAND, cash_cents=1, due_cents=0, reserved_cents=0)
    with pytest.raises(ValueError, match="invalid policy"):
        decide(1, seen, Terms(100), phase=1.0)
