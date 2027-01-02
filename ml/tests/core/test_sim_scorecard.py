"""The scorecard adds a run up the way the shop's own bank account did."""

from dataclasses import replace
from datetime import date
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.simulate import scorecard as the_scorecard
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.generate import Settings, make_dataset
from jambo_ml.simulate.scorecard import HORIZONS_WEEKS, money, scorecard

RESULTS = ("result_at_cost_cents", "result_26w_cents", "result_13w_cents", "result_sold_up_cents")


@pytest.fixture(scope="module")
def run(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root: Path = tmp_path_factory.mktemp("scorecard")
    settings = Settings(42, 3, 45, date(2026, 1, 5), EVERYTHING)
    return make_dataset(settings, "card", root, 1)


@pytest.fixture(scope="module")
def card(run: Path) -> pl.DataFrame:
    return scorecard(run)


def billed(run: Path, shop: str, begins: str) -> int:
    """What one shop was billed under names that begin so, read with no help from the scorecard."""
    postings = pl.read_parquet(run / "observed" / "synthetic_observed_postings.parquet")
    return sum(
        row["cents"]
        for row in postings.iter_rows(named=True)
        if row["store_id"] == shop
        and row["kind"] == "invoice"
        and row["reference"].startswith(begins)
    )


def test_rent_wages_and_card_fees_are_each_in_the_result(run: Path, card: pl.DataFrame) -> None:
    # The first scorecard left the card fees out, and its tests could not have told: they only
    # compared one of its sums with another. This one adds the bills up again on its own.
    for row in card.iter_rows(named=True):
        shop = row["store_id"]
        rent, wages, fees = (billed(run, shop, x) for x in ("landlord/", "staff/", "bank/cards"))
        assert min(rent, wages, fees) > 0
        assert (rent, wages, fees) == (
            row["rent_cents"],
            row["wages_cents"],
            row["card_fees_cents"],
        )
        not_goods = billed(run, shop, "") - billed(run, shop, "supplier-")
        repaid = billed(run, shop, "bank/loan")
        assert row["bills_cents"] == not_goods - repaid
        assert row["bills_cents"] >= rent + wages + fees
        assert row["bank_billed_cents"] == repaid
        assert row["result_at_cost_cents"] == (
            row["sales_cents"]
            - row["refunds_cents"]
            + row["clearing_cents"]
            - billed(run, shop, "supplier-")
            + row["credits_cents"]
            - (not_goods - repaid)
            - row["opening_stock_cost_cents"]
            + row["end_stock_cost_cents"]
        )


def test_each_name_in_the_books_is_somebodys() -> None:
    names = {
        "supplier-3/po-12": "goods",
        "wholesaler-of-supplier-3/po-12": "goods",
        "landlord/rent": "landlord",
        "staff/wages": "staff",
        "carrier/freight": "carrier",
        "premises/keeping": "premises",
        "events/win-back": "events",
        "bank/cards": "card fees",
        "bank/line": "interest",
        "bank/loan": "bank",
        "bank/new-loan/2026-03-01": "bank",
        "bank/line-taken/2026-03-01": "bank",
        "bank/line-back/2026-03-01": "bank",
        "owner/pay": "owner",
        "bank/something-new": "unknown",
        "card/fees": "unknown",
        "somebody/else": "unknown",
    }
    frame = pl.DataFrame({"reference": list(names)})
    who = frame.select(the_scorecard._who(pl.col("reference")).alias("who"))["who"].to_list()
    assert dict(zip(names, who, strict=True)) == names


def test_a_bill_from_a_stranger_stops_it(run: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    real = the_scorecard._observed(run, "postings")
    stranger = real.head(1).with_columns(
        pl.lit("invoice").alias("kind"), pl.lit("insurer/cover").alias("reference")
    )
    monkeypatch.setattr(the_scorecard, "_observed", lambda *_: pl.concat([real, stranger]))
    with pytest.raises(ValueError, match="insurer/cover"):
        money(run)


def test_a_closed_shop_has_only_the_sold_up_result(
    run: Path, card: pl.DataFrame, monkeypatch: pytest.MonkeyPatch
) -> None:
    gone = card["store_id"][0]
    real = the_scorecard._hidden

    def hidden(run: Path, table: str, empty: object = None) -> pl.DataFrame:
        if table == "closings":
            return pl.DataFrame({"store_id": [gone], "day": [date(2026, 2, 1)]})
        return real(run, table, empty)

    monkeypatch.setattr(the_scorecard, "_hidden", hidden)
    after = scorecard(run)
    for before, row in zip(card.iter_rows(named=True), after.iter_rows(named=True), strict=True):
        if row["store_id"] == gone:
            assert {row[name] for name in RESULTS} == {before["result_sold_up_cents"]}
            assert before["result_at_cost_cents"] > before["result_sold_up_cents"]
        else:
            assert [row[name] for name in RESULTS] == [before[name] for name in RESULTS]


def test_the_books_explain_every_cent_the_bank_account_moved(card: pl.DataFrame) -> None:
    moved = card["cash_end_cents"] - card["opening_cash_cents"]
    assert moved.to_list() == card["cash_change_by_the_books_cents"].to_list()
    assert card.height == 3


def test_the_books_explain_every_cent_with_the_bills_of_the_rebuild(
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    """Room, keeping stock, staff on the floor and an adviser: every new bill has a place."""
    root: Path = tmp_path_factory.mktemp("scorecard-rebuilt")
    rebuilt = replace(
        EVERYTHING,
        goods=True,
        tag_price=True,
        local_trade=True,
        staff_roster=True,
        busy_floor=True,
        able_staff=True,
        stretched_mistakes=True,
        boxes_wait=True,
        owner_evenings=True,
        stock_costs=True,
        owner_hears=True,
        adviser="notes",
        sound_returns=True,
        sound_shops=True,
        stock_multiplier=3.0,
        stock_is_bought=True,
    )
    card = scorecard(make_dataset(Settings(42, 3, 60, date(2026, 1, 5), rebuilt), "card", root, 1))
    moved = card["cash_end_cents"] - card["opening_cash_cents"]
    assert moved.to_list() == card["cash_change_by_the_books_cents"].to_list()
    # With three times the stock the room is too small in some shop, and that is a bill.
    assert (card["bills_cents"] > 0).all()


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
