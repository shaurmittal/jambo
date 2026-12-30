from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.suppliers import SupplierTerms, opening_pack_limit, supplier_terms

DAY = date(2026, 1, 5)
A, B = (
    replace(row, opening_units=8, cost_cents=100) for row in catalog(42, business(42, 0), DAY)[:2]
)


def test_reference_terms_match_the_runtime_draws() -> None:
    assert supplier_terms(42, "supplier-0") == SupplierTerms(14, 1, 1)
    assert supplier_terms(42, "supplier-1") == SupplierTerms(28, 12, 12)
    assert supplier_terms(42, "supplier-3") == SupplierTerms(28, 6, 6)


@pytest.mark.parametrize(
    ("limit", "expected"), [(1, 1), (2, 2), (3, 3), (5, 4), (8, 6), (11, 6), (12, 12), (50, 12)]
)
def test_negotiate_only_whole_divisors_of_the_pack(limit: int, expected: int) -> None:
    offer = supplier_terms(42, "supplier-1", pack_limit=limit)
    assert offer.at_cost(137) == Terms(137, expected, expected, 28)
    assert supplier_terms(42, "supplier-0", pack_limit=limit).pack == 1
    assert supplier_terms(42, "supplier-1").pack == 12


def test_depth_and_cash_apply_to_active_sizes_including_opening_zeros() -> None:
    future = replace(A, launch=DAY + timedelta(days=1), opening_units=0, cost_cents=10000)
    empty = replace(B, opening_units=0, cost_cents=300)
    assert opening_pack_limit([A, empty], DAY, cash_cents=1600) == 4
    assert opening_pack_limit([empty, A], DAY, cash_cents=1599) == 3
    assert opening_pack_limit([A, B], DAY, cash_cents=10000) == 8
    assert opening_pack_limit([future, A, B], DAY, cash_cents=10000) == 8
    assert opening_pack_limit([], DAY, cash_cents=10000) == 1
    assert opening_pack_limit([future], DAY, cash_cents=10000) == 1
    assert opening_pack_limit([A], DAY, cash_cents=0) == 1


@pytest.mark.parametrize("bad", [True, 0, -1, 2.5])
def test_invalid_contract(bad: int | float) -> None:
    with pytest.raises(ValueError):
        supplier_terms(42, "x", pack_limit=bad)
    with pytest.raises(ValueError):
        SupplierTerms(1, 1, bad)
    with pytest.raises(ValueError):
        opening_pack_limit([replace(A, cost_cents=bad)], DAY, cash_cents=10)


def test_invalid_store_or_balance() -> None:
    with pytest.raises(ValueError):
        supplier_terms(42, "")
    with pytest.raises(ValueError):
        supplier_terms(42, "  ")
    for row in (A, replace(B, store_id="x"), replace(B, opening_units=-1)):
        with pytest.raises(ValueError):
            opening_pack_limit([A, row], DAY, cash_cents=100)
    for cash in (True, -1, 7.5):
        with pytest.raises(ValueError):
            opening_pack_limit([A], DAY, cash_cents=cash)


def test_opening_cash_uses_cost_and_retail_with_separate_integer_rounding() -> None:
    from jambo_ml.simulate.world.suppliers import opening_cash_cents

    a = replace(A, cost_cents=101, price_cents=209, opening_units=3)
    b = replace(B, cost_cents=54, price_cents=127, opening_units=2)
    assert opening_cash_cents([]) == 0
    assert opening_cash_cents([a, b]) == (303 + 108) // 2 + 4 * (627 + 254) // 13
    assert opening_cash_cents([b, a]) == opening_cash_cents([a, b])
    for bad in (
        replace(b, store_id="other"),
        replace(b, opening_units=-1),
        replace(b, price_cents=0),
    ):
        with pytest.raises(ValueError):
            opening_cash_cents([a, bad])
