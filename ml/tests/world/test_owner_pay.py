"""What an owner takes out of the shop to live on (ml/docs/world/OWNER-PAY.md)."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.owner_pay import OwnerPay, home_tonight, owner_pay, pay_tonight

D = date(2026, 1, 5)
RULE = OwnerPay(
    pay_cents=300_000, pay_day=10, minds_the_bills=True, home_every_days=91, cushion_weeks=4.0
)
OWNERS = [owner_pay(seed, f"store-{n}", 1_000_000) for seed in range(20) for n in range(200)]


def test_an_owner_lives_on_what_their_plan_leaves() -> None:
    pays = [owner.pay_cents for owner in OWNERS if owner.pay_cents]
    assert 1 - len(pays) / len(OWNERS) == pytest.approx(0.1, abs=0.02)
    assert 300_000 <= min(pays) < 310_000 and 990_000 < max(pays) <= 1_000_000
    assert mean(pays) == pytest.approx(650_000, abs=10_000)
    assert all(cents % 1000 == 0 for cents in pays)
    # Twice the plan is twice the pay, and a plan that leaves nothing pays nobody.
    assert owner_pay(42, "store-1", 0).pay_cents == owner_pay(42, "store-1", -5e6).pay_cents == 0
    one, two = (owner_pay(42, "store-1", cents).pay_cents for cents in (1e6, 2e6))
    assert one and two == pytest.approx(2 * one, abs=1000)


def test_some_take_the_rest_home_too_and_each_keeps_a_cushion_of_their_own() -> None:
    every = Counter(owner.home_every_days for owner in OWNERS)
    assert every[None] / len(OWNERS) == pytest.approx(0.2, abs=0.02)
    for days in (91, 182, 364):
        assert every[days] / len(OWNERS) == pytest.approx(0.8 / 3, abs=0.03)
    cushions = [owner.cushion_weeks for owner in OWNERS]
    assert 4 <= min(cushions) < 4.1 and 25.9 < max(cushions) <= 26
    assert mean(cushions) == pytest.approx(15, abs=0.3)
    assert {owner.pay_day for owner in OWNERS} == set(range(1, 29))


def test_an_owner_is_the_same_all_run() -> None:
    assert owner_pay(42, "store-1", 1e6) == owner_pay(42, "store-1", 1e6)
    assert owner_pay(42, "store-1", 1e6) != owner_pay(7, "store-1", 1e6)
    with pytest.raises(ValueError, match="missing store"):
        owner_pay(42, " ", 1e6)
    with pytest.raises(ValueError, match="a sum in cents"):
        owner_pay(42, "store-1", float("nan"))


def paid(day: date, cash: int, rule: OwnerPay = RULE, share: float = 1.0) -> int:
    """With 1,000 dollars owed, 200 of them late."""
    return pay_tonight(
        rule, day, cash_cents=cash, late_cents=20_000, owed_cents=100_000, share=share
    )


def test_the_pay_comes_once_a_month_and_only_from_what_is_there() -> None:
    days = [D + timedelta(n) for n in range(365)]
    on = [day for day in days if paid(day, 10**9)]
    assert len(on) == 12 and {day.day for day in on} == {10}
    day = date(2026, 3, 10)
    assert paid(day, 400_000) == paid(day, 400_001) == 300_000
    assert paid(day, 101_234) == 1_234
    assert paid(day, 100_000) == paid(day, -1) == 0


def test_some_look_at_the_balance_and_not_at_the_bills_to_come() -> None:
    day, balance = date(2026, 3, 10), replace(RULE, minds_the_bills=False)
    assert paid(day, 100_000, balance) == 80_000
    assert paid(day, 20_000, balance) == 0
    assert mean(owner.minds_the_bills for owner in OWNERS) == pytest.approx(0.7, abs=0.02)
    with pytest.raises(ValueError, match="impossible pay or bills"):
        pay_tonight(RULE, day, cash_cents=1, late_cents=2, owed_cents=1)


def test_who_cuts_their_pay_gets_that_much_less() -> None:
    day = date(2026, 3, 10)
    assert paid(day, 10**9, share=0.4) == 120_000
    assert paid(day, 10**9, share=0) == 0
    with pytest.raises(ValueError, match="impossible pay or bills"):
        paid(day, 1, share=1.1)


def test_what_is_over_the_cushion_goes_home() -> None:
    def home(days: int, free: int, rule: OwnerPay = RULE) -> int:
        return home_tonight(rule, D, D + timedelta(days), free_cents=free, paid_out_cents=1_300_000)

    # 13,000 dollars in 13 weeks are 1,000 a week, and four of those stay.
    assert home(91, 1_000_000) == 600_000
    assert home(91, 400_000) == home(91, -5) == 0
    assert [n for n in range(365) if home(n, 1_000_000)] == [91, 182, 273, 364]
    assert home(364, 1_000_000, replace(RULE, home_every_days=None)) == 0
    assert home(91, 1_000_000, replace(RULE, cushion_weeks=0.0)) == 1_000_000
    with pytest.raises(ValueError, match="less than nothing"):
        home_tonight(RULE, D, D, free_cents=0, paid_out_cents=-1)


@pytest.mark.parametrize(
    "wrong",
    [
        {"pay_cents": -1},
        {"pay_cents": 1.5},
        {"pay_day": 0},
        {"pay_day": 29},
        {"minds_the_bills": 1},
        {"home_every_days": 90},
        {"cushion_weeks": -1.0},
        {"cushion_weeks": float("inf")},
    ],
)
def test_what_cannot_be_is_refused(wrong: dict[str, object]) -> None:
    with pytest.raises(ValueError, match="impossible pay"):
        replace(RULE, **wrong)
