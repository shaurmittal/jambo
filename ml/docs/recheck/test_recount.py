"""Small made-up shops to exercise the counting rules without generator output."""

from datetime import timedelta
from pathlib import Path

import polars as pl
import pytest
from recount import EARLY, END, Count, compare, read_run, summary


def test_definitions(tmp_path: Path) -> None:
    def table(layer: str, name: str, **columns: list) -> None:
        dest = tmp_path / layer
        dest.mkdir(exist_ok=True)
        pl.DataFrame(columns).write_parquet(dest / f"synthetic_{layer}_{name}.parquet")

    table("observed", "stores", store_id=["a", "b", "c"])
    table(
        "observed", "store_days", store_id=["a", "b", "c"], day=[END, END - timedelta(days=1), END]
    )
    table(
        "hidden",
        "outcomes",
        store_id=["a"] * 4,
        first_choice=["x"] * 4,
        fulfilled_variant=[None, "", "y", "x"],
    )
    table("hidden", "stayed_home", store_id=["a"], requests=[2], visits=[7])
    table("observed", "purchase_orders", store_id=["a", "a", "a"], day=[EARLY, EARLY, END])
    table(
        "hidden",
        "deferred_orders",
        store_id=["a", "a", "a"],
        day=[END, END, EARLY + timedelta(days=1)],
    )
    table("observed", "sales", store_id=["a", "a"], units=[5, 2])
    table("observed", "returns", store_id=["a"], units=[3])
    table(
        "observed",
        "snapshots",
        store_id=["a", "a", "a", "b", "c", "c"],
        day=[EARLY, EARLY, END, EARLY, EARLY, END],
        recorded_units=[-7, 5, 10, 6, 2, -1],
    )
    from verify import tally

    counts = read_run(tmp_path)
    assert counts == tally(tmp_path)
    assert counts["a"] == Count(5, 6, 2, 3, False, 7, 5, 10)
    assert counts["b"].closed and counts["b"].growth is None
    assert counts["c"].growth == 0
    report = summary(list(counts.values()))
    assert report["stores"] == 3 and report["median_growth"] == 1 and report["sold"] == 7


def test_strict_boundaries_and_pairs() -> None:
    def shop(n: int, d: int, x: int) -> Count:
        return Count(n, d, x, 10, False, 0, 2, 1)

    assert not shop(3, 10, 10).broken
    assert shop(31, 100, 9).broken
    assert not shop(5, 10, 8).broken
    assert shop(51, 100, 0).broken
    assert shop(0, 0, 0).rate == 0
    assert not Count(4, 10, 0, 0, False, 0, 0, 0).broken
    a = {"a": shop(1, 3, 1), "b": shop(50, 100, 0), "c": shop(1, 4, 0)}
    b = {"c": shop(0, 4, 0), "b": shop(50001, 100000, 0), "a": shop(2, 6, 1)}
    report = compare(a, b)
    assert [report[k] for k in ("more", "fewer", "same")] == [1, 1, 1]
    with pytest.raises(ValueError):
        compare(a, {"a": a["a"]})
