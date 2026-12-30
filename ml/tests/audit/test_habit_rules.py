"""Visible habit rules are usable even when the hidden yardstick is unavailable."""

from datetime import date
from pathlib import Path

import pytest

from jambo_ml.experiments.synthetic_baselines import MIN_DAYS
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit import habits
from jambo_ml.simulate.storage.parquet import run_to_disk
from jambo_ml.simulate.truth import daily_true_demand


def test_rules_only_is_explicit_and_keeps_the_yardstick_guard(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    options = WorldOptions(store_product_rules=True, store_traffic_rules=True, demand_habits=True)
    path = run_to_disk(
        run_id="rules",
        seed=7,
        scenarios=[world_store(7, 1, date(2026, 1, 5), MIN_DAYS, options)],
        root=tmp_path / "runs",
        code_revision="test",
    )
    with pytest.raises(ValueError, match="does not know"):
        habits.measure(path)
    assert habits.main(["--run", str(path), "--rules-only"]) == 0
    out = capsys.readouterr().out
    assert "Hidden yardstick omitted" in out
    assert "knows all but later dice" not in out
    assert all(rule.name in out for rule in habits.RULES)
    assert "one size curve" in out


def test_sizes_use_only_the_store_windows_scored_by_the_backtest(tmp_path: Path) -> None:
    """A store closing mid-window contributes to earlier complete windows only."""
    from dataclasses import replace

    import polars as pl

    from jambo_ml.simulate.audit.tables import Export
    from jambo_ml.simulate.export import export_run

    path = run_to_disk(
        run_id="shortened",
        seed=7,
        scenarios=[world_store(7, i, date(2026, 1, 5), MIN_DAYS, WorldOptions()) for i in (1, 2)],
        root=tmp_path / "runs",
        code_revision="test",
    )
    visible = Export(export_run(path, tmp_path / "observed-only"))
    loaded = habits.load_run(visible.folder, "style_color")
    start = loaded.folds[-1].cutoff
    data = loaded.data.filter((pl.col("store_id") != "store-1") | (pl.col("date") < start))
    shortened = replace(loaded, data=data)
    wanted = daily_true_demand(path, level="variant").select(
        "series_id", "date", wanted=pl.col("first_choice_requests").cast(pl.Float64)
    )
    # The hidden table can still have some requests before the store shuts.
    closing = (pl.col("date") >= start) & pl.col("series_id").str.contains("store-1/")
    assert wanted.filter(closing).height > 0
    partial = wanted.filter(~closing | (pl.col("date") == start)).with_columns(
        wanted=pl.when(closing).then(10000.0).otherwise(pl.col("wanted"))
    )
    reference = habits.score_sizes(visible, shortened, wanted.filter(~closing))
    assert habits.score_sizes(visible, shortened, partial)[
        "four_week_miss"
    ].to_list() == pytest.approx(reference["four_week_miss"].to_list())
    assert not habits.score_sizes(visible, loaded, partial).equals(reference)
