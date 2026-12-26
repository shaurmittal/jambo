"""WRMSSE, checked against numbers worked out by hand in the comments."""

from collections.abc import Sequence
from datetime import date, timedelta
from math import sqrt

import polars as pl
import pytest

from jambo_ml.metrics import M5_LEVELS, rmsse, wrmsse

CUTOFF = date(2026, 2, 1)

TOTAL = ()
PRODUCT = ("item_id", "store_id")


def history(
    sales: dict[str, list[float]],
    prices: dict[str, float | None | list[float | None]] | None = None,
) -> pl.DataFrame:
    """Past sales. Each product's list ends on the day before the cut-off.

    "boot_A" is the item "boot" in store "A". A price is one number for every day, or a list
    with one per day. Where none is given it is 1, so that revenue equals units sold.
    """
    rows = []
    for name, units in sales.items():
        item, store = name.split("_")
        price = (prices or {}).get(name, 1.0)
        daily = price if isinstance(price, list) else [price] * len(units)
        for n, (y, p) in enumerate(zip(units, daily, strict=True)):
            rows.append((name, CUTOFF - timedelta(days=len(units) - n), y, p, item, store))
    return pl.DataFrame(
        rows,
        schema={
            "series_id": pl.String,
            "date": pl.Date,
            "y": pl.Float64,
            "sell_price": pl.Float64,
            "item_id": pl.String,
            "store_id": pl.String,
        },
        orient="row",
    )


def predictions(pairs: dict[str, list[tuple[float, float]]]) -> pl.DataFrame:
    """For each product, one (what sold, what was forecast) pair per day from the cut-off."""
    return pl.DataFrame(
        [
            (name, CUTOFF + timedelta(days=n), float(y), float(y_hat))
            for name, days in pairs.items()
            for n, (y, y_hat) in enumerate(days)
        ],
        schema={"series_id": pl.String, "date": pl.Date, "y": pl.Float64, "y_hat": pl.Float64},
        orient="row",
    )


# The example most tests start from. Every price is 1.
#   Boot:   changes 1 and 3, scale (1 + 9) / 2 = 5. Revenue 1 + 2 + 5 = 8.
#           Errors 2 and 4: (4 + 16) / 2 = 10. RMSSE sqrt(10 / 5) = sqrt(2).
#   Sandal: one change of 4, scale 16. Revenue 10 + 14 = 24.
#           Errors 4 and 4: 16. RMSSE sqrt(16 / 16) = 1.
#   Weights: 8 / 32 = 1/4 for the boot and 24 / 32 = 3/4 for the sandal.
#   Each product alone: 1/4 * sqrt(2) + 3/4 * 1.
PAST = history({"boot_A": [1, 2, 5], "sandal_A": [10, 14]})
GUESS = predictions({"boot_A": [(5, 3), (1, 5)], "sandal_A": [(10, 14), (10, 6)]})
PRODUCT_SCORE = sqrt(2) / 4 + 3 / 4
# The same, added together. The sandal has no row on the first day, so it counts as 0 there.
#   Totals: 1 + 0 = 1, 2 + 10 = 12, 5 + 14 = 19. Changes 11 and 7: (121 + 49) / 2 = 85.
#   Sold 15 and 11, forecast 17 and 11. Errors 2 and 0: 4 / 2 = 2. RMSSE sqrt(2 / 85).
TOTAL_SCORE = sqrt(2 / 85)


# --- One level at a time ---


def test_each_product_alone_is_the_revenue_weighted_sum_of_rmsse() -> None:
    result = wrmsse(GUESS, PAST, [PRODUCT])
    assert result.score == pytest.approx(PRODUCT_SCORE)
    alone = dict(rmsse(GUESS, PAST).rows())
    assert result.score == pytest.approx(alone["boot_A"] / 4 + alone["sandal_A"] * 3 / 4)


def test_products_are_added_up_and_a_missing_row_counts_as_zero() -> None:
    assert wrmsse(GUESS, PAST, [TOTAL]).score == pytest.approx(TOTAL_SCORE)


def test_opposite_errors_cancel_in_the_total_but_not_per_product() -> None:
    # Boot 1 too high, sandal 1 too low. The total is exactly right.
    # Boot: sqrt(1 / 5). Sandal: sqrt(1 / 16) = 1/4.
    guess = predictions({"boot_A": [(5, 6)], "sandal_A": [(10, 9)]})
    assert wrmsse(guess, PAST, [TOTAL]).score == 0.0
    expected = sqrt(1 / 5) / 4 + 3 / 4 * 1 / 4
    assert wrmsse(guess, PAST, [PRODUCT]).score == pytest.approx(expected)


