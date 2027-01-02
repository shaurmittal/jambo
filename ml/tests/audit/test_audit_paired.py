"""A comparison of two plans has one judge of what a shop earned, and that is the scorecard."""

from datetime import date
from pathlib import Path

import pytest

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import EVERYTHING, REBUILT
from jambo_ml.simulate.audit.paired import FIRST_DAY, RESULTS, boiled_down, compared, one_shop
from jambo_ml.simulate.core.run import run_batch
from jambo_ml.simulate.generate import Settings, make_dataset
from jambo_ml.simulate.scorecard import InMemory, scorecard

DAYS = 45


def test_a_shop_in_memory_has_the_scorecard_of_the_same_shop_in_a_folder(tmp_path: Path) -> None:
    settings = Settings(42, 2, DAYS, date(2026, 1, 5), EVERYTHING)
    written = {
        r["store_id"]: r for r in scorecard(make_dataset(settings, "x", tmp_path, 1)).to_dicts()
    }
    for index in range(2):
        scenario = world_store(42, index, FIRST_DAY, DAYS, EVERYTHING)
        kept = run_batch(run_id="r", seed=42, scenarios=[scenario], code_revision="test")
        (card,) = scorecard(
            InMemory(kept.observed, kept.hidden, scenario.source["resolved"])
        ).to_dicts()
        assert card == pytest.approx(written[card["store_id"]])
        row = boiled_down(kept.observed, kept.hidden, DAYS, scenario.source["resolved"])
        assert {name: row[name] for name in RESULTS} == {
            name: card[column] for name, column in RESULTS.items()
        }
        assert row["earned_sold_up"] < row["earned_13w"] <= row["earned_26w"] <= row["earned"]


def test_the_scorecard_knows_every_name_in_the_books_of_the_rebuilt_world() -> None:
    """This shop buys from a wholesaler within three weeks, and that stopped the scorecard."""
    scenario = world_store(3131, 0, FIRST_DAY, 30, REBUILT)
    kept = run_batch(run_id="r", seed=3131, scenarios=[scenario], code_revision="test")
    bills = [row.reference for row in kept.observed.postings if row.kind == "invoice"]
    assert any(name.startswith("wholesaler-of-") for name in bills)
    assert boiled_down(kept.observed, kept.hidden, 30, scenario.source["resolved"])["billed"] > 0


def test_what_changed_is_given_in_points_of_what_the_shop_sold_before() -> None:
    before = one_shop((42, 0, DAYS, EVERYTHING))
    after = before | {name: before[name] + before["sales"] // 50 for name in RESULTS}
    found = {what: rest for what, *rest in compared({(42, 0): before}, {(42, 0): after})}
    for name in RESULTS:
        middle, ups, downs, shops = found[f"{name}, points of sales"]
        assert middle == pytest.approx(2, abs=0.01) and (ups, downs, shops) == (1, 0, 1)


def test_the_rebuilt_world_has_every_rule_of_the_rebuild_and_the_audited_ones() -> None:
    from dataclasses import fields

    from jambo_ml.simulate.audit.dice import EVERYTHING, REBUILT

    for field in fields(EVERYTHING):
        before, now = (getattr(one, field.name) for one in (EVERYTHING, REBUILT))
        assert now == before or (before is False and now is True), field.name
    assert REBUILT.settled_stock
    assert REBUILT.economy
    assert REBUILT.neighbours
