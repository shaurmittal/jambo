"""The rules for cutting history into "what was known" and "what happened next"."""

from datetime import date, timedelta

import polars as pl
import pytest

from jambo_ml.backtest.folds import Fold, make_folds, split_fold


def daily_table(first: date, last: date) -> pl.DataFrame:
    """Two products with one row a day from first to last. The sales numbers do not matter here."""
    days = pl.date_range(first, last, eager=True)
    return pl.concat(
        pl.DataFrame({"series_id": [name] * len(days), "date": days, "y": [1.0] * len(days)})
        for name in ("boot", "sandal")
    )


def test_a_fold_knows_its_dates() -> None:
    # Cut-off Mar 10 with 3 days to forecast: train up to Mar 9, test on Mar 10, 11 and 12.
    fold = Fold(index=0, cutoff=date(2026, 3, 10), horizon=3)
    assert fold.train_end == date(2026, 3, 9)
    assert fold.test_start == date(2026, 3, 10)
    assert fold.test_end == date(2026, 3, 12)


def test_folds_run_oldest_first_and_the_last_one_ends_on_the_last_date() -> None:
    # Working back from Mar 31 in steps of 7: the windows are Mar 25-31, 18-24 and 11-17.
    folds = make_folds(date(2026, 3, 31), horizon=7, n_folds=3)
    assert folds == [
        Fold(index=0, cutoff=date(2026, 3, 11), horizon=7),
        Fold(index=1, cutoff=date(2026, 3, 18), horizon=7),
        Fold(index=2, cutoff=date(2026, 3, 25), horizon=7),
    ]
    assert folds[-1].test_end == date(2026, 3, 31)


def test_the_defaults_are_five_folds_of_28_days() -> None:
    folds = make_folds(date(2026, 12, 31))
    assert len(folds) == 5
    assert {fold.horizon for fold in folds} == {28}


def test_windows_touch_and_do_not_overlap_when_the_step_is_the_horizon() -> None:
    folds = make_folds(date(2026, 12, 31))
    for earlier, later in zip(folds, folds[1:], strict=False):
        assert later.test_start == earlier.test_end + timedelta(days=1)


def test_a_smaller_step_moves_the_cutoff_by_that_many_days() -> None:
    folds = make_folds(date(2026, 3, 31), horizon=7, n_folds=2, step=2)
    # The windows are Mar 25-31 and, two days before, Mar 23-29.
    assert [fold.cutoff for fold in folds] == [date(2026, 3, 23), date(2026, 3, 25)]
    assert [fold.horizon for fold in folds] == [7, 7]


def test_dates_move_by_calendar_days_across_feb_29_2016() -> None:
    # 2016 had a Feb 29. Counting 14 days back from Mar 10: ten in March (1-10), then
    # Feb 29, 28, 27 and 26. So the cut-off is Feb 26. In a normal year it would be Feb 25.
    [fold] = make_folds(date(2016, 3, 10), horizon=14, n_folds=1)
    assert fold.cutoff == date(2016, 2, 26)
    assert fold.test_end == date(2016, 3, 10)

    _, test = split_fold(daily_table(date(2016, 2, 1), date(2016, 3, 20)), fold)
    assert date(2016, 2, 29) in test["date"].to_list()
    assert test["date"].n_unique() == 14
    assert make_folds(date(2015, 3, 10), horizon=14, n_folds=1)[0].cutoff == date(2015, 2, 25)


def test_the_same_inputs_give_the_same_folds() -> None:
    assert make_folds(date(2026, 12, 31)) == make_folds(date(2026, 12, 31))


@pytest.mark.parametrize("setting", ["horizon", "n_folds", "step"])
@pytest.mark.parametrize("value", [0, -1])
def test_settings_below_one_are_refused(setting: str, value: int) -> None:
    with pytest.raises(ValueError, match=setting):
        make_folds(date(2026, 12, 31), **{setting: value})


def test_split_keeps_the_past_and_the_test_window_apart() -> None:
    data = daily_table(date(2026, 1, 1), date(2026, 3, 31))
    # Ten days of data come after the last window, to prove they are left out.
    for fold in make_folds(date(2026, 3, 21), horizon=7, n_folds=3):
        train, test = split_fold(data, fold)
        train_days = set(train["date"])
        test_days = set(test["date"])

        assert train_days.isdisjoint(test_days)
        assert max(train_days) == fold.train_end < fold.cutoff
        assert min(train_days) == date(2026, 1, 1)
        # Exactly the seven days of the window: nothing before it and nothing after it.
        assert test_days == {fold.cutoff + timedelta(days=n) for n in range(7)}
        # Both products are in both parts.
        assert set(train["series_id"]) == set(test["series_id"]) == {"boot", "sandal"}


def test_split_keeps_every_column() -> None:
    data = daily_table(date(2026, 1, 1), date(2026, 1, 31)).with_columns(price=pl.lit(9.5))
    train, test = split_fold(data, make_folds(date(2026, 1, 31), horizon=7, n_folds=1)[0])
    assert train.columns == test.columns == ["series_id", "date", "y", "price"]
