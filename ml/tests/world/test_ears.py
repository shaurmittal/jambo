"""An owner who hears of some of those they lost."""

import pytest

from jambo_ml.simulate.world.hears import Ears, HearsRule, as_sales, hears_rule

NEXT = {"9": ("8", "10")}


def heard(rule: HearsRule, asks_today: int) -> list[str]:
    ears = Ears(42, "store-1", rule, NEXT, usual_asks=20)
    told = (ears.heard_as(f"r{n}", "9", asks_today) for n in range(2000))
    return [one for one in told if one is not None]


def test_a_full_shop_passes_less_on_though_the_same_people_asked() -> None:
    rule = HearsRule(0.5, 0.8, 0.2, 0.1, 0.5, notebook=True)
    quiet, crowded = heard(rule, 10), heard(rule, 60)
    assert len(crowded) < 0.5 * len(quiet) < 0.5 * 2000


def test_now_and_then_it_is_the_size_beside() -> None:
    told = heard(HearsRule(1, 1, 1, 0.1, 0.5, notebook=True), 10)
    wrong = [one for one in told if one != "9"]
    assert len(told) == 2000 and set(wrong) == {"8", "10"} and 120 < len(wrong) < 280


def test_a_shop_where_nobody_speaks_hears_nothing() -> None:
    assert heard(HearsRule(0, 1, 1, 0, 1, notebook=True), 10) == []


def test_some_shops_keep_a_notebook() -> None:
    books = sum(hears_rule(42, f"store-{n}").notebook for n in range(400))
    assert 60 < books < 140


def test_what_was_heard_counts_over_the_days_that_were_looked_at() -> None:
    # 3 sold in the week that 4 days on the shelf count as, 9 asked for on empty days: 12 in 28
    # days is the pace of 3 in 7, which the sales show already.
    assert as_sales(3, 9, 7, 28) == 0
    # 2 sold in 20 days there, 6 asked for in the 8 empty ones: 8 in 28 days is 6 in 20.
    assert as_sales(2, 6, 20, 28) == 4
    # A size that was there all the time: what was heard goes on top, as before.
    assert as_sales(5, 3, 28, 28) == 3
    assert as_sales(0, 6, 28, 28) == 6


def test_what_was_heard_never_takes_a_sale_away_and_nothing_heard_adds_nothing() -> None:
    for sold in (0, 1, 7, 40):
        for there in (7, 14, 28):
            assert as_sales(sold, 0, there, 28) == 0
            added = [as_sales(sold, heard, there, 28) for heard in (0, 1, 3, 9, 30)]
            assert added == sorted(added)
            assert added[0] == 0


def test_the_pace_with_what_was_heard_is_never_above_all_that_was_wanted_a_day() -> None:
    """Units over days on the shelf, with it, stays at or under the higher of the two paces."""
    for sold, heard, there in ((3, 9, 7), (0, 12, 7), (10, 2, 14), (1, 1, 21), (4, 40, 7)):
        pace = (sold + as_sales(sold, heard, there, 28)) / there
        higher = max(sold / there, (sold + heard) / 28)
        assert pace <= higher + 0.5 / there


def test_impossible_days_are_refused() -> None:
    for bad in ((-1, 0, 7, 28), (0, -1, 7, 28), (0, 0, 0, 28), (0, 0, 29, 28)):
        with pytest.raises(ValueError):
            as_sales(*bad)
