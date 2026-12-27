from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.buying import Buyer, Line, Plan, plan
from jambo_ml.simulate.world.merchant import Snapshot, Terms

D = date(2026, 1, 1)
P = Buyer(1, 0, 1, 1000)
S = Snapshot("s/a", D, 0, 0, 0, 0, 100000)
A = Line(S, Terms(100, 6, 8, 7), D + timedelta(days=7))
B = replace(A, visible=replace(S, variant_id="s/b"))


def run(*lines: Line, cash: int = 2000) -> Plan:
    return plan(42, "s", D, lines, P, cash_cents=cash, due_cents=200, reserved_cents=300)


def test_shared_cap() -> None:
    p = run(A, B)
    assert p == run(B, A)
    assert p.available_cents == 1350 and p.remaining_cents == 150
    assert len(p.orders) == 1 and p.orders[0].units == 12
    assert p.orders[0].promised == A.announced_launch
    assert p.deferred == ("s/b",)
    assert run(A, cash=-100).orders == ()


def test_launch_state() -> None:
    assert not run(replace(A, launch_ordered=True)).orders
    assert not run(replace(A, announced_launch=D + timedelta(days=8))).orders
    assert not run(replace(A, visible=replace(S, on_order=12))).orders
    assert not run(replace(A, visible=replace(S, budget_cents=100))).orders
    assert run(replace(A, visible=replace(S, recorded=-1))).recounts == ("s/a",)


def test_existing_seller_first() -> None:
    seller = replace(B, announced_launch=None, visible=replace(B.visible, sold_28d=28))
    assert run(A, seller).orders[0].variant_id == "s/b"
    with pytest.raises(ValueError):
        run(A, A)
    for invalid in (
        replace(S, as_of=D + timedelta(days=1)),
        replace(S, variant_id="x/a"),
    ):
        with pytest.raises(ValueError):
            run(replace(A, visible=invalid))


def test_empty_range_competes_after_sales_and_launches() -> None:
    empty = replace(A, announced_launch=None)
    seller = Line(replace(S, variant_id="s/c", sold_28d=1), A.terms)
    p = run(empty, B, seller, cash=3200)
    assert p == run(seller, empty, B, cash=3200)
    assert [o.variant_id for o in p.orders] == ["s/c", "s/b"]
    assert p.deferred == ("s/a",)
    assert p.remaining_cents == 30
    (order,) = run(empty).orders
    assert order.units == 12
    assert not run(replace(empty, visible=replace(S, on_order=1))).orders
    assert not run(replace(empty, visible=replace(S, recorded=1))).orders
    assert not run(replace(empty, visible=replace(S, budget_cents=1199))).orders


def test_expired_sales_recover_without_repeating_unexplained_launch_losses() -> None:
    launch = D - timedelta(days=90)
    first = replace(
        A, announced_launch=launch, launch_ordered=True, visible=replace(S, days_since_sale=90)
    )
    assert not run(first).orders
    sold = replace(first, visible=replace(S, days_since_sale=45))
    assert run(sold).orders[0].units == 12
    assert run(replace(first, launch_ordered=False)).orders[0].units == 12


def test_floor_respects_skips_and_can_be_disabled() -> None:
    empty = replace(A, announced_launch=None)
    for policy in (replace(P, keep_stocked=False), replace(P, skip_probability=1)):
        result = plan(42, "s", D, [empty], policy, cash_cents=5000, due_cents=0, reserved_cents=0)
        assert not result.orders


def test_adjusted_pace_still_respects_incoming_packs_and_shared_budget() -> None:
    snapshot = replace(S, sold_28d=28, in_stock_days_28d=8, recorded=3, on_order=6)
    line = Line(snapshot, A.terms)
    # 28 units of cover less 9 in position rounds up to 4 packs of 6.
    assert run(line).deferred == ("s/a",)
    assert run(line, cash=4000).orders[0].units == 24


def test_launch_buffer_prioritizes_reachable_dates_without_changing_terms() -> None:
    early = replace(B, announced_launch=D + timedelta(days=21))
    late = replace(A, announced_launch=D + timedelta(days=6))
    future = replace(A, announced_launch=D + timedelta(days=22))
    policy = replace(P, launch_buffer_days=14)
    result = plan(42, "s", D, [late, early], policy, cash_cents=1500, due_cents=0, reserved_cents=0)
    (order,) = result.orders
    assert order.variant_id == "s/b" and order.promised == D + timedelta(days=7)
    assert result.deferred == ("s/a",)
    assert not plan(
        42, "s", D, [future], policy, cash_cents=1500, due_cents=0, reserved_cents=0
    ).orders
    with pytest.raises(ValueError):
        replace(P, launch_buffer_days=-1)


def test_corrected_sales_pace_ranks_competing_refills() -> None:
    steady = Line(replace(S, sold_28d=14, in_stock_days_28d=28), A.terms)
    fast = Line(replace(B.visible, sold_28d=7, in_stock_days_28d=7), B.terms)
    assert run(steady, fast).orders[0].variant_id == "s/b"
    control = replace(fast, visible=replace(fast.visible, in_stock_days_28d=None))
    assert run(control, steady).orders[0].variant_id == "s/a"


