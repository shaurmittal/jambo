"""The table that compares buying policies in dollars: every number worked out by hand.

The stores here are written by hand. Their shoppers come from a demand source, because only
those are counted at the door, and the door is how two runs are known to be the same world.
"""

import json
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from sim_fixture import DAY_ONE, SIZE_8, SIZE_9, FixtureStore, at
from test_sim_back_office import WrittenOffice, normal_morning
from test_sim_demand import WrittenDemand
from test_sim_measure import add_rows, box, came_back, mistyped, ordered, with_closes
from test_sim_weekly import boot_store, buy, in_days, run
from test_sim_wrong_rings import UNWORN, WrittenTill

from jambo_ml.simulate import decision_table
from jambo_ml.simulate.core.interfaces import DayDemand, NewPrice, Request, StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import (
    PolicyMoney,
    PolicyTable,
    compare_policies,
    main,
    table_markdown,
)
from jambo_ml.simulate.storage.parquet import write_run

AMERICAN = FixtureStore("store-1", currency="USD")


def five_shoppers() -> list[Request]:
    """All five want size 8 on the first day. Only the third would also take a size 9."""
    return [
        buy("r1", DAY_ONE, hour=11),
        buy("r2", DAY_ONE, hour=12),
        Request("r3", at(DAY_ONE, 13), SIZE_8, alternatives=(SIZE_9,)),
        buy("r4", DAY_ONE, hour=14),
        buy("r5", DAY_ONE, hour=15),
    ]


def shop(
    *,
    units: tuple[int, int] = (2, 3),
    days: int = 100,
    shoppers: Sequence[Request] | None = None,
    visits: int = 9,
    options: Mapping[str, object] | None = None,
    **changes: object,
) -> StoreScenario:
    """A store of boots that cost 50 dollars and sell for 120. Nine people come in on day one.

    The shoppers may be spread over the days. All visits are on the first day.
    """
    by_day: dict[date, list[Request]] = {DAY_ONE: []}
    for request in five_shoppers() if shoppers is None else shoppers:
        by_day.setdefault(request.at.date(), []).append(request)
    demand = WrittenDemand(
        {
            day: DayDemand(visits if day == DAY_ONE else len(requests), tuple(requests))
            for day, requests in by_day.items()
        }
    )
    scenario = boot_store(days=days, units=units, requests=(), **changes)
    source = {} if options is None else {"options": options}
    return replace(scenario, demand=demand, source=source)


def saved(root: Path, name: str, result: RunResult | StoreScenario) -> Path:
    if isinstance(result, StoreScenario):
        result = run(result)
    return write_run(result, root / name)


def policies(table: PolicyTable, currency: str = "CAD") -> dict[str, PolicyMoney]:
    return {money.policy: money for money in table.currencies[currency]}


def compare(root: Path, one: StoreScenario, other: StoreScenario) -> dict[str, PolicyMoney]:
    runs = [saved(root, "one", one), saved(root, "other", other)]
    return policies(compare_policies(runs, labels=["one", "other"]))


# --- Every dollar by hand ---


def a_store_with_everything() -> RunResult:
    """A hundred days with a bit of everything in them.

    Size 10 launches on day 11 (day 0 is the first) with one unit that nobody buys. The rows
    for returns, orders and boxes are written by hand, so they move no stock by themselves.
    """
    plain = run(shop(size_10_launch=in_days(11)))
    result = add_rows(
        plain,
        came_back(12000, restocked=True),
        came_back(12000, restocked=False),
        ordered("order-1", day=1, promised=8, units=10),
        box("order-1", day=8, units=4),
        # Three units came and somebody typed in two.
        box("order-1", day=9, units=2, event_id="the second box"),
        mistyped("the second box", true=3, typed=2),
    )
    # At the last close there really are three of size 8, whatever the record says.
    return with_closes(result, {(SIZE_8, 99): (0, 3)})


