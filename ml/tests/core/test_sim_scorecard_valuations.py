"""What the scorecard says the end stock is worth, and its days below zero, added up by hand.

An audit broke three lines of scorecard.py one at a time and no test noticed: the pace that the
stock left over is valued at, the share that bulk clearing fetches, and the count of evenings with
less than nothing in the bank. Each is worked out here from the files with plain loops, so that
nothing of the scorecard's own sums is in the answer.
"""

import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.simulate import scorecard as the_scorecard
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.generate import Settings, make_dataset
from jambo_ml.simulate.scorecard import scorecard

DAYS = 45


@pytest.fixture(scope="module")
def run(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root: Path = tmp_path_factory.mktemp("valuations")
    return make_dataset(Settings(42, 3, DAYS, date(2026, 1, 5), EVERYTHING), "card", root, 1)


@pytest.fixture(scope="module")
def card(run: Path) -> dict[str, dict[str, object]]:
    return {row["store_id"]: row for row in scorecard(run).iter_rows(named=True)}


def _rows(run: Path, layer: str, table: str) -> list[dict[str, object]]:
    path = run / layer / f"synthetic_{layer}_{table}.parquet"
    return list(pl.read_parquet(path).iter_rows(named=True))


def _salvage_pct(run: Path, shop: str) -> int:
    """The share of cost that clearing in bulk fetches, as the manifest has it, or 25."""
    for about in json.loads((run / "manifest.json").read_text())["scenario"]["stores"]:
        if about["store_id"] == shop:
            shelves = about.get("source", {}).get("resolved", {}).get("level_shelves") or {}
            return shelves.get("clearing_pct", 25)
    raise AssertionError(shop)


def _by_hand(run: Path, shop: str, weeks: int) -> tuple[float, float, float]:
    """(at cost, what sells within so many weeks and the rest cleared, all of it cleared)."""
    cost = {r["variant_id"]: r["cost_cents"] for r in _rows(run, "observed", "catalog")[::-1]
            if r["store_id"] == shop}  # fmt: skip
    balances = [r for r in _rows(run, "hidden", "balances") if r["store_id"] == shop]
    first, last = min(r["day"] for r in balances), max(r["day"] for r in balances)
    there = {r["variant_id"]: r["physical_units"] for r in balances if r["day"] == last}
    asked, lately = Counter[str](), Counter[str]()
    for r in _rows(run, "hidden", "outcomes"):
        if r["store_id"] == shop:
            asked[r["first_choice"]] += 1
            lately[r["first_choice"]] += r["at"].date() > last - timedelta(days=91)
    weeks_run = ((last - first).days + 1) / 7
    salvage = _salvage_pct(run, shop) / 100
    at_cost = within = cleared = 0.0
    for variant, units in there.items():
        a_week = max(lately[variant] / 13, asked[variant] / weeks_run)
        sells = min(units, a_week * weeks)
        at_cost += units * cost[variant]
        within += sells * cost[variant] + (units - sells) * cost[variant] * salvage
        cleared += units * cost[variant] * salvage
    return at_cost, within, cleared


@pytest.mark.parametrize("weeks", [26, 13])
def test_the_end_stock_is_worth_what_a_hand_sum_says(
    run: Path, card: dict[str, dict[str, object]], weeks: int
) -> None:
    for shop, row in card.items():
        at_cost, within, cleared = _by_hand(run, shop, weeks)
        assert row["end_stock_cost_cents"] == pytest.approx(at_cost, abs=1)
        assert row[f"end_stock_{weeks}w_cents"] == pytest.approx(within, abs=1)
        assert row["end_stock_sold_up_cents"] == pytest.approx(cleared, abs=1)
        # The three are apart, or the test above would hold for a scorecard that mixed them up.
        assert cleared < within < at_cost


def test_a_pace_is_pairs_a_week(card: dict[str, dict[str, object]]) -> None:
    """Twice the weeks sell at most twice the pairs, and never more than are there."""
    for row in card.values():
        at_cost, cleared = row["end_stock_cost_cents"], row["end_stock_sold_up_cents"]
        sold_13 = (row["end_stock_13w_cents"] - cleared) / (at_cost - cleared)
        sold_26 = (row["end_stock_26w_cents"] - cleared) / (at_cost - cleared)
        assert 0 < sold_13 <= sold_26 <= min(1.0, 2 * sold_13) + 1e-9
        # After 45 days no shop of these has so little that a quarter of a year sells it all.
        assert sold_13 < 0.9


def test_days_below_zero_are_the_evenings_with_less_than_nothing(
    run: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Counted by hand, in a shop whose bank is pushed under for a part of the run."""
    cash = pl.read_parquet(run / "observed" / "synthetic_observed_cash.parquet")
    shops = sorted(cash["store_id"].unique())
    # Take from each shop what it had on its middle evening: about half its evenings go under.
    middle = {
        shop: sorted(cash.filter(pl.col("store_id") == shop)["cash_cents"])[DAYS // 2] + 1
        for shop in shops
    }
    less = cash.with_columns(
        pl.col("cash_cents") - pl.col("store_id").replace_strict(middle, return_dtype=pl.Int64)
    )
    theirs = the_scorecard._observed

    def observed(a_run: Path, table: str) -> pl.DataFrame:
        return less if table == "cash" else theirs(a_run, table)

    monkeypatch.setattr(the_scorecard, "_observed", observed)
    found = {row["store_id"]: row for row in scorecard(run).iter_rows(named=True)}
    for shop in shops:
        evenings = [r["cash_cents"] for r in less.iter_rows(named=True) if r["store_id"] == shop]
        under = sum(cents < 0 for cents in evenings)
        assert 0 < under < len(evenings)
        assert under != len(evenings) - under  # or counting the others would pass
        assert found[shop]["days_below_zero"] == under
        assert found[shop]["cash_least_cents"] == min(evenings)
