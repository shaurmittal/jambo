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
