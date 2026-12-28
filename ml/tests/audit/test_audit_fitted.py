"""A planted side door has to raise the score, and a column of noise must not."""

import numpy as np
import polars as pl
import pytest

from jambo_ml.simulate.audit.fitted import _with_and_without


@pytest.fixture(scope="module")
def rows() -> pl.DataFrame:
    """Six stores in which stock says something about the answer, and `number` says it all."""
    rng = np.random.default_rng(0)
    stock = rng.integers(0, 5, 3000)
    answer = (rng.random(3000) < 0.1 + 0.15 * stock).astype(int)
    return pl.DataFrame(
        {
            "store_id": [f"store-{i % 6}" for i in range(3000)],
            "stock": stock,
            "number": answer * 7 + rng.integers(0, 3, 3000),
            "noise": rng.random(3000),
            "answer": answer,
        }
    )


def test_a_planted_door_leaks_and_noise_holds(rows: pl.DataFrame) -> None:
    doors = {"planted": ("number", "noise"), "noise": ("noise",)}
    planted, noise = _with_and_without(rows, ("stock",), doors, "?")
    assert planted.score == pytest.approx(1.0)
    assert 0.6 < planted.honest < 0.8
    assert planted.verdict == "leaks"
    assert noise.verdict == "holds"


def test_one_store_or_one_answer_is_nothing_to_test(rows: pl.DataFrame) -> None:
    alone = rows.filter(pl.col("store_id") == "store-0")
    same = rows.with_columns(answer=pl.lit(1))
    for few in (alone, same):
        (result,) = _with_and_without(few, ("stock",), {"noise": ("noise",)}, "?")
        assert result.verdict == "nothing to test"


def test_the_average_of_the_shuffles_decides(
    rows: pl.DataFrame, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The fit with the clue, and then the five shuffles. The first alone would be a leak.
    scores = iter([0.80, 0.78, 0.80, 0.80, 0.81, 0.81])
    monkeypatch.setattr("jambo_ml.simulate.audit.fitted._fit", lambda *_: next(scores))
    (result,) = _with_and_without(rows, ("stock",), {"noise": ("noise",)}, "?")
    assert result.honest == pytest.approx(0.80)
    assert result.verdict == "holds"
    assert "1 x 3,000 rows" in result.detail
    assert next(scores, None) is None


@pytest.mark.parametrize(("others", "verdict"), [(0.0, "holds"), (0.02, "leaks")])
def test_the_average_of_the_samples_decides_and_each_is_told(
    rows: pl.DataFrame, monkeypatch: pytest.MonkeyPatch, others: float, verdict: str
) -> None:
    """One sample of four is 0.02 ahead. That is a leak only if the others are ahead too."""
    monkeypatch.setattr("jambo_ml.simulate.audit.fitted._MOST_ROWS", 500)
    first = rows.sample(500, seed=0)["noise"].to_list()

    def ahead(sample: pl.DataFrame, columns: list[str], extra: tuple[str]) -> tuple:
        lead = 0.02 if sample["noise"].to_list() == first else others
        return 0.8 + lead, [0.8] * 5

    monkeypatch.setattr("jambo_ml.simulate.audit.fitted._real_and_shuffled", ahead)
    (result,) = _with_and_without(rows, ("stock",), {"noise": ("noise",)}, "?")
    assert result.verdict == verdict
    assert "4 x 500 rows" in result.detail
    assert f"Ahead by sample: +0.0200, {others:+.4f}, " in result.detail
