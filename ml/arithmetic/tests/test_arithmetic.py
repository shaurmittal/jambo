"""Small cases worked out by hand. No simulator and no data on disk."""

from datetime import UTC, date, datetime, timedelta

import polars as pl
import pytest

from arithmetic import buying, cash, deadstock, stock, suppliers
from arithmetic.shop import seen

DAY = date(2026, 6, 30)


def at(day: date, hour: int = 15) -> datetime:
    return datetime(day.year, day.month, day.day, hour, tzinfo=UTC)


def rows(data: list[dict], **types: pl.DataType) -> pl.DataFrame:
    for r in data:
        r.setdefault("available_at", at(r["day"]))
        r.setdefault("at", r["available_at"])
    return pl.DataFrame(data, schema_overrides=types, infer_schema_length=None)


def ago(days: int) -> date:
    return DAY - timedelta(days=days)


def catalog(*items: tuple[str, str, int, date]) -> pl.DataFrame:
    """(style, size, cost, launch)"""
    return rows(
        [
            {
                "day": a_launch,
                "available_at": at(ago(900)),
                "variant_id": f"{style}/{size}",
                "style_id": style,
                "color": "red",
                "size": size,
                "cost_cents": cost,
                "launch_day": a_launch,
            }
            for style, size, cost, a_launch in items
        ]
    )


def sales(*items: tuple[str, int, int]) -> pl.DataFrame:
    """(size, days ago, units)"""
    return rows([{"variant_id": v, "day": ago(d), "units": n} for v, d, n in items])


def snapshot(**units: int) -> pl.DataFrame:
    return rows([{"variant_id": v, "day": DAY, "recorded_units": n} for v, n in units.items()])


def days(first: int) -> pl.DataFrame:
    return rows([{"day": ago(n)} for n in range(first, -1, -1)])


# ---- what a shop knows


def test_a_sale_typed_in_later_is_not_known_yet() -> None:
    shop = {
        "stores": pl.DataFrame({"timezone": ["America/New_York"], "available_at": [at(ago(9))]}),
        "sales": rows(
            [
                # 11 in the evening in New York is the next day in UTC. It still counts.
                {"variant_id": "a", "day": DAY, "available_at": at(DAY + timedelta(1), 3)},
                {"variant_id": "b", "day": DAY, "available_at": at(DAY + timedelta(1), 4)},
                {"variant_id": "c", "day": DAY, "available_at": at(DAY + timedelta(3))},
            ]
        ),
    }
    assert seen(shop, DAY)["sales"]["variant_id"].to_list() == ["a"]


# ---- slow shoes


def test_weeks_of_stock_go_by_the_best_pace() -> None:
    known = {
        "catalog": catalog(("x", "mens-9", 1000, ago(600)), ("boot", "mens-9", 2000, ago(600))),
        "snapshots": snapshot(**{"x/mens-9": 20, "boot/mens-9": 12}),
        # x sold 5 in 13 weeks: 10 in 26. The boot sold 12 in the coming half of last year.
        "sales": sales(("x/mens-9", 10, 5), ("boot/mens-9", 200, 12)),
        "store_days": days(600),
    }
    got = {r["style_id"]: r for r in deadstock.slow_shoes(known, DAY).to_dicts()}
    assert got["x"]["weeks"] == pytest.approx(26 * 20 / 10.5)
    assert got["x"]["likely_left"] == 10
    assert got["x"]["left_cents"] == 10_000
    assert got["boot"]["likely_left"] == 0


def test_the_most_money_left_comes_first_and_an_empty_shoe_is_not_listed() -> None:
    known = {
        "catalog": catalog(
            ("cheap", "mens-9", 100, ago(99)),
            ("dear", "mens-9", 900, ago(99)),
            ("gone", "mens-9", 900, ago(99)),
        ),
        "snapshots": snapshot(**{"cheap/mens-9": 5, "dear/mens-9": 3, "gone/mens-9": 0}),
        "sales": sales(("gone/mens-9", 3, 1)),
        "store_days": days(600),
    }
    assert deadstock.slow_shoes(known, DAY)["style_id"].to_list() == ["dear", "cheap"]


