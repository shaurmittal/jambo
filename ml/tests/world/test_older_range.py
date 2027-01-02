"""Some of an older shop's range is last year's on the first day (OLDER-RANGE.md)."""

from datetime import date

import pytest

from jambo_ml.simulate.world.older_range import OLDEST, years_there

ITEMS = {(f"style-{n}", "black"): 0.95 if n % 2 else 0.3 for n in range(4000)}


def test_a_shop_that_renews_everything_has_nothing_old_and_one_that_never_does_only_old() -> None:
    assert years_there(1, "s", ITEMS, 1.0) == {}
    assert set(years_there(1, "s", ITEMS, 0.0).values()) == {OLDEST}


def test_as_many_are_old_as_the_rule_says_and_mostly_what_goes_on_selling() -> None:
    years = years_there(1, "s", ITEMS, 0.4)
    for kept, last in ((0.95, "13579"), (0.3, "02468")):
        older = sum(item[0][-1] in last for item in years) / 2000
        assert older == pytest.approx(0.6 * kept / (0.4 + 0.6 * kept), abs=0.04)
    assert years == years_there(1, "s", ITEMS, 0.4) != years_there(1, "t", ITEMS, 0.4)


@pytest.mark.parametrize(("store", "new"), [(" ", 0.5), ("s", -0.1), ("s", 1.1)])
def test_it_refuses_what_cannot_be(store: str, new: float) -> None:
    with pytest.raises(ValueError, match="missing store identity or impossible share"):
        years_there(1, store, {}, new)


def test_years_go_back_on_the_same_day_of_the_year() -> None:
    from jambo_ml.simulate.world.older_range import _before

    assert _before(date(2028, 2, 29), 1) == date(2027, 2, 28)
    assert _before(date(2026, 9, 7), 3) == date(2023, 9, 7)