def test_every_number_of_a_small_store_worked_out_by_hand(tmp_path: Path) -> None:
    runs = [
        saved(tmp_path, "full", a_store_with_everything()),
        saved(tmp_path, "bare", shop(size_10_launch=in_days(11))),
    ]
    table = compare_policies(runs, labels=["full", "bare"], holding_rate=Decimal("0.20"))
    assert policies(table)["full"] == PolicyMoney(
        policy="full",
        currency="CAD",
        stores=1,
        # r1 and r2 got size 8, r3 took a 9, and r4 and r5 left. Two times 120 dollars.
        lost_sales_cents=24000,
        lost_requests=2,
        substitutes=1,
        first_choices_missed_share=3 / 5,
        # At the last close: 3 of size 8 and 2 of size 9, at 50 dollars. The size 10 is one day
        # too young to be dead.
        dead_stock_cents=25000,
        # 3 sales at 120, less 2 refunds of 120, less 3 units at 50, plus the 1 that went back
        # on the shelf: 360 - 240 - 150 + 50 = 20 dollars.
        gross_margin_cents=2000,
        # Two of size 9 on 100 days, three of size 8 on one and a size 10 on 89 days make
        # 200 + 3 + 89 = 292 unit-days at 50 dollars. Over 100 days that is 146 dollars.
        average_stock_cents=14600,
        # 146 dollars x 0.20 x 100 / 365 = 8 dollars.
        holding_cost_cents=800,
        margin_after_holding_cents=1200,
        # 4 units and 3 units came, at 50 dollars.
        delivered_cents=35000,
        margin_per_delivered_dollar=2000 / 35000,
        revenue_cents=36000,
        refund_cents=24000,
        units_sold=3,
        # The five units above and the size 10.
        end_stock_cents=30000,
        requests=5,
    )


def dearer_after_ten_days() -> RunResult:
    """Two sizes that cost 50 and sell for 120, and 55 and 130 from day 10 on (day 0 is the first).

    Size 8 is sold on day 5 and on day 12, and both pairs come back in the end and are good. The
    rows for the returns are written by hand, so they move no stock.
    """
    shoppers = [
        buy("nine", in_days(4), SIZE_9),
        buy("before", in_days(5)),
        buy("gone early", in_days(6), SIZE_9),
        buy("after", in_days(12)),
        buy("gone late", in_days(13)),
    ]
    scenario = shop(units=(2, 1), shoppers=shoppers)
    new = NewPrice(in_days(10), 5500, 13000)
    variants = tuple(replace(variant, new_prices=(new,)) for variant in scenario.variants)
    tags = {
        in_days(n): normal_morning(price_cents=dict.fromkeys((SIZE_8, SIZE_9), 13000))
        for n in range(10, 100)
    }
    result = run(replace(scenario, variants=variants, back_office=WrittenOffice(tags)))
    sales = {sale.day: sale for sale in result.observed.sales}
    refunds = (
        replace(came_back(sale.paid_cents, restocked=True), sale_id=sale.event_id)
        for sale in (sales[in_days(5)], sales[in_days(12)])
    )
    # Somebody finds a size 9 on the last evening.
    return with_closes(add_rows(result, *refunds), {(SIZE_9, 99): (0, 1)})


def test_a_store_whose_prices_rise_worked_out_by_hand(tmp_path: Path) -> None:
    result = dearer_after_ten_days()
    runs = [saved(tmp_path, "one", result), saved(tmp_path, "other", result)]
    found = policies(compare_policies(runs, labels=["one", "other"]))["one"]
    # A size 9 for 120 on day 6, and a size 8 for 130 on day 13.
    assert (found.lost_requests, found.lost_sales_cents) == (2, 25000)
    # 120 + 120 + 130 paid, and 120 + 130 given back.
    assert (found.revenue_cents, found.refund_cents) == (37000, 25000)
    # Less 50 + 50 + 55 for what was sold, plus the 50 and the 55 that these two sales had taken
    # off: 370 - 250 - 155 + 105.
    assert found.gross_margin_cents == 7000
    # Two of size 8 on five days, one on seven, and a size 9 on four: 19 unit-days at 50 dollars
    # and 2 at 55. On the last evening one more at 55. 1,115 dollars over 100 days.
    assert found.average_stock_cents == 1115
    # That one is on the shelf at what it costs by then, and has not sold for 90 days.
    assert (found.end_stock_cents, found.dead_stock_cents) == (5500, 5500)


