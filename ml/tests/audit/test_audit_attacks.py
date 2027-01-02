"""Every attack has to find a side door that is there, and stay quiet when there is none."""

from collections.abc import Callable
from datetime import date, timedelta
from pathlib import Path

import polars as pl
import pytest
from audit_fixture import MONDAY, a_quiet_week, at, row, write_export, write_truth

from jambo_ml.simulate.audit import attacks
from jambo_ml.simulate.audit.tables import Export, Result, Truth, with_local_day

SHOE = "store-0/style-0/black/8"
STRUCTURAL = (
    attacks.skipped_numbers,
    attacks.order_in_the_files,
    attacks.pointers_to_the_unseen,
    attacks.the_record_explains_itself,
    attacks.the_cash_explains_itself,
    attacks.words_from_the_hidden_layer,
)


def attacked(attack: Callable[[Export], Result], tables: dict, folder: Path) -> Result:
    return attack(Export(write_export(folder / "export", tables)))


@pytest.mark.parametrize("attack", STRUCTURAL)
def test_a_clean_export_holds(attack: Callable[[Export], Result], tmp_path: Path) -> None:
    result = attacked(attack, a_quiet_week(), tmp_path)
    assert (result.score, result.verdict) == (0, "holds"), result.detail


def test_a_run_folder_is_refused(tmp_path: Path) -> None:
    folder = write_export(tmp_path / "run", a_quiet_week())
    (folder / "manifest.json").write_text("{}")
    with pytest.raises(ValueError, match="a run and not an export"):
        Export(folder)


def test_a_missing_number_is_found(tmp_path: Path) -> None:
    week = a_quiet_week()
    # A lost shopper took number 9: the last sale of the week is one further on.
    for rows in week.values():
        for one in rows:
            if one["sequence"] >= 9:
                one["sequence"] += 1
                one["event_id"] = f"obs-{one['sequence']:06d}"
    assert attacked(attacks.skipped_numbers, week, tmp_path).verdict == "leaks"


def test_a_late_sale_that_took_its_number_early_is_found(tmp_path: Path) -> None:
    week = a_quiet_week()
    week["sales"][0]["available_at"] = at(1, 1)
    result = attacked(attacks.skipped_numbers, week, tmp_path)
    # Rows 3 to 8 can be seen before row 2 can.
    assert result.score == 6


def test_an_id_that_is_not_the_number_is_found(tmp_path: Path) -> None:
    week = a_quiet_week()
    week["sales"][0]["event_id"] = "2026-01-05/visit-00007"
    assert attacked(attacks.skipped_numbers, week, tmp_path).score == 1


def test_rows_out_of_order_in_a_file_are_found(tmp_path: Path) -> None:
    week = a_quiet_week()
    week["sales"].reverse()
    assert attacked(attacks.order_in_the_files, week, tmp_path).score == 1


def test_a_return_of_a_sale_nobody_saw_yet_is_found(tmp_path: Path) -> None:
    week = a_quiet_week()
    week["sales"][0]["available_at"] = at(1, 4)
    assert attacked(attacks.pointers_to_the_unseen, week, tmp_path).verdict == "leaks"


def test_a_theft_that_reaches_the_record_is_found(tmp_path: Path) -> None:
    week = a_quiet_week()
    week["snapshots"][1]["recorded_units"] = 7
    assert attacked(attacks.the_record_explains_itself, week, tmp_path).score == 1


def test_a_sale_counted_twice_in_the_record_is_found(tmp_path: Path) -> None:
    week = a_quiet_week()
    week["snapshots"][0]["recorded_units"] = 3
    assert attacked(attacks.the_record_explains_itself, week, tmp_path).score == 1


@pytest.mark.parametrize("column", ["cash_cents", "payable_cents"])
def test_money_that_moves_without_a_posting_is_found(column: str, tmp_path: Path) -> None:
    week = a_quiet_week()
    week["cash"][1][column] -= 1
    assert attacked(attacks.the_cash_explains_itself, week, tmp_path).score == 1