def test_buffered_refill_preserves_promise_and_cash_limits() -> None:
    from jambo_ml.simulate.world.buying import buyer

    policy = replace(buyer(42, "s"), review_days=1, skip_probability=0, cash_buffer_bps=0)
    row = replace(S, sold_28d=28, recorded=1, on_order=2, observed_lead_days=15)
    line = Line(row, A.terms)
    # 16 + 6 safety - 3 in position = 19, rounded to four packs.
    result = plan(42, "s", D, [line], policy, cash_cents=2700, due_cents=100, reserved_cents=200)
    (order,) = result.orders
    assert order.units == 24 and order.promised == D + timedelta(days=7)
    assert result.remaining_cents == 0
    short = plan(42, "s", D, [line], policy, cash_cents=2699, due_cents=100, reserved_cents=200)
    assert not short.orders and short.deferred == ("s/a",)


def test_allowance_floor_replays_earlier_first_box_policy() -> None:
    row = Line(replace(S, sold_28d=28, observed_lead_days=7), Terms(100))
    policy = replace(P, adaptive=True, allowance_floor=True)

    def units(b: Buyer, line: Line = row) -> int:
        result = plan(42, "s", D, [line], b, cash_cents=5000, due_cents=0, reserved_cents=0)
        (order,) = result.orders
        assert order.promised == D + timedelta(days=7)
        return order.units

    old = replace(P, adaptive=True)
    assert units(old) == 12
    assert units(policy) == 16
    for observed in (None, 10, 16):
        known = replace(row, visible=replace(row.visible, observed_lead_days=observed))
        assert units(policy, known) == units(old, known)
    assert units(P) == units(replace(P, allowance_floor=True)) == 8
    with pytest.raises(ValueError):
        replace(policy, allowance_floor=0)


def test_refill_cap_is_visible_separately_from_shared_cash_deferrals() -> None:
    # The minimum forces two packs, or 1,200 cents. The line cap falls one cent short.
    limited = Line(replace(S, budget_cents=1199), A.terms)
    launch = replace(B, visible=replace(B.visible, budget_cents=0))
    p = run(limited, launch)
    assert not p.orders
    assert p.capped_refills == ("s/a",)
    assert p.deferred == ("s/b",)
    assert p.unfunded == ("s/b", "s/a")
    assert p == run(launch, limited)
    assert p.remaining_cents == p.available_cents
    exact = replace(limited, visible=replace(S, budget_cents=1200))
    assert run(exact).orders[0].units == 12
    assert run(exact).unfunded == ()
    assert run(exact, cash=0).deferred == ("s/a",)
    assert run(exact, cash=0).capped_refills == ()


def test_no_cap_report_for_an_item_the_buyer_would_skip() -> None:
    row = Line(replace(S, budget_cents=0), A.terms)
    for field in ({"recorded": 1}, {"on_order": 1}, {"recorded": -1}):
        assert run(replace(row, visible=replace(row.visible, **field))).unfunded == ()
    skipped = replace(P, skip_probability=1)
    assert not plan(
        42, "s", D, [row], skipped, cash_cents=0, due_cents=0, reserved_cents=0
    ).unfunded


def test_flexible_launch_spreads_minimums_then_adds_whole_packs() -> None:
    policy = replace(P, launch_packs=4, cash_buffer_bps=0, flexible_launch=True)

    def place(cash: int, *lines: Line, rule: Buyer = policy) -> Plan:
        return plan(42, "s", D, lines, rule, cash_cents=cash, due_cents=0, reserved_cents=0)

    # Two packs satisfy the eight-unit minimum. A third and fourth are optional.
    for cash, expected in [
        (1199, []),
        (1200, [12]),
        (1799, [12]),
        (1800, [18]),
        (2400, [12, 12]),
        (2999, [12, 12]),
        (3000, [18, 12]),
        (3600, [24, 12]),
        (4200, [24, 18]),
        (4800, [24, 24]),
    ]:
        p = place(cash, A, B)
        assert p == place(cash, B, A)
        assert [o.units for o in p.orders] == expected
        assert p.remaining_cents == cash - sum(expected) * 100
        assert len({o.order_id for o in p.orders}) == len(expected)
        assert p.deferred == ("s/a", "s/b")[len(expected) :]
    original = replace(policy, flexible_launch=False)
    assert place(4800, A, B) == place(4800, A, B, rule=original)
    assert [o.units for o in place(2400, A, B, rule=original).orders] == [24]


def test_launch_extras_respect_caps_priority_and_previous_orders() -> None:
    capped = replace(A, visible=replace(S, budget_cents=1799))
    late = replace(B, announced_launch=D)
    rule = replace(P, launch_packs=4, cash_buffer_bps=0, flexible_launch=True)

    def buy(*lines: Line, cash: int = 3600) -> Plan:
        return plan(42, "s", D, lines, rule, cash_cents=cash, due_cents=0, reserved_cents=0)

    assert [o.units for o in buy(capped, B).orders] == [12, 24]
    assert [o.units for o in buy(A, late).orders] == [24, 12]
    assert buy(replace(A, launch_ordered=True)).orders == ()
    seller = Line(replace(S, variant_id="s/c", sold_28d=28), A.terms)
    p = buy(A, B, seller, cash=2400)
    assert [o.variant_id for o in p.orders] == ["s/c", "s/a"]
    assert p.deferred == ("s/b",)
    assert buy(seller, cash=1199).orders == ()
    with pytest.raises(ValueError):
        replace(P, flexible_launch=1)


def test_generated_buyer_retains_delivery_allowance() -> None:
    from jambo_ml.simulate.world.buying import buyer

    old = buyer(42, "store-0")
    assert old.allowance_floor is False
    assert buyer(42, "store-0", allowance_floor=True) == replace(old, allowance_floor=True)