def test_a_level_adds_up_only_the_products_in_the_same_group() -> None:
    # Store A sells boots 1, 2 and sandals 2, 4: totals 3 and 6, scale 9, revenue 9.
    #   Sold 2 + 4 = 6, forecast 3 + 5 = 8. Error 2. RMSSE sqrt(4 / 9) = 2/3.
    # Store B sells boots 1, 2: scale 1, revenue 3. Error 1. RMSSE 1.
    # Weights 9/12 and 3/12: 3/4 * 2/3 + 1/4 * 1 = 3/4.
    past = history({"boot_A": [1, 2], "sandal_A": [2, 4], "boot_B": [1, 2]})
    guess = predictions({"boot_A": [(2, 3)], "sandal_A": [(4, 5)], "boot_B": [(2, 3)]})
    result = wrmsse(guess, past, [("store_id",)])
    assert result.score == pytest.approx(3 / 4)
    assert result.per_level["n_groups"].to_list() == [2]


# --- Several levels ---


def test_two_levels_are_averaged_and_each_counts_the_same() -> None:
    result = wrmsse(GUESS, PAST, [TOTAL, PRODUCT])
    assert result.score == pytest.approx((TOTAL_SCORE + PRODUCT_SCORE) / 2)
    assert result.per_level.columns == ["level", "n_groups", "n_unscored", "score"]
    assert result.per_level.rows() == [
        ("total", 1, 0, pytest.approx(TOTAL_SCORE)),
        ("item_id+store_id", 2, 0, pytest.approx(PRODUCT_SCORE)),
    ]


def test_the_example_in_the_m5_guide() -> None:
    # The M5 Competitors Guide (page 8) works through two products with sales of $10 and $12
    # and RMSSEs of 0.8 and 0.7, and their total. Its total has an RMSSE of 0.77. Ours comes
    # out at 0.75, because the guide does not give the sales behind its number.
    #   A: 2, 3 at $2 = $10. Scale 1, error 0.8.
    #   B: 1, 2 at $4 = $12. Scale 1, error 0.7.
    #   Total: 3, 5. Scale 4, error 1.5. RMSSE 1.5 / 2 = 0.75.
    past = history({"a_WI": [2, 3], "b_WI": [1, 2]}, prices={"a_WI": 2.0, "b_WI": 4.0})
    guess = predictions({"a_WI": [(1, 1.8)], "b_WI": [(1, 1.7)]})
    expected = 0.8 * 10 / 22 / 2 + 0.7 * 12 / 22 / 2 + 0.75 / 2
    assert wrmsse(guess, past, [PRODUCT, TOTAL]).score == pytest.approx(expected)


def test_a_perfect_forecast_scores_zero() -> None:
    perfect = GUESS.with_columns(y_hat=pl.col("y"))
    result = wrmsse(perfect, PAST, [TOTAL, ("store_id",), PRODUCT])
    assert result.score == 0.0
    assert result.per_level["score"].to_list() == [0.0, 0.0, 0.0]


def test_the_order_of_the_rows_does_not_matter() -> None:
    levels = [TOTAL, PRODUCT]
    shuffled = wrmsse(GUESS.reverse(), PAST.reverse(), levels)
    assert shuffled.score == pytest.approx(wrmsse(GUESS, PAST, levels).score)


def test_the_twelve_m5_levels() -> None:
    # Table 1 of the M5 Competitors Guide, in its order.
    assert M5_LEVELS == (
        (),
        ("state_id",),
        ("store_id",),
        ("cat_id",),
        ("dept_id",),
        ("state_id", "cat_id"),
        ("state_id", "dept_id"),
        ("store_id", "cat_id"),
        ("store_id", "dept_id"),
        ("item_id",),
        ("item_id", "state_id"),
        ("item_id", "store_id"),
    )


# --- The weights: revenue in the last 28 days before the cut-off ---


