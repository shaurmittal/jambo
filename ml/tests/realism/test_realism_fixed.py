"""Numbers with one value in every store, on hand-made manifests."""

from jambo_ml.simulate.realism.fixed import markdown, values_per_number


def store(days: int, late: float, supplier: str = "supplier-1", **resolved: object) -> dict:
    drawn = {"supplier_terms": {supplier: {"lead_days": days}}} | resolved
    return {"source": {"resolved": drawn, "interim": {"late": late, "rule": "words"}}}


def test_a_number_that_all_stores_share_is_told_from_one_that_differs() -> None:
    stores = [store(7, 0.03), store(14, 0.03, "supplier-2")]
    assert values_per_number(stores) == {
        "interim.late": (0.03,),
        "resolved.supplier_terms.*.lead_days": (7, 14),
    }


def test_what_each_supplier_does_is_counted_over_all_suppliers() -> None:
    one = store(7, 0.03, supplier_habits={"supplier-1": {"net_days": 30, "pack": 2}})
    two = store(7, 0.03, supplier_habits={"supplier-2": {"net_days": 14, "pack": 6}})
    one["source"]["interim"]["net_days"] = {"supplier-1": 30}
    two["source"]["interim"]["net_days"] = {"supplier-2": 14}
    found = values_per_number([one, two])
    assert found["resolved.supplier_habits.*.net_days"] == (14, 30)
    assert found["resolved.supplier_habits.*.pack"] == (2, 6)
    assert found["interim.net_days.*"] == (14, 30)


def test_switches_words_and_missing_values_are_no_numbers() -> None:
    stores = [store(7, 0.03, on=True, note="x", nothing=None, steps=[4, 500])] * 2
    assert "resolved.on" not in values_per_number(stores)
    assert "resolved.note" not in values_per_number(stores)
    assert "resolved.nothing" not in values_per_number(stores)
    assert values_per_number(stores)["resolved.steps"] == (4, 500)


def test_few_values_are_listed_and_many_are_not() -> None:
    stores = [store(7, n / 100, wide=n) for n in range(30)]
    text = markdown(values_per_number(stores), len(stores))
    same, few = text.split("## A few values")
    assert "resolved.supplier_terms.*.lead_days | 7 |" in same
    assert "wide" not in text
    assert "lead_days" not in few
