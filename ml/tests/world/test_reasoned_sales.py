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
