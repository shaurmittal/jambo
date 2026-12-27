"""The same generated stores under three buying policies, compared in dollars."""

from datetime import date
from pathlib import Path

import pytest

from jambo_ml.simulate.assembly import WorldOptions
from jambo_ml.simulate.decision_table import PolicyTable, compare_policies
from jambo_ml.simulate.generate import Settings, make_dataset
from jambo_ml.simulate.measure import measure_run

MONDAY = date(2026, 1, 5)
POLICIES = {
    "usual settings": WorldOptions(styles=4),
    "no adaptive buying": WorldOptions(styles=4, adaptive_buying=False),
    "no buying": WorldOptions(styles=4, buying=False),
}


@pytest.fixture(scope="module")
def runs(tmp_path_factory: pytest.TempPathFactory) -> list[Path]:
    root = tmp_path_factory.mktemp("runs")
    return [
        make_dataset(Settings(42, 2, 56, MONDAY, options), name.replace(" ", "-"), root)
        for name, options in POLICIES.items()
    ]


@pytest.fixture(scope="module")
def table(runs: list[Path]) -> PolicyTable:
    # It refuses runs that are not the same world, so getting a table is the first check.
    return compare_policies(runs)


def test_the_policies_are_named_after_their_buying_options(table: PolicyTable) -> None:
    assert [policy.label for policy in table.policies] == list(POLICIES)
    assert table.store_days == 2 * 56
    assert table.stores_with_other_products == 0


def test_three_policies_do_not_give_the_same_dollars(table: PolicyTable) -> None:
    margins, stock = (
        {
            tuple(getattr(rows[at], name) for rows in table.currencies.values())
            for at in range(len(POLICIES))
        }
        for name in ("gross_margin_cents", "average_stock_cents")
    )
    assert len(margins) == 3
    assert len(stock) == 3


def test_an_owner_who_never_buys_has_no_deliveries(table: PolicyTable) -> None:
    for usual, _, never in table.currencies.values():
        assert usual.delivered_cents > 0
        assert never.delivered_cents == 0


def test_the_counts_agree_with_the_run_report(runs: list[Path], table: PolicyTable) -> None:
    for at, run_dir in enumerate(runs):
        measured = measure_run(run_dir)
        rows = [money[at] for money in table.currencies.values()]
        assert sum(row.lost_requests for row in rows) == measured.hidden.walk_aways
        assert sum(row.substitutes for row in rows) == measured.hidden.substitutions
        assert sum(row.units_sold for row in rows) == measured.observed.units_sold
        assert {row.currency: row.revenue_cents for row in rows} == measured.observed.paid_cents
        assert {row.currency: row.refund_cents for row in rows} == (
            measured.observed.returns.refund_cents
        )