def test_a_broken_run_has_under_a_third_of_its_sizes() -> None:
    run = [(s, f"mens-{n}", 100, ago(99)) for s in ("broken", "fine") for n in (7, 8, 9, 10)]
    known = {
        "catalog": catalog(*run),
        "snapshots": snapshot(**{"broken/mens-7": 2, "fine/mens-7": 1, "fine/mens-8": 1}),
        "sales": sales(("fine/mens-7", 3, 1)),
    }
    assert deadstock.broken_runs(known, DAY)["style_id"].to_list() == ["broken"]


# ---- buying


def test_usual_demand_is_half_recent_and_half_last_year() -> None:
    known = {
        "catalog": catalog(("old", "mens-9", 100, ago(600)), ("new", "mens-9", 100, ago(41))),
        "snapshots": snapshot(**{"old/mens-9": 1}),
        # old: 13 in 13 weeks is 4 in 4, and 6 then. new: 3 in its 6 weeks is 2 in 4.
        "sales": sales(("old/mens-9", 50, 13), ("old/mens-9", 350, 6), ("new/mens-9", 5, 3)),
        "store_days": days(500),
    }
    got = dict(buying.usual_demand(known, DAY, 28).select("style_id", "expected").iter_rows())
    assert got == {"old": 5.0, "new": 2.0}
    # A shop that is not a year old has no last year to look at.
    got = buying.usual_demand({**known, "store_days": days(200)}, DAY, 28)
    assert dict(got.select("style_id", "expected").iter_rows()) == {"old": 4.0, "new": 2.0}


def test_a_shoe_of_one_week_is_judged_by_that_week() -> None:
    """The Mac's cases: one week old, 4 sold, 20 left. It said 61 weeks, and 4 pairs in 13."""
    known = {
        "catalog": catalog(("new", "mens-9", 100, ago(6)), ("old", "mens-9", 100, ago(600))),
        "snapshots": snapshot(**{"new/mens-9": 20, "old/mens-9": 1}),
        "sales": sales(("new/mens-9", 2, 4)),
        "store_days": days(600),
    }
    slow = deadstock.slow_shoes(known, DAY)
    assert slow["style_id"].to_list() == ["old", "new"]  # too new to be first
    new = slow.row(1, named=True)
    assert new["weeks"] == pytest.approx(5, abs=0.1)
    assert (new["likely_left"], new["too_new"]) == (0, True)
    assert slow["too_new"].to_list() == [False, True]
    got = buying.usual_demand(known, DAY, 91).filter(pl.col("style_id") == "new")
    assert got["expected"].item() == pytest.approx(52)


def test_share_out_loses_no_pair() -> None:
    assert buying.share_out(10, {"8": 1, "9": 1, "10": 1}) == {"8": 4, "9": 3, "10": 3}
    assert buying.share_out(7, {"8": 0.5, "9": 0.3, "10": 0.2}) == {"8": 4, "9": 2, "10": 1}
    with pytest.raises(ValueError):
        buying.share_out(3, {"8": 0})


def test_sizes_are_shared_within_their_kind() -> None:
    known = {
        "catalog": catalog(*((("x", s, 100, ago(600))) for s in ("mens-9", "mens-10", "kids-1"))),
        "sales": sales(
            ("x/mens-9", 5, 3), ("x/mens-10", 5, 1), ("x/kids-1", 5, 9), ("x/mens-10", 400, 99)
        ),
    }
    got = dict(buying.size_shares(known, DAY).select("size", "share").iter_rows())
    assert got == {"mens-9": 0.75, "mens-10": 0.25, "kids-1": 1.0}


def test_how_many_to_order() -> None:
    # 2 a week, two weeks until it comes and six after: 16. There are 5 and 3 are coming.
    assert buying.how_many(2, 14, 6, 5, 3) == buying.Reorder(8, 8.0, False)
    assert buying.how_many(2, 14, 6, 5, 3, pack=6).units == 12
    assert buying.how_many(2, 14, 6, 30, 0).units == 0
    # A record below zero is a wrong record and no debt of pairs.
    assert buying.how_many(1, 0, 4, -3, 0).units == 4
    assert buying.how_many(0, 14, 6, 0, 0) == buying.Reorder(0, None, False)