def test_a_new_loan_explains_the_money_it_brings(tmp_path: Path) -> None:
    week = a_quiet_week()
    row = {**week["postings"][0], "kind": "loan"}
    week["postings"].append(row)
    # The money is in the bank from that evening on, and nothing else says where it came from.
    for evening in week["cash"]:
        if evening["store_id"] == row["store_id"] and evening["day"] >= row["day"]:
            evening["cash_cents"] += row["cents"]
    assert attacked(attacks.the_cash_explains_itself, week, tmp_path).score == 0
    week["postings"][-1] = {**row, "kind": "gift"}
    assert attacked(attacks.the_cash_explains_itself, week, tmp_path / "gift").score > 0


def test_what_the_owner_takes_home_explains_the_money_that_goes(tmp_path: Path) -> None:
    week = a_quiet_week()
    row = {**week["postings"][0], "kind": "owner"}
    week["postings"].append(row)
    for evening in week["cash"]:
        if evening["store_id"] == row["store_id"] and evening["day"] >= row["day"]:
            evening["cash_cents"] -= row["cents"]
    assert attacked(attacks.the_cash_explains_itself, week, tmp_path).score == 0


def test_a_hidden_word_and_an_extra_table_and_column_are_found(tmp_path: Path) -> None:
    week = a_quiet_week()
    week["sales"][0]["event_id"] = "2026-01-05/visit-00007"
    folder = write_export(tmp_path / "export", week)
    losses = folder / "observed" / "synthetic_observed_losses.parquet"
    pl.DataFrame({"units": [1]}).write_parquet(losses)
    sales = folder / "observed" / "synthetic_observed_sales.parquet"
    pl.read_parquet(sales).with_columns(first_choice=pl.lit(SHOE)).write_parquet(sales)
    result = attacks.words_from_the_hidden_layer(Export(folder))
    assert result.score == 3
    assert "table losses" in result.detail
    assert "sales.first_choice" in result.detail
    assert "'visit' in 1 texts of sales.event_id" in result.detail


def test_a_cut_has_to_be_the_past(tmp_path: Path) -> None:
    week = a_quiet_week()
    whole = Export(write_export(tmp_path / "whole", week))
    moment = at(1, 2)  # exactly when the second sale happens, so it is not in yet
    past = {
        name: [r for r in rows if r["available_at"] < moment or (name == "sales" and r["day"])]
        for name, rows in week.items()
    }
    too_much = Export(write_export(tmp_path / "too_much", past))
    assert attacks.cut_at_a_moment(whole, too_much, moment).score == 1
    past["sales"] = week["sales"][:1]
    right = Export(write_export(tmp_path / "right", past))
    assert attacks.cut_at_a_moment(whole, right, moment).verdict == "holds"


@pytest.mark.parametrize(("ordered", "honest", "verdict"), [(4, 1.0, "holds"), (9, 0.0, "leaks")])
def test_a_payment_only_leaks_when_the_order_does_not_say_it(
    ordered: int, honest: float, verdict: str, tmp_path: Path
) -> None:
    week = a_quiet_week()
    # Four came, five were typed, and the owner pays for four.
    week["purchase_orders"][0]["units"] = ordered
    week["receipts"][0]["received_units"] = 5
    week["postings"].append(
        row(16, at(31, 8), kind="payment", reference="supplier-1/receipt/o1/final", cents=4000)
    )
    errors = pl.DataFrame(
        {"store_id": ["store-0"], "observed_event_id": ["obs-000007"], "true_units": [4]}
    )
    result = attacks.true_deliveries(
        Export(write_export(tmp_path / "export", week)),
        Truth(write_truth(tmp_path / "run", {"receipt_errors": errors})),
    )
    assert (result.score, result.honest, result.verdict) == (1.0, honest, verdict)