def test_a_return_of_a_sale_that_nobody_knows_is_refused_once_prices_rise(tmp_path: Path) -> None:
    result = add_rows(dearer_after_ten_days(), came_back(12000, restocked=True))
    runs = [saved(tmp_path, "one", result), saved(tmp_path, "other", result)]
    with pytest.raises(ValueError, match="a sale that is in no table"):
        compare_policies(runs, labels=["one", "other"])


def test_a_policy_that_bought_nothing_has_no_return_on_its_buying(tmp_path: Path) -> None:
    both = compare(tmp_path, shop(), shop(units=(5, 3)))
    assert both["one"].delivered_cents == 0
    assert both["one"].margin_per_delivered_dollar is None


def test_more_stock_loses_fewer_sales_and_ties_up_more_cash(tmp_path: Path) -> None:
    both = compare(tmp_path, shop(), shop(units=(9, 3)))
    assert (both["one"].lost_sales_cents, both["other"].lost_sales_cents) == (24000, 0)
    # Two of size 9 are left in the one, and four of size 8 and three of size 9 in the other.
    assert (both["one"].average_stock_cents, both["other"].average_stock_cents) == (10000, 35000)


# --- Dead stock ---


def sold_on(day: int) -> StoreScenario:
    """One size 9 is sold on this day and one is left. Size 8 never sells."""
    return shop(units=(1, 2), shoppers=[buy("r1", in_days(day), SIZE_9)])


def test_a_sale_in_the_last_90_days_keeps_a_variant_from_being_dead(tmp_path: Path) -> None:
    # The run has 100 days, so its last 90 are days 10 to 99.
    runs = [saved(tmp_path, "one", sold_on(9)), saved(tmp_path, "again", sold_on(9))]
    before = policies(compare_policies(runs, labels=["one", "again"]))
    runs = [saved(tmp_path, "two", sold_on(10)), saved(tmp_path, "twice", sold_on(10))]
    within = policies(compare_policies(runs, labels=["two", "twice"]))
    assert before["one"].dead_stock_cents == 10000  # one of each size
    assert within["two"].dead_stock_cents == 5000  # the size 8 only


def rung_up_wrong(back: int | None = None) -> StoreScenario:
    """An 8 is sold on day 50 and rung up as a 9. The 8 costs the store 50 dollars, the 9 costs 70.

    back: after how many days it is brought back.
    """
    wants = Request("r1", at(in_days(50), 12), SIZE_8, return_after_days=back)
    scenario = shop(units=(2, 3), shoppers=[wants])
    eight, nine = scenario.variants
    return replace(
        scenario,
        variants=(eight, replace(nine, cost_cents=7000)),
        till=WrittenTill({"r1": SIZE_9}),
        return_visits={"r1": UNWORN},
    )


def test_what_a_sale_cost_and_what_is_dead_go_by_what_really_left_the_shelf(tmp_path: Path) -> None:
    both = compare(tmp_path, rung_up_wrong(), rung_up_wrong(back=2))
    one, back = both["one"], both["other"]
    assert one.revenue_cents == back.revenue_cents == 12000
    assert back.refund_cents == 12000
    # The 8 cost 50 dollars, whatever the books say. If it comes back the store has lost nothing.
    assert (one.gross_margin_cents, back.gross_margin_cents) == (7000, 0)
    # Nobody bought a 9 in 100 days. All three are dead, at 70 dollars, and the 8s are not.
    assert one.dead_stock_cents == back.dead_stock_cents == 21000