def test_a_box_that_is_years_of_a_slow_size_says_so() -> None:
    """The Mac's case: one pair in 20 weeks, and boxes of 12."""
    got = buying.how_many(1 / 20, 14, 6, 0, 0, pack=12)
    assert (got.units, got.weeks, got.too_much) == (12, pytest.approx(240), True)
    # Much stock and no order is a slow shoe and no order that is too large.
    assert not buying.how_many(1 / 20, 14, 6, 9, 0, pack=12).too_much


def test_an_order_is_filled_up_with_what_runs_out_first() -> None:
    fast = buying.Line("fast", 2, 2, 1.0, 5_000)
    slow = buying.Line("slow", 1, 9, 0.5, 5_000)
    got = buying.fill_up((fast, slow), 25_000, most_weeks=12)
    assert got is not None
    assert [x.units for x in got] == [4, 1]
    # Nothing more may be added without holding over 12 weeks: wait.
    assert buying.fill_up((fast, slow), 90_000, most_weeks=12) is None
    assert buying.fill_up((fast, slow), 10_000, most_weeks=12) == (fast, slow)


def test_a_cheap_pair_that_nobody_needs_saves_nothing() -> None:
    assert buying.closeout(6.9, 2, 1, 10, 5_000, 3_000) == (3, 6_000)
    assert buying.closeout(6.9, 2, 1, 2, 5_000, 3_000) == (2, 4_000)
    assert buying.closeout(2, 5, 0, 10, 5_000, 3_000) == (0, 0)
    assert buying.closeout(9, 0, 0, 10, 5_000, 5_000) == (0, 0)


# ---- deliveries, bills, counts


def delivery(
    typed: int, billed: int | None, ordered: int = 6, cancelled: int = 0, extra: tuple = ()
) -> dict:
    receipts = [
        {
            "day": ago(5),
            "delivery_id": "o/final",
            "order_id": "o",
            "variant_id": "v",
            "received_units": typed,
            "cancelled_units": cancelled,
        },
        *extra,
    ]
    bill = [] if billed is None else [billed]
    lines = [
        {
            "day": ago(5),
            "kind": "invoice",
            "reference": "brand/receipt/o/final",
            "cents": b * 1000,
            "due_day": ago(-25),
        }
        for b in bill
    ] or [{"day": ago(9), "kind": "sale", "reference": "s", "cents": 5, "due_day": None}]
    order = {
        "day": ago(20),
        "order_id": "o",
        "variant_id": "v",
        "supplier_id": "brand",
        "units": ordered,
        "unit_cost_cents": 1000,
        "promised_day": ago(5),
    }
    return {
        "purchase_orders": rows([order]),
        "receipts": rows(receipts),
        "postings": rows(lines, due_day=pl.Date),
    }


@pytest.mark.parametrize(
    ("typed", "billed", "cancelled", "verdict"),
    [
        (6, 6, 0, None),
        (9, 6, 0, "ask"),  # order and bill agree on 6
        (4, 4, 0, "look"),  # two are still to come
        (4, 4, 2, None),  # two will never come, and the shop was told
        (6, 7, 0, "look"),  # the bill alone is off
        (9, None, 0, "ask"),  # no bill, and the order says 6
        (0, 6, 0, "ask"),  # six were billed and none was booked in
    ],
)
def test_check_deliveries(
    typed: int, billed: int | None, cancelled: int, verdict: str | None
) -> None:
    got = stock.check_deliveries(delivery(typed, billed, cancelled=cancelled))
    assert got["verdict"].to_list() == [verdict]