@pytest.mark.parametrize(
    ("billed", "honest", "verdict"),
    [
        (4000, 1.0, "holds"),  # the bill says what came, and the owner has it in hand
        (3000, 0.0, "leaks"),  # the bill is wrong too, so only the payment knows
        (None, 0.0, "leaks"),  # no bill: all that is left is the order
    ],
)
def test_an_honest_owner_reads_the_bill_of_an_order_in_two_boxes(
    billed: int | None, honest: float, verdict: str, tmp_path: Path
) -> None:
    week = a_quiet_week()
    # Six ordered, in boxes of four and two. Both were typed in wrong, as five and as three.
    week["purchase_orders"][0]["units"] = 6
    week["receipts"][0]["received_units"] = 5
    other = {"delivery_id": "o1/partial", "event_id": "obs-000019", "sequence": 19}
    week["receipts"].append(week["receipts"][0] | other | {"received_units": 3})
    bill = next(line for line in week["postings"] if line["kind"] == "invoice")
    if billed is None:
        week["postings"].remove(bill)
    else:
        bill["cents"] = billed
    week["postings"].append(
        row(16, at(31, 8), kind="payment", reference="supplier-1/receipt/o1/final", cents=4000)
    )
    errors = pl.DataFrame(
        {"store_id": ["store-0"], "observed_event_id": ["obs-000007"], "true_units": [4]}
    )
    result = attacks.true_deliveries(
        Export(write_export(tmp_path / "export", week)),
        Truth(write_truth(tmp_path / "run", {"receipt_errors": errors})),
    )
    assert (result.score, result.honest, result.verdict) == (1.0, honest, verdict)
    # The older comparison is still in the report, and decides nothing.
    assert "against the order alone: 0.0000 honest, 100.00 points ahead" in result.detail


def suppliers(
    late: dict[str, int | None], tmp_path: Path, cancelled: str = "", first: int = 7
) -> tuple[Export, Truth]:
    """Orders of one supplier, all promised on one day, that come this many days late.

    None: the order has not come by the end, and comes 9 days late in truth. The orders named in
    cancelled end on that day and bring nothing.
    """
    promised = MONDAY + timedelta(days=first)
    orders, boxes, plans = [], [], []
    for number, (name, days) in enumerate(late.items()):
        line = {"order_id": name, "variant_id": SHOE, "supplier_id": "supplier-1"}
        due = promised - timedelta(days=number and 5)  # the first order is promised last
        orders.append(row(number + 1, at(0), **line, promised_day=due))
        comes = due + timedelta(days=9 if days is None else days)
        if days is not None:
            box = line | {
                "delivery_id": name + "/final",
                "received_units": int(name not in cancelled),
            }
            boxes.append(row(100 + number, at((comes - MONDAY).days), **box))
        plans.append(
            {
                "store_id": "store-0",
                "order_id": name,
                "arrives_day": comes,
                "units_to_receive": int(name not in cancelled),
            }
        )
    export = write_export(tmp_path / "e", {"purchase_orders": orders, "receipts": boxes})
    return Export(export), Truth(
        write_truth(tmp_path / "r", {"delivery_plans": pl.DataFrame(plans)})
    )


def test_neighbours_give_away_the_day_a_late_order_comes(tmp_path: Path) -> None:
    export, truth = suppliers({"a": 4, "b": 4, "c": 4, "d": 4}, tmp_path)
    result = attacks.when_a_late_order_comes(export, truth)
    assert (result.score, result.honest, result.verdict) == (1.0, 0.0, "leaks")


def test_trouble_that_keeps_to_no_calendar_is_found_on_every_day(tmp_path: Path) -> None:
    """The others were promised 5 days earlier. Seen by fortnights that is often another one."""
    verdicts = {"near": set(), "calendar": set()}
    for first in range(7, 21):
        where = tmp_path / str(first)
        export, truth = suppliers({"a": 4, "b": 4, "c": 4, "d": 4}, where, first=first)
        verdicts["near"].add(attacks.when_an_order_in_trouble_comes(export, truth).verdict)
        verdicts["calendar"].add(attacks.when_a_late_order_comes(export, truth).verdict)
    assert verdicts == {"near": {"leaks"}, "calendar": {"leaks", "nothing to test"}}


def test_one_neighbour_on_time_means_no_guess(tmp_path: Path) -> None:
    export, truth = suppliers({"a": 4, "b": 4, "c": 4, "d": 4, "e": 0}, tmp_path)
    assert attacks.when_a_late_order_comes(export, truth).verdict == "nothing to test"


def test_the_neighbours_are_only_used_once_they_were_seen(tmp_path: Path) -> None:
    export, truth = suppliers({"a": 6, "b": 6, "c": 6, "d": 6}, tmp_path)  # one day too late
    assert attacks.when_a_late_order_comes(export, truth).verdict == "nothing to test"