def test_a_variant_is_old_enough_to_be_dead_after_90_days_on_offer(tmp_path: Path) -> None:
    both = compare(
        tmp_path,
        shop(units=(0, 0), size_10_launch=in_days(10)),
        shop(units=(0, 0), size_10_launch=in_days(11)),
    )
    assert (both["one"].dead_stock_cents, both["other"].dead_stock_cents) == (5000, 0)


def test_a_run_of_less_than_90_days_cannot_say_what_is_dead(tmp_path: Path) -> None:
    runs = [saved(tmp_path, name, shop(days=89)) for name in ("one", "other")]
    table = compare_policies(runs, labels=["one", "other"])
    assert policies(table)["one"].dead_stock_cents is None
    assert "| Dead stock | not known | not known |" in table_markdown(table)

    # On the ninetieth day it can: two of size 8 and three of size 9 that nobody asked for.
    quiet = shop(days=90, shoppers=[])
    runs = [saved(tmp_path, f"longer {name}", quiet) for name in ("one", "other")]
    longer = policies(compare_policies(runs, labels=["one", "other"]))
    assert longer["one"].dead_stock_cents == 25000


# --- The holding rate ---


def test_the_holding_rate_changes_the_holding_cost_and_what_follows_and_nothing_else(
    tmp_path: Path,
) -> None:
    runs = [saved(tmp_path, "full", a_store_with_everything()), saved(tmp_path, "bare", shop())]
    low, high = (
        policies(compare_policies(runs, labels=["full", "bare"], holding_rate=Decimal(rate)))
        for rate in ("0.20", "0.40")
    )
    assert high["full"] == replace(
        low["full"], holding_cost_cents=1600, margin_after_holding_cents=400
    )


@pytest.mark.parametrize("rate", ["-0.1", "20", "NaN"])
def test_a_holding_rate_that_cannot_be_meant_is_refused(tmp_path: Path, rate: str) -> None:
    runs = [saved(tmp_path, name, shop(days=2)) for name in ("one", "other")]
    with pytest.raises(ValueError, match=r"0\.20 is 20% a year"):
        compare_policies(runs, holding_rate=Decimal(rate))


# --- Two currencies ---


def test_american_and_canadian_dollars_are_never_added_up(tmp_path: Path) -> None:
    american = shop(units=(5, 3), store=AMERICAN)
    runs = [saved(tmp_path, name, run(shop(), american)) for name in ("one", "other")]
    table = compare_policies(runs, labels=["one", "other"])
    assert list(table.currencies) == ["CAD", "USD"]
    canada, states = policies(table, "CAD")["one"], policies(table, "USD")["one"]
    assert (canada.stores, canada.revenue_cents, canada.lost_sales_cents) == (1, 36000, 24000)
    assert (states.stores, states.revenue_cents, states.lost_sales_cents) == (1, 60000, 0)


def test_stores_with_the_same_currency_are_added_up(tmp_path: Path) -> None:
    second = shop(units=(5, 3), store=FixtureStore("store-1"))
    runs = [saved(tmp_path, name, run(shop(), second)) for name in ("one", "other")]
    both = policies(compare_policies(runs, labels=["one", "other"]))["one"]
    assert (both.stores, both.revenue_cents, both.requests) == (2, 96000, 10)
    # 100 dollars in the first store and three size 9s in the second.
    assert both.average_stock_cents == 10000 + 15000


# --- The same world ---


def refusal(root: Path, one: RunResult, other: RunResult) -> str:
    runs = [saved(root, "one", one), saved(root, "other", other)]
    with pytest.raises(ValueError) as refused:
        compare_policies(runs, labels=["one", "other"])
    return str(refused.value)


def test_runs_with_another_number_of_visits_are_refused(tmp_path: Path) -> None:
    said = refusal(tmp_path, run(shop(days=2, visits=9)), run(shop(days=2, visits=8)))
    for part in ("not the same world", "store-0", "2026-03-02", "9 visits", "and 8 in"):
        assert part in said, part


