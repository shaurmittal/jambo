"""Checks for the repeated, paired second-choice diagnostic."""

from pathlib import Path

import numpy as np
import polars as pl
import pytest

from jambo_ml.simulate.audit import fitted
from jambo_ml.simulate.audit.second_choice_probe import comparisons, labelled, permute, samples
from jambo_ml.simulate.audit.tables import Truth


def toy() -> pl.DataFrame:
    rng = np.random.default_rng(71)
    columns = {k: rng.random(2400) for k in (*fitted.TILL_HONEST, *fitted.TILL_DOORS)}
    answer = rng.integers(0, 2, size=2400)
    return pl.DataFrame(columns).with_columns(
        store_id=pl.Series([str(i % 6) for i in range(2400)]),
        answer=pl.Series(answer),
        sequence=pl.Series(answer),
    )


def test_shuffle_moves_only_selected_columns_within_stores() -> None:
    frame = toy()
    clocks = ["second", "milli", "micro"]
    shuffled = permute(frame, clocks, 7)
    assert shuffled.drop(clocks).equals(frame.drop(clocks))
    assert not shuffled.equals(frame)
    keys = ["store_id", *clocks]
    assert shuffled.select(keys).sort(keys).equals(frame.select(keys).sort(keys))
    assert shuffled.equals(permute(frame, clocks, 7))


def test_paired_draws_have_identical_examples_and_different_controls() -> None:
    draws = list(samples(toy(), 2, 100))
    assert len(draws) == 2
    assert draws[0].equals(toy().sample(100, seed=0))
    assert not draws[0].equals(draws[1])
    with pytest.raises(ValueError):
        list(samples(toy(), 0, 100))


def test_planted_sequence_signal_and_degenerate_input() -> None:
    rows = toy()
    results = comparisons(rows, 1, groups={"sequence": ("sequence",)})
    assert results["sequence"] > 0.35
    with pytest.raises(ValueError):
        comparisons(rows.filter(pl.col("store_id") == "0"), 1)


def test_partitioning_preserves_every_feature_and_label(tmp_path: Path) -> None:
    from datetime import date

    from jambo_ml.simulate.assembly import world_store
    from jambo_ml.simulate.audit.second_choice_probe import evidence
    from jambo_ml.simulate.audit.tables import Export
    from jambo_ml.simulate.export import export_run
    from jambo_ml.simulate.storage.parquet import run_to_disk

    run = run_to_disk(
        run_id="probe",
        seed=7,
        scenarios=[world_store(7, i, date(2026, 1, 5), 14) for i in (0, 1)],
        root=tmp_path / "runs",
        code_revision="test",
    )
    export = Export(export_run(run, tmp_path / "visible"))
    truth = Truth(run)
    keys = ["store_id", "event_id"]
    small = evidence(export)
    assert small.height and "answer" not in small.columns
    whole = fitted.sales_at_the_till(export).select(small.columns)
    assert small.sort(keys).equals(whole.sort(keys))
    marked = labelled(small, truth)
    assert marked.height == whole.height
    assert (
        marked["answer"].sum()
        == truth.table("outcomes")
        .filter(pl.col("first_choice") != pl.col("fulfilled_variant"))
        .height
    )
    with pytest.raises(ValueError, match="disagree"):
        labelled(small.slice(1), truth)


def test_day_control_preserves_daily_range_and_breaks_order() -> None:
    from jambo_ml.simulate.audit.second_choice_probe import within_day

    rows = (
        toy()
        .with_row_index("position")
        .with_columns(
            day_number=pl.col("position") // 100,
            sequence=pl.col("position"),
        )
    )
    moved = within_day(rows, 1)
    assert moved.drop("sequence").equals(rows.drop("sequence"))
    assert not moved["sequence"].equals(rows["sequence"])
    keys = ["store_id", "day_number", "sequence"]
    assert moved.select(keys).sort(keys).equals(rows.select(keys).sort(keys))

    joint = within_day(rows, 1, fitted.TILL_DOORS)
    fixed = [c for c in rows.columns if c not in fitted.TILL_DOORS]
    assert joint.select(fixed).equals(rows.select(fixed))
    bundle = ["store_id", "day_number", *fitted.TILL_DOORS]
    assert joint.select(bundle).sort(keys).equals(rows.select(bundle).sort(keys))
    assert not joint["sequence"].equals(rows["sequence"])


class RungWrong(Truth):
    """Three sales in one store. The second left as M and is in the books as L."""

    def __init__(self, listed: tuple[str, ...]) -> None:
        self.listed = listed
        self.table = self._read

    def _read(self, name: str) -> pl.DataFrame:
        if name == "outcomes":
            return pl.DataFrame(
                {
                    "store_id": ["a"] * 3,
                    "sale_event_id": ["1", "2", "3"],
                    "first_choice": ["S", "M", "S"],
                    "fulfilled_variant": ["S", "M", "M"],
                }
            )
        if name == "wrong_rings" and self.listed:
            return pl.DataFrame(
                {"store_id": ["a"] * len(self.listed), "observed_event_id": self.listed}
            )
        raise FileNotFoundError(name)


def test_a_pair_that_was_rung_up_wrong_is_no_second_choice() -> None:
    books = {"store_id": ["a"] * 3, "event_id": ["1", "2", "3"], "variant_id": ["S", "L", "M"]}
    rows = pl.DataFrame(books)
    assert labelled(rows, RungWrong(("2",)))["answer"].to_list() == [0, 0, 1]
    for listed in ((), ("1",), ("1", "2")):  # one too few or too many is still a mistake
        with pytest.raises(ValueError, match="disagree"):
            labelled(rows, RungWrong(listed))
