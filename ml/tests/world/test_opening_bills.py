from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.opening_bills import DAYS_BETWEEN, OldBill, opening_bills

D = date(2026, 1, 5)


def bills(store: int = 0, *, days: int = 30, a_week: float = 70_000) -> tuple[OldBill, ...]:
    return opening_bills(1, f"s{store}", D, buys={"a": a_week}, net_days={"a": days})


def test_a_shop_owes_what_it_buys_while_its_supplier_waits() -> None:
    for days in (14, 30, 60):
        owed = sum(bill.cents for store in range(2_000) for bill in bills(store, days=days))
        assert owed / 2_000 == pytest.approx(10_000 * days, rel=0.08)


def test_every_bill_is_for_goods_that_came_and_is_still_open() -> None:
    found = [bill for store in range(300) for bill in bills(store)]
    assert all(bill.came < D <= bill.due for bill in found)
    assert all(bill.due - bill.came == timedelta(days=30) for bill in found)
    assert {bill.due for bill in found} == {D + timedelta(days=n) for n in range(30)}
    assert min(bill.cents for bill in found) == 10_000 * DAYS_BETWEEN[0]
    assert max(bill.cents for bill in found) == 10_000 * DAYS_BETWEEN[1]


def test_who_wants_the_money_at_once_has_no_open_bill() -> None:
    assert not any(bills(store, days=0) for store in range(50))
    assert not bills(a_week=0)


def test_suppliers_do_not_change_each_other() -> None:
    both = opening_bills(
        1, "s0", D, buys={"b": 7_000, "a": 70_000}, net_days={"a": 30, "b": 60, "c": 9}
    )
    assert tuple(bill for bill in both if bill.supplier_id == "a") == bills()
    assert [bill.due for bill in both] == sorted(bill.due for bill in both)
    assert {bill.supplier_id for bill in both} == {"a", "b"}
    assert bills(1) != bills()
    # Each supplier's boxes came on days of their own.
    alike = opening_bills(1, "s0", D, buys=dict.fromkeys("ab", 7_000), net_days={"a": 60, "b": 60})
    days = [{bill.came for bill in alike if bill.supplier_id == name} for name in "ab"]
    assert days[0] != days[1]


def test_what_makes_no_sense_is_refused() -> None:
    for buys, net_days in (({"a": -1.0}, {"a": 30}), ({"a": 1.0}, {}), ({"a": 1.0}, {"a": -1})):
        with pytest.raises(ValueError):
            opening_bills(1, "s", D, buys=buys, net_days=net_days)
    with pytest.raises(ValueError):
        opening_bills(1, " ", D, buys={}, net_days={})
