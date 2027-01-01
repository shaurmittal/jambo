"""An established shop's rent and staff fit what it keeps."""

from dataclasses import replace

import pytest

from jambo_ml.simulate.world.fixed_costs import FixedCosts
from jambo_ml.simulate.world.other_costs import other_costs
from jambo_ml.simulate.world.sound_shops import (
    LEAST,
    LOAN,
    LOST,
    MOST,
    OTHERS,
    sound_costs,
    sound_loan,
)

WEEK = 20_000_00
COSTS = FixedCosts(
    rent_cents=20_000_00,
    rent_day=1,
    wages_cents=15_000_00,
    pay_every=14,
    payday_phase=0,
    set_aside=0.5,
    months_in_bank=1.0,
    own_money_months=1.0,
    patience_days=60,
)


def share(costs: FixedCosts) -> float:
    return (costs.rent_cents * 12 + costs.wages_cents * 365 / 14) / (WEEK * 365 / 7)


def test_no_shop_starts_with_costs_it_could_never_carry() -> None:
    shares = [
        share(sound_costs(42, f"store-{n}", COSTS, week_cents=WEEK, tag_margin=0.5))
        for n in range(300)
    ]
    assert all(LEAST - 0.01 <= one <= MOST + 0.01 for one in shares)
    # Some are close to a loss before anything happens, and most are not.
    losing = sum(one > 0.5 - LOST - OTHERS for one in shares) / 300
    assert 0.05 < losing < 0.3


def test_a_thin_margin_carries_less_rent() -> None:
    thin, wide = (
        share(sound_costs(42, "store-1", COSTS, week_cents=WEEK, tag_margin=margin))
        for margin in (0.4, 0.6)
    )
    assert thin == pytest.approx(wide - 0.2, abs=0.01) or wide == pytest.approx(MOST, abs=0.01)


def test_a_family_that_pays_for_light_on_top_can_pay_less_rent() -> None:
    family = replace(COSTS, wages_cents=0)
    without, on_top = (
        sound_costs(42, "store-1", family, week_cents=WEEK, tag_margin=0.5, on_top_cents=cents)
        for cents in (0, 4_000_00)
    )
    assert without.rent_cents - on_top.rent_cents == pytest.approx(4_000_00, abs=2_000)


def test_a_family_shop_does_not_get_a_dearer_rent_because_it_pays_no_wages() -> None:
    family = replace(COSTS, wages_cents=0, rent_cents=5_000_00)
    assert sound_costs(42, "store-1", family, week_cents=WEEK, tag_margin=0.6) == family


def test_a_loan_is_one_that_a_bank_would_give() -> None:
    a_month = WEEK * 365 / 7 / 12
    with_one = 0
    for n in range(300):
        shop = f"store-{n}"
        drawn = other_costs(42, shop, WEEK * 0.6)
        now = sound_loan(42, shop, drawn, week_cents=WEEK)
        assert bool(now.loan_cents) == bool(drawn.loan_cents)
        assert replace(now, loan_cents=drawn.loan_cents) == drawn
        if now.loan_cents:
            with_one += 1
            assert LOAN[0] - 0.001 <= now.loan_cents / a_month <= LOAN[1] + 0.001
    assert with_one > 80
