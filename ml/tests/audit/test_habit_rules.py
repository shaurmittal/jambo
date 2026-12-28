"""Visible habit rules are usable even when the hidden yardstick is unavailable."""

from datetime import date
from pathlib import Path

import pytest

from jambo_ml.experiments.synthetic_baselines import MIN_DAYS
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit import habits
from jambo_ml.simulate.storage.parquet import run_to_disk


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
