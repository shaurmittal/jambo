"""Counterfactual price changes with the same visitors and tastes."""

from collections import Counter
from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import SizeMenu, prepare
from jambo_ml.simulate.world.shopper import Preferences

DAY = date(2026, 1, 5)
STORE = business(42, 0)
ROWS = tuple(v for v in catalog(42, STORE, DAY) if v.launch <= DAY)
POLICY = Preferences(0.45, 3, 0.75, 0.5)


def test_price_replay_only_moves_towards_discounted_products() -> None:
    deals = {v.variant_id: 3500 for v in ROWS[::3]}
    base = prepare(42, STORE, DAY, ROWS, POLICY, price_replay=True)
    sale = prepare(42, STORE, DAY, ROWS, POLICY, discounts=deals, price_replay=True)
    legacy = prepare(42, STORE, DAY, ROWS, POLICY)
    gained = switched = 0
    for i in range(2000):
        visit = str(i)
        a, b, old = base.choose(visit), sale.choose(visit), legacy.choose(visit)
        assert (a is None) == (old is None)
        if a is None:
            gained += b is not None
            continue
        assert b and old
        assert a.return_after_days == b.return_after_days == old.return_after_days
        assert bool(a.alternatives) == bool(b.alternatives) == bool(old.alternatives)
        if a.first != b.first:
            assert b.first in deals
            switched += 1
    assert gained and switched
    for left, right in zip(base.menus, sale.menus, strict=True):
        for i in range(25):
            key = f"{base.key}/{i}"
            assert [v for v in left.rank(key) if v not in deals] == [
                v for v in right.rank(key) if v not in deals
            ]


def test_replay_retains_remaining_order_after_item_removed() -> None:
    base = prepare(42, STORE, DAY, ROWS, POLICY, price_replay=True)
    empty = tuple(replace(v, opening_units=0) for v in reversed(ROWS))
    assert base == prepare(42, STORE, DAY, empty, POLICY, price_replay=True)
    reduced = prepare(42, STORE, DAY, ROWS[1:], POLICY, price_replay=True)
    size = ROWS[0].size_index
    for i in range(100):
        ranking = base.menus[size].rank(str(i))
        ranking.remove(ROWS[0].variant_id)
        assert ranking == reduced.menus[size].rank(str(i))


def test_race_draws_weighted_choices_without_replacement() -> None:
    menu = SizeMenu(("a", "b", "c"), (1, 3, 10), 1, (1, 2, 7))
    pairs = Counter(tuple(menu.rank(str(i))[:2]) for i in range(10000))
    assert len(pairs) == 6
    for vid, weight in zip(menu.ids, menu.replay_weights, strict=True):
        wins = sum(n for (a, _), n in pairs.items() if a == vid)
        assert wins / 10000 == pytest.approx(weight / 10, abs=0.015)
    assert pairs["c", "b"] / (pairs["c", "b"] + pairs["c", "a"]) == pytest.approx(2 / 3, abs=0.02)


def test_explicit_legacy_and_invalid_replay_switch() -> None:
    assert prepare(42, STORE, DAY, ROWS, POLICY) == prepare(
        42, STORE, DAY, ROWS, POLICY, price_replay=False
    )
    with pytest.raises(ValueError, match="price_replay"):
        prepare(42, STORE, DAY, ROWS, POLICY, price_replay=1)  # type: ignore[arg-type]
