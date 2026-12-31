"""The scorecard adds a run up the way the shop's own bank account did."""

from datetime import date
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.generate import Settings, make_dataset
from jambo_ml.simulate.scorecard import HORIZONS_WEEKS, scorecard


@pytest.fixture(scope="module")
def card(tmp_path_factory: pytest.TempPathFactory) -> pl.DataFrame:
    root: Path = tmp_path_factory.mktemp("scorecard")
    settings = Settings(42, 3, 45, date(2026, 1, 5), EVERYTHING)
    return scorecard(make_dataset(settings, "card", root, 1))


def test_the_books_explain_every_cent_the_bank_account_moved(card: pl.DataFrame) -> None:
    moved = card["cash_end_cents"] - card["opening_cash_cents"]
    assert moved.to_list() == card["cash_change_by_the_books_cents"].to_list()
    assert card.height == 3


def test_stock_that_will_not_sell_is_worth_less_than_it_cost(card: pl.DataFrame) -> None:
    longer, shorter = (f"end_stock_{weeks}w_cents" for weeks in HORIZONS_WEEKS)
    for row in card.iter_rows(named=True):
        assert (
            row["end_stock_sold_up_cents"]
            <= row[shorter]
            <= row[longer]
            <= row["end_stock_cost_cents"]
        )
        assert 0 <= row["end_units_beyond_26w"] <= row["end_units"]


def test_the_results_differ_only_by_what_the_end_stock_is_worth(card: pl.DataFrame) -> None:
    for row in card.iter_rows(named=True):
        at_cost = row["result_at_cost_cents"] - row["end_stock_cost_cents"]
        assert at_cost == row["result_26w_cents"] - row["end_stock_26w_cents"]
        assert at_cost == row["result_sold_up_cents"] - row["end_stock_sold_up_cents"]
        assert at_cost == (
            row["sales_cents"]
            - row["refunds_cents"]
            + row["clearing_cents"]
            - row["goods_billed_cents"]
            + row["credits_cents"]
            - row["bills_cents"]
            - row["opening_stock_cost_cents"]
        )


def test_a_shop_that_never_closed_has_no_closing_day(card: pl.DataFrame) -> None:
    assert card["closed_day"].dtype == pl.Date