def test_runs_from_two_seeds_are_refused(tmp_path: Path) -> None:
    other = run_batch(run_id="run-1", seed=2, scenarios=[shop(days=2)], code_revision="test")
    said = refusal(tmp_path, run(shop(days=2)), other)
    assert "not the same world" in said
    assert "seed" in said


@pytest.mark.parametrize("missing_from", ["the first", "the second"])
def test_a_store_that_is_not_in_every_run_is_refused(tmp_path: Path, missing_from: str) -> None:
    both, alone = run(shop(days=2), shop(days=2, store=AMERICAN)), run(shop(days=2))
    pair = (alone, both) if missing_from == "the first" else (both, alone)
    said = refusal(tmp_path, *pair)
    assert "not the same world" in said
    assert "store-1" in said


@pytest.mark.parametrize(
    ("changed", "word"),
    [
        (FixtureStore(currency="USD"), "currency"),
        (FixtureStore(timezone="America/Halifax"), "time zone"),
    ],
)
def test_a_store_with_another_currency_or_time_zone_is_refused(
    tmp_path: Path, changed: FixtureStore, word: str
) -> None:
    said = refusal(tmp_path, run(shop(days=2)), run(shop(days=2, store=changed)))
    assert f"store-0 has another {word}" in said


def test_runs_over_other_days_are_refused(tmp_path: Path) -> None:
    said = refusal(tmp_path, run(shop(days=2)), run(shop(days=3)))
    assert "store-0 has another number of days" in said
    later = replace(shop(days=2), first_day=in_days(1), demand=WrittenDemand({}))
    said = refusal(tmp_path / "later", run(shop(days=2)), run(later))
    assert "store-0 has another first day" in said


def test_a_run_without_a_count_at_the_door_is_refused(tmp_path: Path) -> None:
    # Without a demand source nobody counts visits, so there is nothing to compare.
    uncounted = run(boot_store(days=2))
    said = refusal(tmp_path, uncounted, uncounted)
    assert "no count of visits for store-0 on 2026-03-02" in said


def test_requests_that_differ_are_reported_and_not_refused(tmp_path: Path) -> None:
    fewer = shop(days=3, shoppers=five_shoppers()[:4])
    runs = [saved(tmp_path, "one", shop(days=3)), saved(tmp_path, "other", fewer)]
    table = compare_policies(runs, labels=["one", "other"])
    assert (table.store_days, table.store_days_with_other_requests) == (3, 1)
    assert "1 of 3 store-days" in table_markdown(table)


def test_other_products_are_reported(tmp_path: Path) -> None:
    runs = [
        saved(tmp_path, "one", shop(days=2)),
        saved(tmp_path, "other", shop(days=2, size_10_launch=in_days(1))),
    ]
    table = compare_policies(runs, labels=["one", "other"])
    assert table.stores_with_other_products == 1
    assert "differ in 1 of 1 stores in the products" in table_markdown(table)


def test_one_run_is_nothing_to_compare(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="at least two runs"):
        compare_policies([saved(tmp_path, "one", shop(days=2))])


def test_a_sale_of_something_that_is_not_in_the_catalog_is_refused(tmp_path: Path) -> None:
    result = run(shop(days=2))
    first, *rest = result.observed.sales
    unknown = (replace(first, variant_id="a hat"), *rest)
    broken = replace(result, observed=replace(result.observed, sales=unknown))
    assert "a hat" in refusal(tmp_path, broken, broken)


# --- The names of the policies ---


def test_without_labels_a_policy_is_named_after_the_options_that_differ(tmp_path: Path) -> None:
    usual = {"buying": True, "adaptive_buying": True, "markdowns": True, "stock_multiplier": 1.0}
    changes = [{}, {"adaptive_buying": False}, {"buying": False, "stock_multiplier": 1.5}]
    runs = [
        saved(tmp_path, f"run {n}", shop(days=2, options=usual | change))
        for n, change in enumerate(changes)
    ]
    table = compare_policies(runs)
    assert [policy.label for policy in table.policies] == [
        "usual settings",
        "no adaptive buying",
        "no buying, stock multiplier 1.5",
    ]
    # markdowns is the same everywhere, so it is not listed.
    assert table.policies[1].options == {
        "adaptive_buying": False,
        "buying": True,
        "stock_multiplier": 1.0,
    }


