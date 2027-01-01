"""Owners who mark down for a reason."""

from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.reasoned_sales import Shoe, reasoned_sales, tonight

SHOPS = [f"store-{n}" for n in range(400)]
RULE = next(rule for shop in SHOPS if (rule := reasoned_sales(42, shop)) and rule.weeks_before == 4)
TODAY = date(2026, 3, 1)
BOOT = Shoe(("s/a/red/8", "s/a/red/9"), 20, 4, 3, TODAY + timedelta(days=20), False, 0)


def test_most_owners_have_a_reason_and_some_are_always_on_sale() -> None:
    always = sum(reasoned_sales(42, shop) is None for shop in SHOPS) / len(SHOPS)
    assert 0.12 < always < 0.28


def test_too_many_boots_at_the_end_of_the_season_are_reduced_in_every_size() -> None:
    assert tonight(RULE, [BOOT], {}, TODAY) == dict.fromkeys(BOOT.names, RULE.first_bps)


def test_nothing_is_reduced_early_or_when_it_sells_out_anyway() -> None:
    early = replace(BOOT, ends=TODAY + timedelta(days=60))
    sells = replace(BOOT, sold_28d=60)
    assert tonight(RULE, [early, sells], {}, TODAY) == {}


def test_a_classic_keeps_its_price_until_it_is_dead() -> None:
    classic = replace(BOOT, ends=None, quiet_days=60)
    assert tonight(RULE, [classic], {}, TODAY) == {}
    dead = replace(classic, quiet_days=RULE.classic_dead_days)
    assert tonight(RULE, [dead], {}, TODAY)


def test_it_gets_deeper_in_steps_and_stops_at_the_owners_limit() -> None:
    since: dict[str, date] = {}
    day, off, seen = TODAY, 0, []
    for _ in range(250):
        off = tonight(RULE, [replace(BOOT, now_bps=off, off_season=True)], since, day)[
            BOOT.names[0]
        ]
        seen.append(off)
        day += timedelta(days=1)
    assert seen == sorted(seen) and seen[0] == RULE.first_bps
    assert seen[-1] == max(RULE.first_bps, RULE.deepest_bps)


def test_the_pace_is_of_the_days_the_owner_looks_back_on() -> None:
    # Four pairs in four weeks leave most of twenty unsold in twenty days. Four pairs in two days
    # sell all of them, and the same four read as four weeks would cut a shoe that is running out.
    assert tonight(RULE, [BOOT], {}, TODAY)
    assert tonight(RULE, [replace(BOOT, days=2)], {}, TODAY) == {}
    slow = replace(BOOT, days=56)
    assert tonight(RULE, [slow], {}, TODAY) == dict.fromkeys(BOOT.names, RULE.first_bps)
    with pytest.raises(ValueError, match="at least a day"):
        tonight(RULE, [replace(BOOT, days=0)], {}, TODAY)


def test_the_ladder_goes_down_in_the_founders_steps() -> None:
    rules = [rule for shop in SHOPS if (rule := reasoned_sales(42, shop, ladder=True))]
    assert all(rule.rungs_bps[0] == rule.first_bps for rule in rules)
    for number, (least, most) in enumerate(((2_000, 3_000), (4_000, 5_000), (6_000, 7_500))):
        inside = [least <= rule.rungs_bps[number] <= most for rule in rules]
        assert sum(inside) / len(inside) > 0.6  # a direction, with exceptions
    rule = rules[0]
    first, second, third = rule.rungs_bps
    assert [rule.deeper(bps) for bps in (first, second, third)] == [second, third, third]


def test_some_hold_on_too_long_and_nobody_cuts_sooner_than_before() -> None:
    pairs = [(reasoned_sales(42, shop), reasoned_sales(42, shop, ladder=True)) for shop in SHOPS]
    later = [new.weeks_before < old.weeks_before for old, new in pairs if old]
    assert 0.35 < sum(later) / len(later) < 0.6
    assert all(new.weeks_before <= old.weeks_before for old, new in pairs if old)


def test_the_last_odd_pairs_of_a_seasonal_shoe_are_cut_in_mid_season() -> None:
    rule = next(
        one for shop in SHOPS if (one := reasoned_sales(42, shop, ladder=True)) and one.odd_pairs
    )
    odd = replace(BOOT, units=1, most=20, sold_28d=10, ends=TODAY + timedelta(days=90))
    assert tonight(rule, [odd], {}, TODAY) == dict.fromkeys(BOOT.names, rule.first_bps)
    # One pair of a shoe that never had more is no odd one, and neither is a full run or a classic.
    assert tonight(rule, [replace(odd, most=1)], {}, TODAY) == {}
    assert tonight(rule, [replace(odd, units=12)], {}, TODAY) == {}
    assert tonight(rule, [replace(odd, ends=None)], {}, TODAY) == {}
