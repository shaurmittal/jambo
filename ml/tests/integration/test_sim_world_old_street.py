"""old_street in a whole shop (OLD-STREET.md)."""

from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.world.lasting_loss import lasting_loss, share_that_comes
from jambo_ml.simulate.world.new_openings import is_new_opening
from jambo_ml.simulate.world.old_street import people_by

SEED, FIRST, DAYS = 42, date(2026, 1, 5), 900
ON, OFF = replace(REBUILT, old_street=True), replace(REBUILT, old_street=False)


def test_it_is_off_and_says_what_it_needs() -> None:
    assert not WorldOptions().old_street
    with pytest.raises(ValueError, match="old_street is about"):
        WorldOptions(old_street=True)


def test_people_come_by_the_street_in_an_older_shop_and_as_before_in_a_new_one() -> None:
    kinds, moved = set(), 0
    for index in range(8):
        now, was = (world_store(SEED, index, FIRST, DAYS, options) for options in (ON, OFF))
        name = now.store.store_id
        new = is_new_opening(SEED, name)
        kinds.add(new)
        drawn = now.source["resolved"]
        assert ("old_street" in drawn) == (not new)
        if new:
            assert now.crowd_loss == was.crowd_loss
        else:
            assert now.crowd_loss is None and drawn["lasting_loss"] is None
        loss = lasting_loss(SEED, name, FIRST)
        for day in business_days(now.store, FIRST, DAYS)[10::90]:
            a, b = sum(now.demand._traffic(day)), sum(was.demand._traffic(day))
            if not b:
                continue
            old = share_that_comes(loss, day.day)
            street = old if new else people_by(SEED, name, FIRST, day.day)
            assert a / b == pytest.approx(street / old)
            moved += street != old
    assert kinds == {True, False} and moved > 5
