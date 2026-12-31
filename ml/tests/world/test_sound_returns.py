"""Returns on the scale of a shop with a door."""

from statistics import median

from jambo_ml.simulate.world.demand_habits import demand_habits
from jambo_ml.simulate.world.shopper_types import shopper_types
from jambo_ml.simulate.world.sound_returns import return_rule

SHOPS = [f"store-{n}" for n in range(500)]


def test_rates_are_those_of_a_shop_and_differ() -> None:
    rates = [return_rule(42, shop).rate for shop in SHOPS]
    assert 0.02 <= min(rates) < 0.04 and 0.13 < max(rates) <= 0.16
    assert 0.06 < median(rates) < 0.10


def test_nobody_is_paid_after_the_window() -> None:
    for shop in SHOPS[:50]:
        rule = return_rule(42, shop)
        habits = rule.habits(demand_habits(42, shop))
        assert habits.return_days_most <= rule.window_days
        assert habits.late_return_share == 0


def test_returners_bring_back_more_than_others_but_not_most_of_it() -> None:
    for shop in SHOPS[:50]:
        rule = return_rule(42, shop)
        assert rule.rate < rule.types(shopper_types(42, shop)).brings_back <= 0.5