def boot_weight(
    boot: Sequence[float] = (1, 1),
    sandal: Sequence[float] = (0, 1),
    boot_price: Sequence[float] = (1, 1),
    weight_days: int = 28,
) -> float:
    """The boot's weight, for sales 29 and 28 days before the cut-off and none since.

    The sandal is forecast perfectly, so the score is the boot's weight times its RMSSE.
    """
    quiet = [0.0] * 27
    past = history(
        {"boot_A": [*boot, *quiet], "sandal_A": [*sandal, *quiet]},
        prices={"boot_A": [*boot_price, *[1.0] * 27]},
    )
    guess = predictions({"boot_A": [(0, 1)], "sandal_A": [(0, 0)]})
    score = wrmsse(guess, past, [PRODUCT], weight_days=weight_days).score
    return score / dict(rmsse(guess, past).rows())["boot_A"]


def test_only_the_last_28_days_set_the_weights() -> None:
    # 28 days before: one boot and one sandal at 1 each, so half and half.
    assert boot_weight() == pytest.approx(1 / 2)
    # 29 days before is too old to matter, whether the price or the sales change.
    assert boot_weight(boot_price=(100, 1)) == pytest.approx(1 / 2)
    assert boot_weight(sandal=(5, 1)) == pytest.approx(1 / 2)
    # 28 days before counts. Boot 1 * 3 = 3 against 1. Then boot 1 against sandals 3 * 1 = 3.
    assert boot_weight(boot_price=(1, 3)) == pytest.approx(3 / 4)
    assert boot_weight(sandal=(0, 3)) == pytest.approx(1 / 4)


def test_the_number_of_weight_days_can_be_changed() -> None:
    # With 29 days the older boot counts too: 2 boots against 1 sandal.
    assert boot_weight(weight_days=29) == pytest.approx(2 / 3)
    with pytest.raises(ValueError, match="weight_days"):
        boot_weight(weight_days=0)


def test_a_missing_price_gives_no_revenue() -> None:
    # The boot loses its weight, so only the sandal's RMSSE of 1 is left.
    past = history({"boot_A": [1, 2, 5], "sandal_A": [10, 14]}, prices={"boot_A": None})
    assert wrmsse(GUESS, past, [PRODUCT]).score == pytest.approx(1.0)
    # Without a price on the last day only, the boot has 1 + 2 = 3 against 24.
    past = history({"boot_A": [1, 2, 5], "sandal_A": [10, 14]}, prices={"boot_A": [1, 1, None]})
    assert wrmsse(GUESS, past, [PRODUCT]).score == pytest.approx(3 / 27 * sqrt(2) + 24 / 27)


def test_the_weights_in_a_level_add_up_to_one() -> None:
    # Three products with uneven revenue and an RMSSE of 1/2 each. Whatever the weights are,
    # if they add up to 1 the score is 1/2.
    #   Boot: scale 4, error 1. Sandal: scale 16, error 2. Clog: scale 36, error 3.
    past = history(
        {"boot_A": [1, 3], "sandal_A": [10, 14], "clog_A": [1, 7]},
        prices={"boot_A": 90.0, "sandal_A": 0.5, "clog_A": 7.25},
    )
    guess = predictions({"boot_A": [(2, 3)], "sandal_A": [(9, 7)], "clog_A": [(4, 7)]})
    assert wrmsse(guess, past, [PRODUCT]).score == pytest.approx(1 / 2)


# --- The scale: how much a group's own total used to change from day to day ---


def test_a_groups_scale_starts_on_its_first_day_with_a_sale() -> None:
    # Totals 0, 0, 1, 3, 8. From the first sale on, the changes are 2 and 5:
    # (4 + 25) / 2 = 14.5. Error 1, so sqrt(1 / 14.5).
    past = history({"boot_A": [0, 0, 0, 2, 3], "sandal_A": [0, 0, 1, 1, 5]})
    guess = predictions({"boot_A": [(3, 4)], "sandal_A": [(5, 5)]})
    assert wrmsse(guess, past, [TOTAL]).score == pytest.approx(sqrt(1 / 14.5))


def test_days_when_no_product_of_a_group_has_a_row_count_as_zero() -> None:
    # The boot has rows 6 and 5 days before the cut-off, the clog 2 and 1 days before.
    # Totals 4, 4, 0, 0, 3, 3. Changes 0, 4, 0, 3, 0: (16 + 9) / 5 = 5. Error 1.
    past = history({"boot_A": [4, 4, 0, 0, 0, 0], "clog_A": [3, 3]})
    past = past.filter((pl.col("series_id") == "clog_A") | (pl.col("y") > 0))
    guess = predictions({"boot_A": [(0, 1)], "clog_A": [(3, 3)]})
    assert wrmsse(guess, past, [TOTAL]).score == pytest.approx(sqrt(1 / 5))


