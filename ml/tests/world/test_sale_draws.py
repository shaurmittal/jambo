"""A sale that can be seen from the street (sale_draws.py)."""

from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world import sale_draws as at

RULE = at.SaleDraws(draws=0.1, clearance=0.5, taken=0.5)
DAY = date(2026, 7, 15)


def shop(on_offer: int, off: float = 2000, over: bool = False) -> dict[object, tuple[float, bool]]:
    return {n: (off if n < on_offer else 0.0, over) for n in range(20)}


def test_the_wider_the_sale_the_more_come_and_nobody_notices_two_shoes() -> None:
    assert at.more_come(RULE, {}) == at.more_come(RULE, shop(0)) == at.more_come(RULE, shop(2)) == 0
    assert at.more_come(RULE, shop(10)) == pytest.approx(0.05)
    assert at.more_come(RULE, shop(20)) == pytest.approx(0.1)


def test_half_off_draws_no_more_than_thirty_and_clearance_draws_less() -> None:
    assert at.more_come(RULE, shop(20, 3000)) == at.more_come(RULE, shop(20, 5000))
    assert at.more_come(RULE, shop(20, over=True)) == pytest.approx(0.05)


def test_part_of_them_would_have_come_later() -> None:
    more = {DAY: 0.28}
    days = [DAY + timedelta(days=n) for n in range(-5, 40)]
    comes = {day: at.share_that_comes_for_it(RULE, more, day) for day in days}
    assert comes[DAY] == pytest.approx(1.28)
    assert comes[DAY - timedelta(days=1)] == comes[DAY + timedelta(days=29)] == 1
    assert comes[DAY + timedelta(days=28)] == pytest.approx(0.995)
    assert sum(comes.values()) - len(days) == pytest.approx(0.28 * (1 - RULE.taken))


def test_what_shops_draw() -> None:
    drawn = [at.sale_draws(42, f"store-{n}") for n in range(2000)]
    assert drawn[0] == at.sale_draws(42, "store-0") != at.sale_draws(43, "store-0")
    assert mean(rule.draws for rule in drawn) == pytest.approx(0.15, abs=0.01)
    assert all(0 <= rule.draws <= 0.35 for rule in drawn)


def test_what_cannot_be() -> None:
    with pytest.raises(ValueError, match="identity"):
        at.sale_draws(42, " ")
    with pytest.raises(ValueError, match="impossible"):
        at.SaleDraws(0.1, 1.5, 0.5)
