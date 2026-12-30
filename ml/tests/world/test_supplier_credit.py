"""Buying on credit, and suppliers who cut it (docs/world/SUPPLIER-CREDIT.md)."""

from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.supplier_credit import (
    LIMIT_WEEKS,
    NO_CREDIT,
    WEEKS_AHEAD,
    SupplierCredit,
    credit_cents,
    sales_of_a_week,
    standing,
    supplier_credit,
    weeks_ahead,
)

DAY = timedelta(days=1)
TODAY = date(2026, 6, 1)
RULE = SupplierCredit(limit_weeks=4.0, cash_after=10, stop_after=30, trust_days=60)


def test_a_late_bill_costs_the_credit_first_and_the_goods_later() -> None:
    def tonight(days_late: int) -> str:
        return standing(RULE, TODAY, oldest_due=TODAY - days_late * DAY, last_late=None)

    assert [tonight(n) for n in (-20, 0, 9, 10, 29, 30, 200)] == [
        "credit",
        "credit",
        "credit",
        "cash",
        "cash",
        "stopped",
        "stopped",
    ]


def test_trust_comes_back_slowly() -> None:
    def tonight(days_ago: int) -> str:
        return standing(RULE, TODAY, oldest_due=None, last_late=TODAY - days_ago * DAY)

    assert [tonight(n) for n in (1, 59, 60, 300)] == ["cash", "cash", "credit", "credit"]
    assert standing(RULE, TODAY, oldest_due=None, last_late=None) == "credit"


def test_the_credit_is_the_smaller_of_what_is_wanted_and_what_is_given() -> None:
    assert credit_cents(3.0, 1000, [2000, 5000]) == 3000
    assert credit_cents(3.0, 1000, [500, 700]) == 1200
    assert credit_cents(3.0, 1000, []) == 0
    # More came back than was sold.
    assert credit_cents(3.0, -400, [500]) == 0
    assert credit_cents(0.0, 1000, [500]) == 0


def test_every_owner_and_supplier_draws_once() -> None:
    weeks = [weeks_ahead(42, f"store-{n}") for n in range(1000)]
    assert weeks == [weeks_ahead(42, f"store-{n}") for n in range(1000)]
    without = sum(value == 0 for value in weeks) / 1000
    assert abs(without - NO_CREDIT) < 0.05
    assert all(WEEKS_AHEAD[0] <= value <= WEEKS_AHEAD[1] for value in weeks if value)
    rules = [supplier_credit(42, f"supplier-{n}") for n in range(1000)]
    assert rules == [supplier_credit(42, f"supplier-{n}") for n in range(1000)]
    assert all(LIMIT_WEEKS[0] <= rule.limit_weeks <= LIMIT_WEEKS[1] for rule in rules)
    assert all(rule.cash_after < rule.stop_after for rule in rules)
    assert len({rule.trust_days for rule in rules}) > 50


@pytest.mark.parametrize(
    "wrong",
    [
        {"limit_weeks": -1.0},
        {"limit_weeks": float("nan")},
        {"cash_after": 0},
        {"stop_after": 10},
        {"trust_days": 0},
    ],
)
def test_impossible_terms_are_refused(wrong: dict[str, float]) -> None:
    right = {"limit_weeks": 4.0, "cash_after": 10, "stop_after": 30, "trust_days": 60}
    with pytest.raises(ValueError, match="impossible supplier credit"):
        SupplierCredit(**right | wrong)


def test_a_week_of_sales_goes_by_the_plan_for_the_days_before_the_run() -> None:
    assert sales_of_a_week(2_800, 28, planned_cents=9_999) == pytest.approx(700)
    assert sales_of_a_week(0, 0, planned_cents=700) == pytest.approx(700)
    # One good day of 380, and 27 of the planned 100.
    assert sales_of_a_week(380, 1, planned_cents=700) == pytest.approx((380 + 2_700) / 4)
    # More refunds than sales is possible.
    assert sales_of_a_week(-280, 28, planned_cents=0) == pytest.approx(-70)
    for days, planned in ((29, 1.0), (-1, 1.0), (1, -1.0), (1, float("inf"))):
        with pytest.raises(ValueError, match="impossible sales"):
            sales_of_a_week(1, days, planned_cents=planned)
