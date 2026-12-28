"""Shoppers who choose from what is there: who asks by name, who finds something, who leaves."""

from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import date
from statistics import mean, median

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import SizeMenu, prepare
from jambo_ml.simulate.world.on_the_wall import Asks, OnTheWall, Wants, on_the_wall, what_they_ask
from jambo_ml.simulate.world.shopper import preferences

D = date(2026, 3, 2)
RULE = OnTheWall(by_name=0.5, half_life_days=30.0, finds=0.6)
NEVER_BY_NAME = replace(RULE, by_name=0.0)
MENU = [(f"s/style-{n}/blue/9", weight) for n, weight in enumerate((5.0, 1.0, 3.0, 0.0))]
MANY = range(6000)


def ask(
    number: int = 0,
    alternatives: Sequence[str] = (),
    gone: Mapping[str, int] | None = None,
    rule: OnTheWall = NEVER_BY_NAME,
    menu: Sequence[tuple[str, float]] = MENU,
    certain: bool = False,
    store: str = "store-1",
) -> Asks | None:
    """What somebody asks who wants style-0 in size 9."""
    wants = Wants(f"{D}/visit-{number:05d}", MENU[0][0], tuple(alternatives), certain)
    return what_they_ask(
        42, store, rule, wants, {"s/style-0/blue": 0} if gone is None else gone, menu
    )


def by_name(days: int, rule: OnTheWall = RULE, certain: bool = False) -> set[int]:
    gone = {"s/style-0/blue": days}
    answers = {n: ask(n, gone=gone, rule=rule, certain=certain) for n in MANY}
    return {n for n, a in answers.items() if a is not None and a.first == MENU[0][0]}


def test_what_is_there_is_asked_for_as_ever() -> None:
    """Also when only another size of it is there. That is the size that they miss."""
    others = {"s/style-1/blue": 90, "s/style-0/red": 90}
    for n in range(200):
        assert ask(n, ("a/b/c", "s/style-1/blue/9"), others) == Asks(
            MENU[0][0], ("a/b/c", "s/style-1/blue/9")
        )


def test_the_longer_it_is_gone_the_fewer_ask_by_name() -> None:
    today, a_month, a_year = by_name(0), by_name(30), by_name(365)
    assert len(today) / len(MANY) == pytest.approx(0.5, abs=0.02)
    assert len(a_month) / len(MANY) == pytest.approx(0.25, abs=0.02)
    assert len(a_year) < 5
    # Whoever still remembers it later would have asked sooner too.
    assert a_year <= a_month < today


def test_who_asks_by_name_keeps_their_second_choices() -> None:
    always = replace(RULE, by_name=1.0)
    assert ask(alternatives=("s/style-1/blue/9",), rule=always) == Asks(
        MENU[0][0], ("s/style-1/blue/9",)
    )


def test_who_only_wants_one_certain_shoe_never_picks_another() -> None:
    assert len(by_name(0, NEVER_BY_NAME, certain=True)) == len(MANY)
    assert len(by_name(30, NEVER_BY_NAME, certain=True)) / len(MANY) == pytest.approx(0.5, abs=0.02)
    gone = {"s/style-0/blue": 30}
    answers = {ask(n, gone=gone, certain=True) for n in range(500)}
    assert answers == {None, Asks(MENU[0][0], ())}


def test_who_would_take_another_takes_the_first_that_is_there() -> None:
    likes = ("s/style-2/blue/9", "s/style-3/blue/9", "s/style-1/blue/9")
    gone = {"s/style-0/blue": 3, "s/style-2/blue": 0}
    for n in range(200):
        assert ask(n, likes, gone) == Asks("s/style-3/blue/9", ("s/style-1/blue/9",))


def test_the_others_find_something_as_wanted_as_it_is_or_leave() -> None:
    answers = [ask(n) for n in MANY]
    found = Counter(a.first for a in answers if a is not None)
    assert 1 - answers.count(None) / len(MANY) == pytest.approx(0.6, abs=0.02)
    assert set(found) == {"s/style-1/blue/9", "s/style-2/blue/9"}
    assert found["s/style-2/blue/9"] / found["s/style-1/blue/9"] == pytest.approx(3, abs=0.4)
    assert all(a is None or not a.alternatives for a in answers)