def test_a_later_part_does_not_change_what_was_said_that_morning() -> None:
    later = {
        "day": ago(1),
        "delivery_id": "o/two",
        "order_id": "o",
        "variant_id": "v",
        "received_units": 2,
        "cancelled_units": 0,
    }
    got = stock.check_deliveries(delivery(4, 4, extra=(later,))).sort("at")
    # The second part has no bill here, and it fits the order.
    assert got["verdict"].to_list() == ["look", None]


def test_check_bills() -> None:
    got = suppliers.check_bills(delivery(6, 7))
    assert got["off_cents"].to_list() == [1000]
    assert suppliers.check_bills(delivery(6, 6))["off_cents"].to_list() == [0]
    assert suppliers.check_bills(delivery(6, None)).is_empty()


def counted_shop(**more: pl.DataFrame) -> dict:
    return {
        "catalog": catalog(("a", "mens-9", 100, ago(99)), ("b", "mens-9", 900, ago(99))),
        "snapshots": snapshot(**{"a/mens-9": 30, "b/mens-9": 10}),
        "adjustments": rows(
            [{"day": ago(3), "variant_id": "a/mens-9", "delta_units": n} for n in (-3, 1, 0)]
            + [{"day": ago(1), "variant_id": "b/mens-9", "delta_units": -7}]
        ),
        "postings": books((9, "sale", "s", 1, None)),
        "sales": sales(("a/mens-9", 2, 1), ("b/mens-9", 5, 1)),
        "receipts": rows([{"day": ago(50), "variant_id": "b/mens-9", "received_units": 1}]),
        "store_days": days(99),
    } | more


def test_what_a_bulk_buyer_or_a_brand_took_did_not_vanish() -> None:
    assert stock.vanished(counted_shop()) == pytest.approx(22.5)
    sold_off = books((1, "clearing", f"clearing/b/mens-9/{ago(1)}", 800, None))
    assert stock.vanished(counted_shop(postings=sold_off)) == pytest.approx(5.0)

    def asked(day: int, agreed: bool) -> pl.DataFrame:
        return rows([{"day": ago(day), "variant_id": "b/mens-9", "agreed": agreed}])

    assert stock.vanished(counted_shop(brand_deals=asked(2, True))) == pytest.approx(5.0)
    assert stock.vanished(counted_shop(brand_deals=asked(2, False))) == pytest.approx(22.5)
    assert stock.vanished(counted_shop(brand_deals=asked(40, True))) == pytest.approx(22.5)


def test_pairs_that_were_typed_in_and_never_came_are_not_stolen() -> None:
    # Ordered 6, billed 4 and typed in as 7: 3 of the 9 pairs that a count misses were never there.
    assert stock.typed_too_many(delivery(7, 4)) == pytest.approx(3)
    # Two typed in too few. And a bill alone that says something else may be the wrong one.
    assert stock.typed_too_many(delivery(4, 6)) == pytest.approx(-2)
    assert stock.typed_too_many(delivery(6, 7)) == 0
    assert stock.typed_too_many(delivery(7, None)) == 0


def test_a_size_that_was_counted_does_not_come_again_until_it_moves() -> None:
    """The Mac's case. b is by far the dearer one, and nothing moved since its count."""
    assert stock.count_next(counted_shop(), DAY)["variant_id"].to_list() == ["a/mens-9"]
    moved = sales(("a/mens-9", 2, 1), ("b/mens-9", 0, 1))
    got = stock.count_next(counted_shop(sales=moved), DAY)["variant_id"].to_list()
    assert got == ["b/mens-9", "a/mens-9"]


# ---- brands


def brand_shop(late_days: list[int | None]) -> dict:
    """One box a week from one brand, each promised after ten days."""
    orders, got = [], []
    for i, late in enumerate(late_days):
        placed = ago(200 - 7 * i)
        promised = placed + timedelta(10)
        o = {"order_id": f"o{i}", "variant_id": "v", "supplier_id": "brand", "units": 5}
        orders.append({**o, "day": placed, "unit_cost_cents": 1, "promised_day": promised})
        if late is not None:
            r = {"order_id": f"o{i}", "received_units": 5, "cancelled_units": 0}
            got.append({**r, "day": promised + timedelta(late), "delivery_id": f"o{i}/final"})
    return {"purchase_orders": rows(orders), "receipts": rows(got)}


