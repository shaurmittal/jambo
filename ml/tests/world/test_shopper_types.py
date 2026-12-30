"""Kinds of shoppers, and people who only try a shoe on. Off, nothing changes."""

from dataclasses import replace
from datetime import date
from functools import cache

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import prepare, prepare_kinds
from jambo_ml.simulate.world.product import ProductRules
from jambo_ml.simulate.world.shopper import Preferences
from jambo_ml.simulate.world.shopper_types import (
    BARGAIN,
    BRINGS_BACK,
    EASY,
    EXACT,
    FULL_PRICE,
    KINDS,
    PULL,
    RETURNER,
    SWAPS,
    TRIES,
    USUAL,
    MixedOffers,
    ShopperTypes,
    shopper_types,
)

D = date(2026, 1, 5)
STORE = replace(business(42, 0), store_id="kinds")
ROWS = tuple(catalog(42, STORE, D, None))
POLICY = Preferences(0.4, 1.0, 0.5, 0.1)
VISITS = [str(n) for n in range(6000)]
EVERY = ShopperTypes((0.2, 0.2, 0.2, 0.2, 0.2), 0.3, 4.0, 0.9, 0.6, 0.4)


@cache
def drawn() -> tuple[ShopperTypes, ...]:
    return tuple(shopper_types(seed, f"store-{n}") for seed in (42, 7) for n in range(1500))


def mixed(types: ShopperTypes = EVERY, percent_off: int = 0) -> MixedOffers:
    off = {row.variant_id: percent_off * 100 for row in ROWS}
    return MixedOffers(
        types, prepare_kinds(42, STORE, D, ROWS, types.policies(POLICY), discounts=off)
    )


# --- What a store draws ---


def test_stores_differ_and_some_have_only_the_usual_shopper() -> None:
    types = drawn()
    only = [one for one in types if one.shares == (1.0, 0.0, 0.0, 0.0, 0.0)]
    assert len(only) / len(types) == pytest.approx(0.15, abs=0.02)
    others = [one for one in types if one not in only]
    usual = [one.shares[0] for one in others]
    assert 0.2 <= min(usual) < 0.21 and 0.89 < max(usual) <= 0.9
    for place in range(1, 5):
        shares = [one.shares[place] for one in others]
        assert sum(shares) / len(shares) == pytest.approx(0.45 / 4, abs=0.01)
        assert min(shares) < 0.01 and max(shares) > 0.4
    nobody = sum(one.tries == 0 for one in types)
    assert nobody / len(types) == pytest.approx(0.25, abs=0.025)


def test_the_ranges_are_used_from_end_to_end() -> None:
    for name, ends in (
        ("full_price", FULL_PRICE),
        ("pull", PULL),
        ("swaps", SWAPS),
        ("brings_back", BRINGS_BACK),
        ("tries", TRIES),
    ):
        values = [getattr(one, name) for one in drawn() if getattr(one, name)]
        low, high = ends
        slack = (high - low) / 50
        assert low <= min(values) < low + slack and high - slack < max(values) <= high


def test_no_draw_follows_from_another() -> None:
    names = ("full_price", "pull", "swaps", "brings_back")
    parts = [[getattr(one, name) for one in drawn()] for name in names]
    parts.append([one.shares[0] for one in drawn()])
    parts.append([one.tries for one in drawn()])
    for i, one in enumerate(parts):
        for other in parts[:i]:
            mean_a, mean_b = sum(one) / len(one), sum(other) / len(other)
            both = sum((a - mean_a) * (b - mean_b) for a, b in zip(one, other, strict=True))
            apart = sum((a - mean_a) ** 2 for a in one) * sum((b - mean_b) ** 2 for b in other)
            assert abs(both / apart**0.5) < 0.08


def test_a_store_keeps_its_draw_and_another_run_has_another() -> None:
    assert shopper_types(42, "store-1") == shopper_types(42, "store-1")
    assert shopper_types(42, "store-1") != shopper_types(7, "store-1")
    with pytest.raises(ValueError, match="store identity"):
        shopper_types(42, " ")


@pytest.mark.parametrize(
    "wrong",
    [
        {"shares": (1.0,)},
        {"shares": (0.5, 0.5, 0.5, 0.0, 0.0)},
        {"full_price": 1.1},
        {"tries": float("nan")},
        {"pull": 5.0},
    ],
)
def test_impossible_types_are_refused(wrong: dict) -> None:
    with pytest.raises(ValueError, match="impossible"):
        replace(EVERY, **wrong)


# --- One menu for each kind ---


@pytest.mark.parametrize("replay", [False, True])
def test_the_menu_of_one_policy_is_the_one_from_before(replay: bool) -> None:
    off = {ROWS[0].variant_id: 2500}
    asked = {"discounts": off, "price_replay": replay}
    alone = prepare(42, STORE, D, ROWS, POLICY, **asked)
    other = replace(POLICY, markdown_response=3.0, conversion=0.1)
    both = prepare_kinds(42, STORE, D, ROWS, {"a": POLICY, "b": other}, **asked)
    assert both["a"] == alone
    assert both["b"] == prepare(42, STORE, D, ROWS, other, **asked) != alone


