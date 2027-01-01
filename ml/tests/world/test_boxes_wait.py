"""Boxes that wait until somebody has the time (docs/world/BOXES-WAIT.md)."""

from dataclasses import replace
from statistics import mean

import pytest

from jambo_ml.simulate.world.boxes_wait import AT_THE_DOOR, Box, BoxesWait, boxes_wait, unpack

RULE = BoxesWait(2.0, 1.0, of_free_time=0.5, booked_at_the_door=False, longest_days=7)
IDLE = [60.0] * 8  # one person with nothing to do


def box(name: str, minutes: float, landed: int = 0) -> Box:
    return Box(name, 5, landed, minutes)


def test_the_oldest_box_is_first_and_each_takes_its_time() -> None:
    done, waits = unpack(RULE, [box("a", 15), box("b", 30)], IDLE, today=0)
    # Half of each free hour: a after 15 of the first 30 minutes, b after 15 of the next 30.
    assert done == {"a": 30.0, "b": 90.0}
    assert waits == ()


def test_on_a_full_day_a_box_waits_and_goes_on_where_somebody_left_off() -> None:
    full = [0.0] * 8
    done, waits = unpack(RULE, [box("a", 100)], full, today=0)
    assert (done, waits) == ({}, (box("a", 100),))
    done, waits = unpack(RULE, waits, [60.0], today=1)
    assert (done, waits) == ({}, (box("a", 70),))
    done, waits = unpack(RULE, waits, IDLE, today=2)
    assert done == {"a": pytest.approx(60 * (2 + 10 / 30))} and waits == ()


def test_nothing_waits_for_ever() -> None:
    done, waits = unpack(RULE, [box("a", 1e9), box("b", 1e9, landed=1)], [0.0] * 8, today=7)
    assert (list(done), [one.delivery_id for one in waits]) == (["a"], ["b"])
    assert done["a"] == 0.0


def test_a_larger_box_takes_longer() -> None:
    assert (RULE.minutes(1), RULE.minutes(12)) == (3.0, 14.0)


def test_shops_differ_and_one_in_three_books_in_at_the_door() -> None:
    drawn = [boxes_wait(42, f"store-{n}") for n in range(3_000)]
    assert mean(rule.booked_at_the_door for rule in drawn) == pytest.approx(AT_THE_DOOR, abs=0.03)
    assert min(rule.longest_days for rule in drawn) >= 1


def test_what_makes_no_sense_is_refused() -> None:
    with pytest.raises(ValueError, match="identity"):
        boxes_wait(42, "")
    for wrong in ({"a_line": -1}, {"of_free_time": 0.0}, {"longest_days": 0}):
        with pytest.raises(ValueError, match="impossible back room"):
            replace(RULE, **wrong)
