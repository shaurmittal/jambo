"""A planted side door has to raise the score, and a column of noise must not."""

from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import polars as pl
import pytest
from audit_fixture import a_quiet_week, at, row, write_export, write_truth

from jambo_ml.simulate.audit.fitted import _with_and_without, empty_shelf_days
from jambo_ml.simulate.audit.tables import Export, Truth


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


def test_a_shoe_that_was_not_on_the_wall_is_what_they_had_wanted(tmp_path: Path) -> None:
    asked = pl.DataFrame(
        {
            "store_id": ["store-0"] * 2,
            "event_id": ["v-1", "v-2"],
            "at": [datetime(2026, 1, 5, 20, tzinfo=UTC)] * 2,
            "first_choice": ["b", "b"],
            "fulfilled_variant": ["b", "b"],
        }
    )
    wall = pl.DataFrame(
        {
            "store_id": ["store-0"] * 2,
            "event_id": ["v-1", "v-3"],
            "at": [datetime(2026, 1, 5, 20, tzinfo=UTC)] * 2,
            "wanted": ["a", "c"],
            "asked_for": ["b", None],
        }
    )
    folder = write_truth(tmp_path / "wall", {"outcomes": asked, "not_on_the_wall": wall})
    rows = Truth(folder).wishes().select("event_id", "wanted", "first_choice", "fulfilled_variant")
    assert rows.rows() == [("v-1", "a", "b", "b"), ("v-2", "b", "b", "b"), ("v-3", "c", None, None)]
    plain = Truth(write_truth(tmp_path / "plain", {"outcomes": asked})).wishes()
    assert plain["wanted"].to_list() == ["b", "b"]


def test_a_cost_and_a_price_are_those_of_the_day(tmp_path: Path) -> None:
    """After a rise an ordinary order costs what is on the new list, and not more than the list."""
    week = a_quiet_week()
    shoe = {"variant_id": "store-0/style-0/black/8"}
    week["price_list_changes"] = [row(16, at(1), **shoe, cost_cents=1050, list_price_cents=2625)]
    for snapshot in week["snapshots"]:
        snapshot["recorded_units"] = 0
    later = week["purchase_orders"][0] | {"order_id": "o2", "unit_cost_cents": 1050}
    week["purchase_orders"].append(later | row(17, at(1, 8)))
    days = empty_shelf_days(Export(write_export(tmp_path / "export", week)))
    assert days["list_price_cents"].to_list() == [2500, 2625]
    assert days["cost_against_list"].to_list() == [1.0, 1.0]