def test_with_second_choices_that_are_all_gone_they_look_like_the_others() -> None:
    gone = {"s/style-0/blue": 0, "s/style-1/blue": 0}
    answers = [ask(n, ("s/style-1/blue/9",), gone) for n in MANY]
    assert {a.first for a in answers if a is not None} == {"s/style-2/blue/9"}
    assert answers.count(None) / len(MANY) == pytest.approx(0.4, abs=0.02)


def test_nobody_finds_anything_on_an_empty_wall() -> None:
    everything = {f"s/style-{n}/blue": 1 for n in range(4)}
    sure = replace(NEVER_BY_NAME, finds=1.0)
    assert not any(ask(n, gone=everything, rule=sure) for n in range(200))
    assert not any(ask(n, menu=(), rule=sure) for n in range(200))
    # Nor where all that is there is wanted by nobody.
    assert not any(ask(n, menu=[MENU[0], MENU[3]], rule=sure) for n in range(200))


def test_a_shopper_does_the_same_whatever_else_happens() -> None:
    assert [ask(n) for n in range(300)] == [ask(n) for n in range(300)]
    # Another shoe that goes changes nothing for whoever did not want it.
    more = {"s/style-0/blue": 0, "s/style-3/blue": 5}
    assert [ask(n, gone=more) for n in range(300)] == [ask(n) for n in range(300)]
    # Another store has other shoppers.
    assert [ask(n, store="store-2") for n in range(300)] != [ask(n) for n in range(300)]


def test_a_menu_says_how_wanted_each_is() -> None:
    menu = SizeMenu(("a", "b", "c"), (2.0, 2.5, 6.5), 0.5)
    assert menu.wanted() == (("a", 2.0), ("b", 0.5), ("c", 4.0))
    assert not SizeMenu((), (), 0.0).wanted()
    store = business(42, 0)
    offers = prepare(42, store, D, catalog(42, store, D, 6), preferences(42, store))
    for menu in offers.menus:
        assert [name for name, _ in menu.wanted()] == list(menu.ids)
        assert all(weight >= 0 for _, weight in menu.wanted())


def test_a_store_has_one_answer_and_others_have_their_own() -> None:
    assert on_the_wall(42, "store-1") == on_the_wall(42, "store-1")
    rules = [on_the_wall(seed, f"store-{n}") for seed in (42, 7) for n in range(400)]
    assert mean(rule.by_name for rule in rules) == pytest.approx(0.525, abs=0.03)
    assert median(rule.half_life_days for rule in rules) == pytest.approx(50.5, rel=0.15)
    assert mean(rule.finds for rule in rules) == pytest.approx(0.65, abs=0.03)
    assert all(0.05 <= rule.by_name <= 1 and 0.3 <= rule.finds <= 1 for rule in rules)
    assert all(7 <= rule.half_life_days <= 365 for rule in rules)
    # No part goes with another.
    for one, other in (("by_name", "half_life_days"), ("by_name", "finds")):
        high = [getattr(rule, other) for rule in rules if getattr(rule, one) > 0.525]
        middle = median(getattr(rule, other) for rule in rules)
        assert mean(value > middle for value in high) == pytest.approx(0.5, abs=0.08)


def test_what_cannot_be_is_refused() -> None:
    for wrong in (
        {"by_name": 1.1},
        {"by_name": float("nan")},
        {"half_life_days": 0},
        {"finds": -0.1},
        {"finds": True},
    ):
        with pytest.raises(ValueError, match="impossible"):
            replace(RULE, **wrong)
    with pytest.raises(ValueError, match="impossible number of days"):
        ask(gone={"s/style-0/blue": -1})
    with pytest.raises(ValueError, match="store identity"):
        on_the_wall(42, " ")
