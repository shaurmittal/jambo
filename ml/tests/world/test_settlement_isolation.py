"""Guard demand history against direct use of supplier settlements."""

from importlib.util import find_spec
from pathlib import Path

import pytest
from launch_carton_trial import SWITCHES


@pytest.mark.skipif(find_spec("jambo_ml.simulate.generate") is None, reason="needs shared runtime")
def test_sales_histories_are_unchanged_without_finance_tables(tmp_path: Path) -> None:
    import polars as pl

    from jambo_ml.experiments.synthetic_baselines import load_run
    from jambo_ml.simulate import generate
    from jambo_ml.simulate.assembly import WorldOptions
    from jambo_ml.simulate.export import export_run

    switches = ["--" + key.replace("_", "-") for key in SWITCHES]
    if hasattr(WorldOptions(), "flat_weekends_27"):
        switches.append("--flat-weekends-27")
    folder = tmp_path / "runs"
    args = [
        "--seed",
        "42",
        "--stores",
        "2",
        "--days",
        "262",
        "--first-day",
        "2026-01-05",
        "--out",
        str(folder),
        "--run-id",
        "finance",
    ]
    assert generate.main([*args, *switches]) == 0
    run = folder / "finance"
    full = export_run(run, tmp_path / "full")
    # Only this temporary generated fixture is modified. Keep the schema and
    # export again so the redacted tables have their own valid fingerprint.
    for name in ("postings", "cash"):
        path = run / "observed" / f"synthetic_observed_{name}.parquet"
        frame = pl.read_parquet(path)
        assert frame.height
        if name == "postings":
            assert {"invoice", "payment"} <= set(frame["kind"])
        frame.clear().write_parquet(path)
    redacted = export_run(run, tmp_path / "redacted")
    for level in ("style_color", "variant"):
        before = load_run(full, level)
        after = load_run(redacted, level)
        assert before.data_version != after.data_version
        assert before.data.height and before.data.equals(after.data)
        assert before.histories and before.histories.keys() == after.histories.keys()
        for day, history in before.histories.items():
            assert history.height and history.equals(after.histories[day])