# --- Groups that cannot be scored ---


def test_a_group_without_a_scale_is_left_out_and_its_weight_shared() -> None:
    # Clogs sold 8 every day: no change, so no scale. With their revenue of 24 the weights
    # would be 8, 24 and 24 out of 56. Without them they are 1/4 and 3/4 again.
    clogs = history({"clog_A": [8, 8, 8]})
    guess = pl.concat([GUESS, predictions({"clog_A": [(8, 0), (8, 0)]})])
    result = wrmsse(guess, pl.concat([PAST, clogs]), [PRODUCT])
    assert result.per_level.rows() == [("item_id+store_id", 3, 1, pytest.approx(PRODUCT_SCORE))]


def test_a_level_with_no_group_to_score_is_refused() -> None:
    flat = history({"boot_A": [2, 2], "sandal_A": [3, 3]})
    with pytest.raises(ValueError, match="item_id\\+store_id"):
        wrmsse(GUESS, flat, [PRODUCT])
    # The boot can be scored but earned nothing, so there is no weight to share out.
    past = history({"boot_A": [1, 2], "sandal_A": [3, 3]}, prices={"boot_A": 0.0})
    with pytest.raises(ValueError, match="item_id\\+store_id"):
        wrmsse(GUESS, past, [PRODUCT])


@pytest.mark.parametrize("price", [0.0, None])
def test_no_revenue_at_all_is_refused(price: float | None) -> None:
    past = history(
        {"boot_A": [1, 2, 5], "sandal_A": [10, 14]}, prices={"boot_A": price, "sandal_A": price}
    )
    with pytest.raises(ValueError, match="revenue"):
        wrmsse(GUESS, past, [PRODUCT])


# --- Which products take part ---


def test_a_product_that_was_not_forecast_is_left_out_everywhere() -> None:
    # Its sales in the test days are unknown, so adding its past to a total would compare a
    # total with it to a total without it.
    clogs = history({"clog_A": [50, 0, 90]})
    with_clogs = wrmsse(GUESS, pl.concat([PAST, clogs]), [TOTAL, PRODUCT])
    assert with_clogs.per_level.equals(wrmsse(GUESS, PAST, [TOTAL, PRODUCT]).per_level)


def test_a_forecast_for_an_unknown_product_is_refused() -> None:
    guess = pl.concat([GUESS, predictions({"slipper_A": [(1, 1)]})])
    with pytest.raises(ValueError, match="slipper_A"):
        wrmsse(guess, PAST, [PRODUCT])


# --- Inputs that would give a wrong score without a crash ---


def test_missing_columns_are_refused() -> None:
    with pytest.raises(ValueError, match="'dept_id'"):
        wrmsse(GUESS, PAST, [TOTAL, ("store_id", "dept_id")])
    with pytest.raises(ValueError, match="'sell_price'"):
        wrmsse(GUESS, PAST.drop("sell_price"), [PRODUCT])
    with pytest.raises(ValueError, match="'y_hat'"):
        wrmsse(GUESS.drop("y_hat"), PAST, [PRODUCT])
    renamed = PAST.rename({"sell_price": "price"})
    assert wrmsse(GUESS, renamed, [PRODUCT], price_col="price").score == pytest.approx(
        PRODUCT_SCORE
    )


def test_no_levels_or_no_forecasts_is_refused() -> None:
    with pytest.raises(ValueError, match="level"):
        wrmsse(GUESS, PAST, [])
    with pytest.raises(ValueError, match="empty"):
        wrmsse(GUESS.clear(), PAST, [PRODUCT])


def test_history_from_the_forecast_days_is_refused() -> None:
    # Those days are what we are testing on, so they may not set the scale or the weights.
    late = PAST.with_columns(pl.col("date") + timedelta(days=1))
    with pytest.raises(ValueError, match="2026-02-01"):
        wrmsse(GUESS, late, [PRODUCT])


def test_a_product_that_changes_group_is_refused() -> None:
    moved = PAST.with_columns(
        store_id=pl.when(pl.col("y") == 5).then(pl.lit("B")).otherwise(pl.col("store_id"))
    )
    with pytest.raises(ValueError, match="boot_A"):
        wrmsse(GUESS, moved, [("store_id",)])


def test_an_empty_group_name_is_refused() -> None:
    blank = PAST.with_columns(store_id=pl.lit(None, pl.String))
    with pytest.raises(ValueError, match="'store_id'"):
        wrmsse(GUESS, blank, [("store_id",)])
