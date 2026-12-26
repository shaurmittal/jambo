"""Each score, checked against numbers worked out by hand in the comments."""

from datetime import date, timedelta
from math import sqrt

import polars as pl
import pytest

from jambo_ml.metrics import bias, mase, naive_scale, rmsse

CUTOFF = date(2026, 2, 1)


def history(**sales: list[float]) -> pl.DataFrame:
    """Past sales. Each product's list ends on the day before the cut-off."""
    return pl.concat(
        pl.DataFrame(
            {
                "series_id": [name] * len(units),
                "date": [CUTOFF - timedelta(days=len(units) - n) for n in range(len(units))],
                "y": units,
            },
            schema={"series_id": pl.String, "date": pl.Date, "y": pl.Float64},
        )
        for name, units in sales.items()
    )


def predictions(**pairs: list[tuple[float, float]]) -> pl.DataFrame:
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


def by_series(table: pl.DataFrame) -> dict[str, float | None]:
    """Turns a two-column table into {product: value}."""
    return dict(table.rows())


# Boots sold 0, 0, 1, 2, 5. The first two days are before the first sale, so they are ignored.
# The changes that count are 1 to 2 (up 1) and 2 to 5 (up 3).
#   abs:     (1 + 3) / 2         = 2
#   squared: (1*1 + 3*3) / 2     = 5
BOOT = [0.0, 0.0, 1.0, 2.0, 5.0]


# --- The scale: how much sales usually change from one day to the next ---


def test_scale_by_hand() -> None:
    assert by_series(naive_scale(history(boot=BOOT), "abs")) == {"boot": 2.0}
    assert by_series(naive_scale(history(boot=BOOT), "squared")) == {"boot": 5.0}


def test_zeros_before_the_first_sale_make_no_difference() -> None:
    with_zeros = naive_scale(history(boot=[0.0] * 50 + BOOT), "abs")
    without_zeros = naive_scale(history(boot=BOOT[2:]), "abs")
    assert by_series(with_zeros) == by_series(without_zeros) == {"boot": 2.0}


def test_zeros_after_the_first_sale_count() -> None:
    # 4, 0, 0, 4: the changes are 4, 0 and 4, so (4 + 0 + 4) / 3 = 8/3.
    scale = by_series(naive_scale(history(boot=[4.0, 0.0, 0.0, 4.0]), "abs"))
    assert scale["boot"] == pytest.approx(8 / 3)


def test_each_product_has_its_own_scale() -> None:
    # Sandals sold 10 then 14: one change, of 4. The step from the last boot to the first
    # sandal must not be counted as a change.
    past = history(sandal=[10.0, 14.0], boot=BOOT)
    assert naive_scale(past, "abs").rows() == [("boot", 2.0), ("sandal", 4.0)]
    # The order of the rows must not matter either.
    assert naive_scale(past.reverse(), "abs").rows() == [("boot", 2.0), ("sandal", 4.0)]


@pytest.mark.parametrize("kind", ["abs", "squared"])
@pytest.mark.parametrize(
    "units",
    [
        [0.0, 0.0, 0.0],  # never sold
        [0.0, 0.0, 3.0],  # first sale on the last day, so there is no change to measure
        [3.0, 3.0, 3.0],  # sold the same every day, so the average change is 0
    ],
    ids=["never sold", "one day", "no change"],
)
def test_no_scale_when_there_is_no_change_to_measure(units: list[float], kind: str) -> None:
    assert by_series(naive_scale(history(boot=units), kind)) == {"boot": None}


def test_an_unknown_kind_of_scale_is_refused() -> None:
    with pytest.raises(ValueError, match="cubed"):
        naive_scale(history(boot=BOOT), "cubed")


# --- MASE and RMSSE: the size of the errors, compared with that scale ---


def test_mase_by_hand() -> None:
    # Errors of 2 and 4, average 3. The scale is 2, and 3 / 2 = 1.5.
    guess = predictions(boot=[(5, 3), (1, 5)])
    assert by_series(mase(guess, history(boot=BOOT))) == {"boot": 1.5}


def test_rmsse_by_hand() -> None:
    # Errors of 2 and 4. Squared: 4 and 16, average 10. The scale is 5, 10 / 5 = 2,
    # and the square root of 2 is about 1.414.
    guess = predictions(boot=[(5, 3), (1, 5)])
    assert by_series(rmsse(guess, history(boot=BOOT)))["boot"] == pytest.approx(sqrt(2))


def test_a_perfect_forecast_scores_zero() -> None:
    perfect = predictions(boot=[(5, 5), (0, 0), (2, 2)])
    assert by_series(mase(perfect, history(boot=BOOT))) == {"boot": 0.0}
    assert by_series(rmsse(perfect, history(boot=BOOT))) == {"boot": 0.0}
    assert bias(perfect) == 0.0


def test_products_are_scored_separately_and_unscorable_ones_stay_in_the_table() -> None:
    past = history(sandal=[10.0, 14.0], boot=BOOT, clog=[0.0, 0.0])
    guess = predictions(sandal=[(10, 12)], clog=[(1, 0)], boot=[(4, 5)], slipper=[(1, 1)])
    # Boot: error 1, scale 2. Sandal: error 2, scale 4. Clogs never sold, so no scale.
    # Slippers have no history at all.
    expected = [("boot", 0.5), ("clog", None), ("sandal", 0.5), ("slipper", None)]
    assert mase(guess, past).rows() == expected
    # Squared: boot 1 / 5. Sandal 4 / 16, and the square root of 1/4 is 1/2.
    scores = by_series(rmsse(guess, past))
    assert scores["boot"] == pytest.approx(sqrt(1 / 5))
    assert scores["sandal"] == 0.5
    assert scores["clog"] is None
    assert scores["slipper"] is None


# --- Bias: too high or too low overall ---


def test_bias_by_hand() -> None:
    # Sold 5 + 5 = 10, forecast 4 + 3 = 7. (7 - 10) / 10 = -0.3, so 30% too low.
    assert bias(predictions(boot=[(5, 4)], sandal=[(5, 3)])) == pytest.approx(-0.3)


def test_forecasting_double_the_truth_is_a_bias_of_plus_one() -> None:
    assert bias(predictions(boot=[(5, 10), (0, 0), (2, 4)])) == 1.0


def test_too_high_and_too_low_cancel_out() -> None:
    # This is why bias is never read alone: both forecasts are wrong by 5.
    assert bias(predictions(boot=[(5, 10), (5, 0)])) == 0.0


def test_no_bias_when_nothing_sold() -> None:
    assert bias(predictions(boot=[(0, 1), (0, 2)])) is None


# --- Inputs that would give a wrong score without a crash ---


def test_an_empty_forecast_is_refused_rather_than_skipped() -> None:
    # Averages skip empty cells, so a method could leave its worst guesses blank.
    blank = predictions(boot=[(5, 3), (1, 5)]).with_columns(y_hat=pl.lit(None, pl.Float64))
    past = history(boot=BOOT)
    for score in (lambda: mase(blank, past), lambda: rmsse(blank, past), lambda: bias(blank)):
        with pytest.raises(ValueError, match="'y_hat' has 2 empty"):
            score()