def test_runs_with_the_same_options_are_numbered(tmp_path: Path) -> None:
    runs = [saved(tmp_path, name, shop(days=2)) for name in ("one", "other")]
    labels = [policy.label for policy in compare_policies(runs).policies]
    assert labels == ["usual settings (run 1)", "usual settings (run 2)"]


@pytest.mark.parametrize("labels", [["only one"], ["the same", "the same"]])
def test_every_run_needs_a_label_of_its_own(tmp_path: Path, labels: list[str]) -> None:
    runs = [saved(tmp_path, name, shop(days=2)) for name in ("one", "other")]
    with pytest.raises(ValueError, match="label"):
        compare_policies(runs, labels=labels)


# --- The command ---


@pytest.fixture
def command(tmp_path: Path) -> list[str]:
    runs = [saved(tmp_path, "one", shop()), saved(tmp_path, "other", shop(units=(9, 3)))]
    return ["--runs", *map(str, runs), "--labels", "lean", "full", "--out", str(tmp_path / "out")]


def test_the_command_writes_both_files_and_prints_a_summary(
    command: list[str], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(command) == 0
    out = tmp_path / "out"
    assert sorted(path.name for path in out.iterdir()) == ["policy_table.json", "policy_table.md"]
    printed = capsys.readouterr().out
    assert "lean" in printed
    assert str(out) in printed

    saved_table = json.loads((out / "policy_table.json").read_text(encoding="utf-8"))
    lean, full = saved_table["currencies"]["CAD"]
    assert (lean["policy"], lean["lost_sales_cents"]) == ("lean", 24000)
    assert (full["policy"], full["lost_sales_cents"]) == ("full", 0)
    assert saved_table["holding_rate"] == 0.2
    written = (out / "policy_table.md").read_text(encoding="utf-8")
    assert "| Sales lost to empty shelves | 240.00 | 0.00 |" in written


def test_the_files_say_first_that_they_hold_hidden_numbers(
    command: list[str], tmp_path: Path
) -> None:
    main(command)
    for name in ("policy_table.json", "policy_table.md"):
        lines = (tmp_path / "out" / name).read_text(encoding="utf-8").splitlines()
        start = " ".join(lines[:4])
        assert "hidden numbers, so a model must never read it" in start, name
        assert "No number here describes a real store" in start, name


def test_the_holding_rate_is_called_an_assumption(command: list[str], tmp_path: Path) -> None:
    main([*command, "--holding-rate", "0.25"])
    written = (tmp_path / "out" / "policy_table.md").read_text(encoding="utf-8")
    assert "25% of its cost a year. That rate is an assumption" in written


def test_every_row_of_the_table_is_explained_under_it_and_in_the_module(
    command: list[str], tmp_path: Path
) -> None:
    main(command)
    written = (tmp_path / "out" / "policy_table.md").read_text(encoding="utf-8")
    for name in decision_table.ROW_NAMES:
        assert f"| {name} |" in written, name
        assert f"- **{name}.**" in written, name
        assert f"- **{name}.**" in decision_table.__doc__, name


def test_a_folder_that_exists_is_never_written_over(
    command: list[str], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "out").mkdir()
    assert main(command) == 2
    assert "already" in capsys.readouterr().err
    assert list((tmp_path / "out").iterdir()) == []


def test_a_refusal_is_printed_in_plain_words_and_leaves_no_folder(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    runs = [
        saved(tmp_path, "one", shop(days=2)),
        saved(tmp_path, "other", shop(days=2, visits=8)),
    ]
    assert main(["--runs", *map(str, runs), "--out", str(tmp_path / "out")]) == 2
    assert "not the same world" in capsys.readouterr().err
    assert not (tmp_path / "out").exists()