def test_a_brand_score_is_pulled_to_the_average() -> None:
    got = suppliers.brand_scores(brand_shop([0, 2, 3, None]), DAY).to_dicts()[0]
    # Two days over is in time, three is late, and the one that never came is late.
    assert (got["boxes"], got["late"], got["too_few"]) == (4, pytest.approx(0.5), True)
    assert got["short"] == 0


def test_three_reasons_why_a_line_does_not_come() -> None:
    def line(order: str, ordered: int, promised: int, day: int, got: int, gone: int) -> tuple:
        about = {"order_id": order, "day": ago(ordered), "promised_day": ago(promised)}
        bought = {**about, "supplier_id": "b", "units": got + gone}
        came = {"order_id": order, "delivery_id": order, "day": ago(day)}
        return bought, {**came, "received_units": got, "cancelled_units": gone}

    both = [
        line("in the box", 60, 40, 40, 6, 0),
        line("not in the box", 60, 40, 40, 0, 2),
        line("half of it", 60, 40, 40, 3, 1),
        line("gave up", 60, 40, 30, 0, 4),
        line("brand has none", 60, 40, 57, 0, 5),
    ]
    shop = {
        "purchase_orders": pl.DataFrame([x for x, _ in both]),
        "receipts": pl.DataFrame([x for _, x in both]),
    }
    got = suppliers.why_missing(shop)
    assert dict(got.select("order_id", "why").iter_rows()) == {
        "not in the box": "short",
        "half of it": "short",
        "gave up": "called off",
        "brand has none": "refused",
    }
    assert suppliers.boxes(shop).select("lines", "short", "came").rows() == [(3, True, ago(40))]


def test_further_wait() -> None:
    shop = brand_shop([0, 0, *range(8, 20)])
    # Twelve boxes were a week over. They came 1 to 12 days after that.
    assert suppliers.further_wait(shop, 7) == (6.5, 11.0)
    assert suppliers.further_wait(shop, 15) is None


# ---- money


def books(*lines: tuple) -> pl.DataFrame:
    """(days ago, kind, reference, cents, due in days)"""
    return rows(
        [
            {
                "day": ago(d),
                "kind": k,
                "reference": r,
                "cents": c,
                "due_day": None if due is None else ago(-due),
            }
            for d, k, r, c, due in lines
        ],
        due_day=pl.Date,
    )


def money_shop() -> dict:
    return {
        "postings": books(
            (40, "invoice", "b/receipt/1", 700, -10),  # overdue
            (20, "invoice", "b/receipt/2", 500, 10),
            (19, "credit", "b/receipt/2", 100, None),
            (20, "invoice", "b/receipt/3", 900, 45),
            (20, "invoice", "b/receipt/4", 300, 5),
            (1, "payment", "b/receipt/4", 300, None),
            (25, "invoice", "landlord/june", 1000, -25),
            (25, "payment", "landlord/june", 1000, None),
            (10, "sale", "s1", 4000, None),
            (9, "refund", "s1", 200, None),
            (8, "owner", "owner/pay", 300, None),
        ),
        "cash": rows([{"day": DAY, "cash_cents": 3600}]),
        "purchase_orders": rows(
            [
                {
                    "day": ago(3),
                    "order_id": "o",
                    "supplier_id": "c",
                    "units": 4,
                    "unit_cost_cents": 50,
                    "promised_day": ago(0),
                },
                {
                    "day": ago(3),
                    "order_id": "far",
                    "supplier_id": "c",
                    "units": 4,
                    "unit_cost_cents": 50,
                    "promised_day": ago(-20),
                },
            ]
        ),
        "receipts": rows(
            [
                {
                    "day": ago(1),
                    "order_id": "o",
                    "received_units": 1,
                    "cancelled_units": 0,
                    "delivery_id": "o/part",
                }
            ]
        ),
    }


