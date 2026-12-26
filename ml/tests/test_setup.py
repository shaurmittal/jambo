"""Proves that the tools are installed and working. Nothing here is about forecasting quality."""

from collections.abc import Callable
from pathlib import Path

import lightgbm as lgb
import numpy as np
import polars as pl
import pytest
from statsforecast import StatsForecast
from statsforecast.models import Naive

import jambo_ml
from jambo_ml.paths import DATA_DIR, ML_ROOT, RESULTS_DIR


def test_package_imports() -> None:
    assert jambo_ml.__doc__


def test_paths_point_at_the_ml_folder() -> None:
    assert (ML_ROOT / "pyproject.toml").is_file()
    assert RESULTS_DIR.is_dir()
    # Only the location is checked: ml/data/ is not in git, so CI does not have it.
    assert ML_ROOT / "data" == DATA_DIR


def test_missing_dataset_skips_the_test(data_path: Callable[[str], Path]) -> None:
    with pytest.raises(pytest.skip.Exception):
        data_path("no-such-dataset")


def test_polars_adds_up_a_column() -> None:
    table = pl.DataFrame({"item": ["boot", "boot", "sandal"], "sold": [2, 3, 1]})
    assert table.filter(pl.col("item") == "boot")["sold"].sum() == 5


def test_lightgbm_gives_the_same_answer_twice() -> None:
    # Made-up numbers. On a Mac this also proves that LightGBM can find libomp.
    rng = np.random.default_rng(seed=7)
    inputs = rng.random((50, 3))
    target = 10 * inputs[:, 0] + rng.random(50)

    def train_and_predict() -> np.ndarray:
        # Each tree looks at a random part of the rows and columns, so the seed matters.
        params = {
            "objective": "regression",
            "min_data_in_leaf": 5,
            "bagging_fraction": 0.7,
            "bagging_freq": 1,
            "feature_fraction": 0.7,
            "seed": 7,
            "deterministic": True,
            "force_row_wise": True,
            "verbosity": -1,
        }
        model = lgb.train(params, lgb.Dataset(inputs, label=target), num_boost_round=20)
        return np.asarray(model.predict(inputs))

    first = train_and_predict()
    assert np.array_equal(first, train_and_predict())
    # It learned something, instead of giving every row the same number.
    assert np.corrcoef(first, target)[0, 1] > 0.9


def test_statsforecast_naive_repeats_the_last_value() -> None:
    sales = pl.DataFrame({"unique_id": ["boot"] * 5, "ds": [1, 2, 3, 4, 5], "y": [3, 1, 4, 1, 6]})
    forecast = StatsForecast(models=[Naive()], freq=1).forecast(df=sales, h=2)
    assert forecast["ds"].to_list() == [6, 7]
    assert forecast["Naive"].to_list() == [6, 6]
