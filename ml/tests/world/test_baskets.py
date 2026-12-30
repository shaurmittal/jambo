"""Shoppers who want two things. The runtime's part is in tests/core and tests/integration."""

from collections import Counter
from dataclasses import replace
from datetime import date
from functools import cache

import pytest

from jambo_ml.simulate.world.baskets import SECOND_WISH, Baskets, baskets, second_wish
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import Offers, prepare
from jambo_ml.simulate.world.shopper import Intent, Preferences

D = date(2026, 1, 5)
STORE = replace(business(42, 0), store_id="baskets")
ROWS = tuple(catalog(42, STORE, D, None))
POLICY = Preferences(0.5, 1.0, 0.5, 0.1)
VISITS = [str(n) for n in range(8000)]
SOME = Baskets(second_wish=0.4, same_again=0.25, anyway=0.3)


@cache
def menu(price_replay: bool = True, policy: Preferences = POLICY) -> Offers:
    return prepare(42, STORE, D, ROWS, policy, price_replay=price_replay)


def wishes(rule: Baskets, offers: Offers) -> list[tuple[Intent, object]]:
    firsts = [(visit, offers.choose(visit)) for visit in VISITS]
    return [(one, second_wish(rule, offers, v, one)) for v, one in firsts if one is not None]


# --- What a store draws ---


@pytest.mark.parametrize("segment", ["footwear", "apparel"])
def test_every_store_draws_its_own_and_shoe_stores_sell_two_things_less_often(segment: str) -> None:
    drawn = [
        baskets(seed, replace(STORE, store_id=f"store-{n}", segment=segment))
        for seed in (42, 7)
        for n in range(1500)
    ]
    least, most, usual = SECOND_WISH[segment]
    shares = [one.second_wish for one in drawn]
    # The ends of a wide range are rarer than those of a narrow one.
    near = 0.05 * (most - least)
    assert least <= min(shares) < least + near and most - near < max(shares) <= most
    assert sum(shares) / len(shares) == pytest.approx((least + most + usual) / 3, abs=0.01)
    assert all(0 <= one.anyway <= 0.5 for one in drawn)
    if segment == "footwear":
        assert {one.same_again for one in drawn} == {0.0}
    else:
        assert max(one.same_again for one in drawn) > 0.29
    assert len(set(drawn)) == len(drawn)


@pytest.mark.parametrize("wrong", [(-0.1, 0, 0), (0, 1.1, 0), (0, 0, float("nan"))])
def test_a_share_is_from_0_to_1(wrong: tuple[float, float, float]) -> None:
    with pytest.raises(ValueError, match="impossible baskets"):
        Baskets(*wrong)


# --- What a shopper wants ---


@pytest.mark.parametrize("price_replay", [True, False])
def test_as_many_have_a_second_wish_as_the_store_drew(price_replay: bool) -> None:
    both = wishes(SOME, menu(price_replay))
    seconds = [(first, more) for first, more in both if more is not None]
    assert len(seconds) / len(both) == pytest.approx(0.4, abs=0.03)
    same = [first.first == more.intent.first for first, more in seconds]
    assert sum(same) / len(same) == pytest.approx(0.25, abs=0.03)
    assert sum(more.anyway for _, more in seconds) / len(seconds) == pytest.approx(0.3, abs=0.03)


def test_the_second_is_in_the_size_of_the_first_and_what_sells_well_is_wanted_more() -> None:
    size = {row.variant_id: row.size_index for row in ROWS}
    rule = Baskets(1.0, 0.0, 0.0)
    counts, firsts = Counter(), Counter()
    for first, more in wishes(rule, menu()):
        wanted = more.intent
        everything = (wanted.first, *wanted.alternatives)
        assert {size[name] for name in everything} == {size[first.first]}
        assert len(set(everything)) == len(everything)
        # Nor would they take one of these instead of the first, and have it twice.
        assert not {first.first, *first.alternatives} & {*everything}
        firsts[first.first] += 1
        counts[wanted.first] += 1
    best = [name for name, _ in firsts.most_common(20)]
    rest = [name for name in size if name not in best]
    assert sum(counts[n] for n in best) / 20 > 2 * sum(counts[n] for n in rest) / len(rest)


def test_they_have_their_own_go_at_something_else_and_at_a_return() -> None:
    both = wishes(Baskets(1.0, 0.0, 0.0), menu())
    more = [second.intent for _, second in both]
    assert sum(w.return_after_days is not None for w in more) / len(more) == pytest.approx(
        0.1, abs=0.02
    )
    # Half of those who take nothing instead of the first would take something instead of the
    # second. With the dice of the first wish it would be nobody.
    strict = [second.intent for first, second in both if not first.alternatives]
    assert sum(bool(w.alternatives) for w in strict) / len(strict) == pytest.approx(0.5, abs=0.04)
    nothing = replace(POLICY, substitution=0.0, return_probability=0.0)
    for _, one in wishes(Baskets(1.0, 0.0, 0.0), menu(policy=nothing)):
        assert (one.intent.alternatives, one.intent.return_after_days) == ((), None)


def test_who_wants_more_wishes_changes_nobody_elses() -> None:
    few, many = (wishes(Baskets(share, 0.0, 0.0), menu()) for share in (0.1, 0.6))
    for (first, less), (again, more) in zip(few, many, strict=True):
        assert first == again
        assert less is None or less == more


def test_a_store_with_one_item_has_nothing_else_to_want() -> None:
    offers = prepare(42, STORE, D, ROWS[:1], replace(POLICY, conversion=1.0), price_replay=True)
    asked = [(v, one) for v in VISITS[:200] if (one := offers.choose(v)) is not None]
    assert asked
    assert all(second_wish(Baskets(1.0, 0.0, 0.0), offers, v, one) is None for v, one in asked)
    again = second_wish(Baskets(1.0, 1.0, 0.0), offers, *asked[0])
    assert again.intent.first == ROWS[0].variant_id


# --- How much the store wants ---


def test_with_second_wishes_the_store_wants_as_much_from_fewer_people() -> None:
    usual = [one for v in VISITS if (one := menu().choose(v)) is not None]
    fewer = menu(policy=SOME.buyers(POLICY))
    both = wishes(SOME, fewer)
    units = len(both) + sum(more is not None for _, more in both)
    assert len(both) / len(usual) == pytest.approx(1 / 1.4, abs=0.03)
    assert units / len(usual) == pytest.approx(1, abs=0.03)
    # And those who do come want first what they wanted without it.
    for visit in VISITS:
        one = fewer.choose(visit)
        assert one is None or one == menu().choose(visit)


def test_without_second_wishes_nothing_changes() -> None:
    assert Baskets(0.0, 0.0, 0.0).buyers(POLICY) == POLICY
    assert all(more is None for _, more in wishes(Baskets(0.0, 1.0, 1.0), menu()))