def test_bills_that_are_due() -> None:
    shop = money_shop()
    assert cash.open_bills(shop, DAY)["open_cents"].to_list() == [700, 400, 900]
    assert cash.bills_due(shop, DAY, 0) == 700
    assert cash.bills_due(shop, DAY, 30) == 1100
    assert cash.bills_due(shop, DAY, 60) == 2000


def test_overdue_bills_that_could_be_paid_tonight() -> None:
    shop = money_shop()
    extra = books(
        (60, "invoice", "b/receipt/0", 2000, -30), (50, "invoice", "b/receipt/9", 2000, -5)
    )
    shop["postings"] = pl.concat([shop["postings"], extra])
    got = cash.overdue(shop, DAY).select("reference", "can_pay_now").rows()
    # 3600 in the bank, and the rent of 1000 is due again within two weeks. 2600 pays the first.
    assert got == [("b/receipt/0", True), ("b/receipt/1", False), ("b/receipt/9", False)]


def test_tomorrows_wages_come_before_a_brand() -> None:
    """The Mac's case: 2000 in the bank, a brand's 1500 is overdue, and wages of 1800 tomorrow."""

    def can_pay(*wages: tuple) -> bool:
        shop = {
            "cash": rows([{"day": DAY, "cash_cents": 2000}]),
            "postings": books((40, "invoice", "b/receipt/1", 1500, -10), *wages),
        }
        return cash.overdue(shop, DAY)["can_pay_now"].item()

    assert can_pay()
    assert not can_pay((1, "invoice", "staff/june", 1800, 1))
    # Not in the books yet, but paid on that day of last month.
    may = [(29, kind, "staff/may", 1800, due) for kind, due in (("invoice", 0), ("payment", None))]
    assert not can_pay(*may)
    assert can_pay((1, "invoice", "staff/july", 1800, 31))


def test_the_rest_of_a_bill_paid_in_part_is_a_question_and_no_late_bill() -> None:
    shop = money_shop()
    extra = books(
        (60, "invoice", "b/receipt/0", 900, -30), (31, "payment", "b/receipt/0", 800, None)
    )
    shop["postings"] = pl.concat([shop["postings"], extra])
    assert cash.in_question(shop, DAY)["open_cents"].to_list() == [100]
    assert cash.overdue(shop, DAY)["open_cents"].to_list() == [700]
    assert cash.bills_due(shop, DAY, 0) == 700


def test_weeks_in_the_bank() -> None:
    # 300 + 1000 + 200 + 300 went out in 13 weeks.
    old = {**money_shop(), "store_days": days(500)}
    assert cash.weeks_in_the_bank(old, DAY) == pytest.approx(3600 / (1800 / 13))


def test_a_young_shop_is_judged_by_the_weeks_it_has() -> None:
    """The Mac's case: five weeks old, pays 1000 a week, has 2000. It said 5.2 weeks."""
    shop = {
        "cash": rows([{"day": DAY, "cash_cents": 2000}]),
        "postings": books(*((7 * n, "payment", f"p{n}", 1000, None) for n in range(5))),
        "store_days": days(34),
    }
    assert cash.weeks_in_the_bank(shop, DAY) == pytest.approx(2)
    assert cash.weeks_in_the_bank({**shop, "store_days": days(20)}, DAY) is None


def test_free_for_stock() -> None:
    got = cash.free_for_stock(money_shop(), DAY, reserve_cents=500)
    # 31 days from tomorrow is out of the 30: nothing that is on the way has to be paid by then.
    assert got.on_the_way == 0
    assert (got.bank, got.takings, got.bills, got.other, got.owner) == (3600, 4000, 1100, 1000, 300)
    assert got.cents == 3600 + 4000 - 200 - 1100 - 1000 - 300 - 500
    assert got.short_cents == 0
    wide = cash.free_for_stock(money_shop(), DAY, reserve_cents=0, days=31)
    assert wide.on_the_way == 150
    # Nothing free, and 4800 short: two different evenings.
    short = cash.free_for_stock(money_shop(), DAY, reserve_cents=500 + got.cents + 4800)
    assert (short.cents, short.short_cents) == (0, 4800)
