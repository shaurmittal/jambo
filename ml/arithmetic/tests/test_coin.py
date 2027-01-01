"""What the coin says, on a shop made by hand."""

from datetime import date, timedelta

import polars as pl
import pytest

from arithmetic import coin

DAY = date(2026, 6, 1)


def shop(sales: list[tuple[str, int, int]], last: int = 200) -> dict[str, pl.DataFrame]:
    """Shoes a, b and c with ten pairs each. sales: (shoe, days after the coin, pairs)."""
    shoes = ["a", "b", "c"]
    return {
        "store_days": pl.DataFrame({"day": [DAY - timedelta(200), DAY + timedelta(last)]}),
        "catalog": pl.DataFrame({"variant_id": shoes, "style_id": shoes, "color": "red"}),
        "sales": pl.DataFrame(
            [{"variant_id": s, "day": DAY + timedelta(n), "units": u} for s, n, u in sales]
        ),
        "snapshots": pl.DataFrame({"variant_id": shoes, "day": DAY, "recorded_units": 10}),
    }


COINS = pl.DataFrame(
    {
        "style_id": ["a", "b", "c"],
        "color": "red",
        "cut": [True, False, False],
        "markdown_bps": 2000,
        "day": DAY,
    }
)


def test_it_counts_thirteen_weeks_on_each_side() -> None:
    made = shop(
        [("a", 0, 3), ("a", -90, 1), ("a", -91, 9), ("a", 1, 2), ("a", 91, 4), ("a", 92, 9)]
    )
    got = coin.coins_of(made, COINS).filter(pl.col("style_id") == "a").to_dicts()[0]
    assert (got["stock"], got["before"], got["after"]) == (10, 4, 6)


def test_times_as_much_by_coin_and_by_eye() -> None:
    made = shop([("a", -5, 5), ("a", 5, 6), ("b", 5, 3), ("c", 5, 1)])
    # 6 of 10 pairs against 4 of 20. By eye it went from 5 to 6.
    assert coin.times(coin.coins_of(made, COINS)) == (pytest.approx(3), pytest.approx(1.2))


def test_a_coin_near_the_end_says_nothing() -> None:
    assert coin.coins_of(shop([("a", 1, 2)], last=90), COINS).is_empty()
    assert coin.coins_of(shop([("a", 1, 2)], last=91), COINS).height == 3


def test_without_a_shoe_that_kept_its_price_there_is_no_answer() -> None:
    made = shop([("a", -5, 5), ("a", 5, 6)])
    assert coin.times(coin.coins_of(made, COINS.filter("cut"))) is None
