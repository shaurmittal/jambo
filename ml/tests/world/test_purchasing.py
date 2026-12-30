from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.world.merchant import Snapshot, Terms, decide
from jambo_ml.simulate.world.supply import Order, supply

S = Snapshot("store-0/a", date(2026, 1, 1), 2, 1, 28, 1, 12000)
T = Terms(1000, 6, 8, 7)


def test_budget_and_position() -> None:
    for snapshot, expected in [
        (S, 12),
        (replace(S, budget_cents=11999), 0),
        (replace(S, on_order=12), 0),
        (replace(S, recorded=-1), 0),
    ]:
        action = decide(42, snapshot, T, review_days=1, skip_probability=0)
        assert action.order_units == expected
        assert action.recount == (snapshot.recorded < 0)
    assert decide(42, S, T, review_days=1, skip_probability=1).order_units == 0


def test_stale() -> None:
    stale = replace(S, sold_28d=0, days_since_sale=80)
    actions = [decide(i, stale, T, review_days=1, skip_probability=0) for i in range(50)]
    assert all(a.recount and not a.order_units for a in actions)
    assert {a.markdown_bps for a in actions} == {0, 1500, 2500, 4000}


def test_forced_supply_disruption() -> None:
    order = Order("po1", S.variant_id, S.as_of, 12, T)
    early, last = supply(42, order, delay_probability=1, split_probability=1, cancel_probability=1)
    assert order.promised < early.due < last.due
    assert early.received + last.cancelled == 12 and not last.received
    assert early.event_id != last.event_id
    with pytest.raises(ValueError):
        replace(order, units=8)
    with pytest.raises(ValueError):
        replace(order, units=6)


def test_order_conservation() -> None:
    for i in range(300):
        order = Order(str(i), S.variant_id, S.as_of, 12, T)
        events = supply(42, order)
        assert events == supply(42, order)
        assert sum(e.received + e.cancelled for e in events) == order.units
        assert all(e.due >= order.promised for e in events)


@pytest.mark.parametrize(("days", "units"), [(None, 8), (28, 8), (14, 16), (8, 28), (0, 32)])
def test_recorded_availability_adjusts_pace_with_a_cap(days: int | None, units: int) -> None:
    snapshot = replace(S, recorded=0, on_order=0, in_stock_days_28d=days)
    terms = Terms(100)
    assert decide(42, snapshot, terms, review_days=1, skip_probability=0).order_units == units


@pytest.mark.parametrize("days", [-1, 29, True, 3.5])
def test_invalid_recorded_availability(days: int | float) -> None:
    with pytest.raises(ValueError):
        replace(S, in_stock_days_28d=days)


@pytest.mark.parametrize(
    ("sold", "exposure", "quiet", "expected"),
    [
        (28, None, 2, False),
        (28, None, 3, True),
        (7, 28, 7, False),
        (7, 28, 8, True),
        (7, 14, 4, True),
        (3, 0, 4, False),
        (3, 0, 5, True),
        (2, 7, 10, False),
        (0, 28, 27, False),
        (0, 28, 28, True),
    ],
)
def test_recount_uses_visible_pace_even_when_buying_is_skipped(
    sold: int, exposure: int | None, quiet: int, expected: bool
) -> None:
    snapshot = replace(S, sold_28d=sold, in_stock_days_28d=exposure, days_since_sale=quiet)
    action = decide(42, snapshot, T, review_days=1, skip_probability=1)
    assert action.recount is expected
    assert action.order_units == action.markdown_bps == 0
    assert not decide(42, replace(snapshot, recorded=0), T).recount
    assert decide(42, replace(snapshot, recorded=-1), T).recount


@pytest.mark.parametrize(
    ("observed", "units"), [(None, 16), (5, 16), (7, 16), (10, 16), (11, 17), (15, 22)]
)
def test_adaptive_cover_uses_the_longer_of_seen_wait_and_allowance(
    observed: int | None, units: int
) -> None:
    row = replace(S, recorded=0, on_order=0, observed_lead_days=observed)
    terms = Terms(100)
    # One unit per day. A promised week plus a daily review gives 8 without buffers.
    assert decide(42, row, terms, review_days=1, skip_probability=0).order_units == 8
    result = decide(
        42, row, terms, review_days=1, skip_probability=0, adaptive=True, allowance_floor=True
    )
    if observed in (5, 7):
        assert (
            decide(42, row, terms, review_days=1, skip_probability=0, adaptive=True).order_units
            == 12
        )
    assert result.order_units == units


@pytest.mark.parametrize("invalid", [True, 0, -1, 2.5])
def test_invalid_observed_wait(invalid: float) -> None:
    with pytest.raises(ValueError):
        replace(S, observed_lead_days=invalid)


def test_adaptive_reviews_preserve_original_days_and_forced_skips() -> None:
    from datetime import timedelta

    def days(sales: int, adaptive: bool, skip: float = 0) -> set[int]:
        result = set()
        for i in range(28):
            row = replace(
                S,
                as_of=S.as_of + timedelta(days=i),
                recorded=0,
                on_order=0,
                sold_28d=sales,
                days_since_sale=0,
            )
            if decide(
                42, row, Terms(100), review_days=14, skip_probability=skip, adaptive=adaptive
            ).order_units:
                result.add(i)
        return result

    assert days(14, False) < days(14, True)
    assert len(days(14, True)) == 4
    assert days(13, False) == days(13, True)
    assert days(14, True, 0.35) == days(14, True, 0.1)
    assert days(14, True, 1) == set()


@pytest.mark.parametrize("sales", [0, 1, 2])
def test_sparse_history_keeps_the_prior_target(sales: int) -> None:
    row = replace(S, sold_28d=sales, recorded=0, on_order=0, observed_lead_days=45)
    assert decide(42, row, Terms(100), review_days=1, skip_probability=0, adaptive=True) == decide(
        42, row, Terms(100), review_days=1, skip_probability=0
    )