def test_the_day_an_owner_cancels_is_not_the_day_an_order_comes(tmp_path: Path) -> None:
    # The neighbours came after 4 days, and the owner cancelled the last order after 4 days.
    export, truth = suppliers({"a": 4, "b": 4, "c": 4, "d": 4}, tmp_path, cancelled="a")
    result = attacks.when_a_late_order_comes(export, truth)
    assert result.verdict == "nothing to test"
    assert "With cancelling counted as coming: 1 and 0 of 1" in result.detail


def test_a_neighbour_that_was_cancelled_tells_nothing(tmp_path: Path) -> None:
    export, _ = suppliers({"a": 4, "b": 4, "c": 4, "d": 4}, tmp_path, cancelled="d")
    assert attacks.late_orders(export).is_empty()  # two neighbours are too few


def test_a_twin_names_the_shoppers_who_left(tmp_path: Path) -> None:
    here = a_quiet_week()
    there = a_quiet_week()
    there["sales"].append(row(16, at(1, 5), variant_id=SHOE, units=1))
    outcomes = pl.DataFrame(
        {
            "store_id": ["store-0"] * 3,
            "at": [at(0, 1), at(1, 5), at(1, 6)],
            "fulfilled_variant": [SHOE, None, None],
        }
    )
    result = attacks.lost_shoppers_from_a_twin(
        Export(write_export(tmp_path / "here", here)),
        Truth(write_truth(tmp_path / "run", {"outcomes": outcomes})),
        Export(write_export(tmp_path / "there", there)),
    )
    assert (result.score, result.verdict) == (0.5, "leaks")
    assert "1 named, 100.0% of them right" in result.detail


def test_a_bill_due_at_another_time_shows_a_carton(tmp_path: Path) -> None:
    week = a_quiet_week()
    export = Export(write_export(tmp_path / "usual", week))
    # January 6 and thirty days is February 5: an ordinary order.
    assert attacks.orders_in_cartons(export).is_empty()
    week["postings"][3]["due_day"] = date(2026, 1, 21)
    export = Export(write_export(tmp_path / "carton", week))
    assert attacks.orders_in_cartons(export)["order_id"].to_list() == ["o1"]


def test_a_vancouver_evening_is_not_tomorrow() -> None:
    stores = pl.DataFrame({"store_id": ["store-0"], "timezone": ["America/Vancouver"]})
    rows = pl.DataFrame({"store_id": ["store-0"], "at": [at(0, 12)]})  # 03:00 UTC on Tuesday
    assert with_local_day(rows, stores)["day"].to_list() == [MONDAY]


# --- A table that is there only once it has a row ---


def a_week_with_a_rise() -> dict[str, list[dict]]:
    """The quiet week, and the shoe is dearer at the brand from the third day on."""
    dearer = {"variant_id": SHOE, "cost_cents": 1050, "list_price_cents": 2625}
    return a_quiet_week() | {"price_list_changes": [row(16, at(2), **dearer)]}


@pytest.mark.parametrize("attack", STRUCTURAL)
def test_a_new_price_list_holds(attack: Callable[[Export], Result], tmp_path: Path) -> None:
    result = attacked(attack, a_week_with_a_rise(), tmp_path)
    assert (result.score, result.verdict) == (0, "holds"), result.detail


def test_the_numbers_of_a_price_list_count_too(tmp_path: Path) -> None:
    week = a_week_with_a_rise()
    week["price_list_changes"][0] |= {"sequence": 17, "event_id": "obs-000017"}
    assert attacked(attacks.skipped_numbers, week, tmp_path).score == 1


def test_a_price_list_without_a_row_says_that_one_will_come(tmp_path: Path) -> None:
    week = a_week_with_a_rise() | {"price_list_changes": []}
    result = attacked(attacks.words_from_the_hidden_layer, week, tmp_path)
    assert (result.score, result.detail) == (1, "empty table price_list_changes")


def test_a_cut_before_the_first_price_list_has_no_such_table(tmp_path: Path) -> None:
    whole = Export(write_export(tmp_path / "whole", a_week_with_a_rise()))
    before = Export(write_export(tmp_path / "before", a_quiet_week()))
    assert attacks.cut_at_a_moment(whole, before, at(2)).score == 0
    # A moment later the row belongs in the cut, and without it the past is not whole.
    assert attacks.cut_at_a_moment(whole, before, at(2, 1)).score == 1
    # And a cut must not have a table that the longer export has not.
    assert attacks.cut_at_a_moment(before, whole, at(3)).score == 1