def test_a_store_with_the_usual_kind_alone_sells_as_before() -> None:
    types = ShopperTypes((1.0, 0.0, 0.0, 0.0, 0.0), 0.3, 4.0, 0.9, 0.6, 0.4)
    assert list(types.policies(POLICY)) == [USUAL]
    offers, before = mixed(types), prepare(42, STORE, D, ROWS, POLICY)
    assert [offers.choose(v) for v in VISITS] == [before.choose(v) for v in VISITS]


# --- What the kinds do ---


def test_the_kinds_come_as_often_as_the_store_drew() -> None:
    types = replace(EVERY, shares=(0.5, 0.05, 0.3, 0.1, 0.05))
    offers = mixed(types)
    kinds = [offers.kind(visit) for visit in VISITS]
    for kind, share in zip(KINDS, types.shares, strict=True):
        assert kinds.count(kind) / len(kinds) == pytest.approx(share, abs=0.025)


def test_a_visitor_is_of_one_kind_whatever_the_price() -> None:
    full, half = mixed(), mixed(percent_off=50)
    assert [full.kind(v) for v in VISITS] == [half.kind(v) for v in VISITS]


def asks(percent_off: int) -> dict[str, float]:
    offers = mixed(percent_off=percent_off)
    out = {}
    for kind in KINDS:
        visits = [visit for visit in VISITS if offers.kind(visit) == kind]
        out[kind] = sum(offers.choose(visit) is not None for visit in visits) / len(visits)
    return out


def test_a_sale_brings_the_bargain_hunters_and_not_who_wants_one_shoe() -> None:
    full, half = asks(0), asks(50)
    # 0.3 of the usual share at the full price, and three times that at half the price.
    assert full[BARGAIN] == pytest.approx(0.12, abs=0.03)
    assert half[BARGAIN] == pytest.approx(0.36, abs=0.05)
    assert half[EXACT] == pytest.approx(full[EXACT], abs=1e-9)
    assert half[USUAL] > full[USUAL] * 1.3


def test_a_bargain_hunter_is_moved_where_the_store_says_that_nobody_is() -> None:
    off = {row.variant_id: 5000 for row in ROWS}
    policies = EVERY.policies(POLICY)

    def menus(rule: str, discounts: dict[str, int] | None) -> dict:
        products = ProductRules(False, None, rule, 3000)  # type: ignore[arg-type]
        return prepare_kinds(42, STORE, D, ROWS, policies, products=products, discounts=discounts)

    full, half = menus("none", None), menus("none", off)
    assert half[USUAL].menus == full[USUAL].menus
    for before, now in zip(full[BARGAIN].menus, half[BARGAIN].menus, strict=True):
        assert now.conversion == pytest.approx(before.conversion * 3)
    # Where the store has a rule of its own they go by it, like everybody.
    low = {row.variant_id: 2000 for row in ROWS}
    assert menus("threshold", low)[BARGAIN].menus == menus("threshold", None)[BARGAIN].menus


def test_who_takes_something_else_and_who_brings_it_back() -> None:
    offers = mixed(percent_off=30)
    swaps, back = {}, {}
    for kind in KINDS:
        wanted = [offers.choose(visit) for visit in VISITS if offers.kind(visit) == kind]
        bought = [intent for intent in wanted if intent is not None]
        swaps[kind] = sum(bool(i.alternatives) for i in bought) / len(bought)
        back[kind] = sum(i.return_after_days is not None for i in bought) / len(bought)
    assert swaps[EXACT] == 0
    assert swaps[EASY] > swaps[USUAL] + 0.2 and swaps[BARGAIN] > swaps[USUAL] + 0.2
    assert back[RETURNER] == pytest.approx(0.6, abs=0.08)
    assert back[USUAL] == pytest.approx(0.1, abs=0.06)


# --- Who only tries on ---


def test_some_try_a_shoe_on_and_never_ask_for_it() -> None:
    offers = mixed()
    without = [visit for visit in VISITS if offers.choose(visit) is None]
    tried = [offers.tries_on(visit) for visit in without]
    items = [item for item in tried if item is not None]
    assert len(items) / len(tried) == pytest.approx(0.4, abs=0.03)
    assert set(items) <= {row.variant_id for row in ROWS}
    # They want what everybody wants: the common sizes and the popular shoes more often.
    assert max(items.count(item) for item in set(items)) > 3 * len(items) / len(ROWS)
    menus = offers.offers[USUAL].menus
    for menu, weight in zip(menus, STORE.size_weights, strict=True):
        share = sum(item in menu.ids for item in items) / len(items)
        assert share == pytest.approx(weight / sum(STORE.size_weights), abs=0.04)


def test_who_tries_on_changes_no_request() -> None:
    nobody, many = mixed(replace(EVERY, tries=0.0)), mixed(replace(EVERY, tries=1.0))
    assert [nobody.choose(v) for v in VISITS] == [many.choose(v) for v in VISITS]
    assert all(nobody.tries_on(visit) is None for visit in VISITS)
    assert all(many.tries_on(visit) is not None for visit in VISITS)
