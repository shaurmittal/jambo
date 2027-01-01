"""Energy, insurance and the like: bills of their own that the wages used to hold."""

from statistics import mean

import pytest

from jambo_ml.simulate.world.fixed_costs import FixedCosts
from jambo_ml.simulate.world.overheads import SHARE, WAGES_KEEP, overheads, wages_without

WEEK = 10_000_00
COSTS = FixedCosts(
    rent_cents=3_000_00,
    rent_day=1,
    wages_cents=4_000_00,
    pay_every=14,
    payday_phase=0,
    set_aside=0.5,
    months_in_bank=1.0,
    own_money_months=1.0,
    patience_days=60,
)


def test_shops_differ_within_the_range() -> None:
    month = WEEK * 365 / 7 / 12
    shares = [overheads(42, f"store-{n}", week_cents=WEEK) / month for n in range(400)]
    assert SHARE[0] <= min(shares) + 1e-4
    assert max(shares) <= SHARE[1] + 1e-4
    assert mean(shares) == pytest.approx(sum(SHARE) / 3, abs=0.003)
    with pytest.raises(ValueError, match="missing store identity"):
        overheads(42, "", week_cents=WEEK)


def test_what_is_billed_comes_off_the_wages_and_nothing_else() -> None:
    now = wages_without(COSTS, 1_000_00)
    a_year = (COSTS.wages_cents - now.wages_cents) * 365 / 14
    assert a_year == pytest.approx(12 * 1_000_00, rel=0.001)
    assert now.rent_cents == COSTS.rent_cents


def test_most_of_the_wages_stay_and_a_family_has_none_to_give() -> None:
    assert wages_without(COSTS, 50_000_00).wages_cents == round(COSTS.wages_cents * WAGES_KEEP)
    family = FixedCosts(3_000_00, 1, 0, 14, 0, 0.5, 1.0, 1.0, 60)
    assert wages_without(family, 1_000_00) == family
