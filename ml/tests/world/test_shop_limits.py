"""Shops that are too small or too large are drawn again as other shops."""

from dataclasses import replace
from datetime import date
from statistics import mean

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.shop_limits import (
    AGAIN,
    drawn_again,
    is_left_out,
    largest_year_cents,
    made_to_sell_cents,
    smallest_year_cents,
)
from jambo_ml.simulate.world.shopper import preferences

D = date(2026, 1, 5)
STORE = replace(business(42, 0), currency="USD", weekly_visits=70)
ROWS = catalog(42, STORE, D, 4)
BOTH = {"smallest_shop": True, "largest_shop": True}


def test_the_line_lies_near_120000_dollars_and_each_run_has_its_own() -> None:
    lines = [smallest_year_cents(seed) for seed in range(2000)]
    assert 10_000_000 <= min(lines) < 10_050_000 and 13_950_000 < max(lines) <= 14_000_000
    assert mean(lines) == pytest.approx(12_000_000, rel=0.01)
    assert smallest_year_cents(42) == smallest_year_cents(42) != smallest_year_cents(7)


def test_the_upper_line_lies_between_3_and_5_million() -> None:
    lines = [largest_year_cents(seed) for seed in range(2000)]
    assert 300_000_000 <= min(lines) < 301_000_000 and 499_000_000 < max(lines) <= 500_000_000
    assert mean(lines) == pytest.approx(400_000_000, rel=0.01)
    assert largest_year_cents(42) == largest_year_cents(42) != largest_year_cents(7)


def test_a_shop_is_made_to_sell_what_is_asked_for() -> None:
    price = mean(row.price_cents for row in ROWS)
    # Ten visits a day, and one in five of them asks for something.
    year = made_to_sell_cents(STORE, 0.2, ROWS)
    assert year == pytest.approx(10 * 365 * 0.2 * price)
    busy = replace(STORE, weekly_visits=140)
    assert made_to_sell_cents(busy, 0.2, ROWS) == pytest.approx(2 * year)
    canadian = replace(STORE, currency="CAD")
    assert made_to_sell_cents(canadian, 0.2, ROWS) == pytest.approx(year / 1.4)


def test_the_lines_are_told_in_sales_and_a_shop_sells_seven_of_ten() -> None:
    per_visit = 0.7 * 365 / 7 * 0.2 * mean(row.price_cents for row in ROWS)
    low, high = smallest_year_cents(42) / per_visit, largest_year_cents(42) / per_visit
    for visits, small, large in (
        (int(low), True, False),
        (int(low) + 1, False, False),
        (int(high), False, False),
        (int(high) + 1, False, True),
    ):
        store = replace(STORE, weekly_visits=visits)
        # Each setting works alone, and both together.
        for one, other in ((True, False), (False, True), (True, True), (False, False)):
            out = is_left_out(42, store, 0.2, ROWS, smallest_shop=one, largest_shop=other)
            assert out is ((one and small) or (other and large))


def test_the_lines_move_with_what_a_shop_really_sells() -> None:
    """In the rebuilt world a shop sells half of what it is made for, and a line is in sales."""
    for line, year in (
        ("smallest_shop", smallest_year_cents),
        ("largest_shop", largest_year_cents),
    ):
        per_visit = 365 / 7 * 0.2 * mean(row.price_cents for row in ROWS)
        alone = {"smallest_shop": False, "largest_shop": False, line: True}
        for share in (0.5, 0.7):
            edge = int(year(42) / (per_visit * share))
            out = [
                is_left_out(
                    42, replace(STORE, weekly_visits=visits), 0.2, ROWS, sells=share, **alone
                )
                for visits in (edge, edge + 1)
            ]
            assert out == [line == "smallest_shop", line == "largest_shop"]
    for wrong in (0.0, -0.5, 1.1, float("nan")):
        with pytest.raises(ValueError, match="share of what it is asked for"):
            is_left_out(42, STORE, 0.2, ROWS, sells=wrong, **BOTH)


def test_another_shop_has_another_number_and_the_first_keeps_its_own() -> None:
    assert drawn_again(7, 0) == 7
    assert drawn_again(7, 1) == AGAIN + 7 and drawn_again(7, 2) == 2 * AGAIN + 7
    assert business(42, drawn_again(7, 1)).store_id == "store-1000007"
    for wrong in ((-1, 0), (AGAIN, 0), (1, -1), (True, 0), (1, 1.0)):
        with pytest.raises(ValueError, match="store number"):
            drawn_again(*wrong)


def test_every_place_gets_a_shop_between_the_lines_after_a_few_draws() -> None:
    seed, tries = 11, []
    for index in range(60):
        for times in range(50):
            store = business(seed, drawn_again(index, times))
            rows = catalog(seed, store, D, 6)
            if not is_left_out(seed, store, preferences(seed, store).conversion, rows, **BOTH):
                break
        tries.append(times)
    # Most are not drawn again, and none is drawn for ever.
    assert tries.count(0) > 30 and 0 < sum(tries) < 60 and max(tries) < 10


def test_what_cannot_be_is_refused() -> None:
    with pytest.raises(ValueError, match="opening range"):
        made_to_sell_cents(STORE, 0.2, ())
    with pytest.raises(ValueError, match="opening range"):
        made_to_sell_cents(business(42, 1), 0.2, ROWS)
    for share in (0, 1.1, float("nan")):
        with pytest.raises(ValueError, match="share of the visits"):
            made_to_sell_cents(STORE, share, ROWS)
