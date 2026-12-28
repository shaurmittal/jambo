"""A loss of customers that stays (docs/world/LASTING-LOSS.md)."""

from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.lasting_loss import (
    BEGINS_AFTER,
    FOR_GOOD,
    HAPPENS,
    SHARE_LOST,
    LastingLoss,
    lasting_loss,
    share_that_comes,
)

FIRST = date(2026, 1, 5)
START = date(2026, 6, 1)
DAY = timedelta(days=1)


def test_a_sudden_loss_for_good() -> None:
    loss = LastingLoss(START, 0.4, 0, None)
    assert share_that_comes(None, START) == 1
    assert share_that_comes(loss, START - DAY) == 1
    assert share_that_comes(loss, START) == pytest.approx(0.6)
    assert share_that_comes(loss, START + 3000 * DAY) == pytest.approx(0.6)


def test_a_slow_loss_that_ends_as_slowly() -> None:
    loss = LastingLoss(START, 0.4, 10, START + 100 * DAY)
    came = [share_that_comes(loss, START + n * DAY) for n in (0, 4, 9, 99, 100, 104, 109, 500)]
    assert came == pytest.approx([0.96, 0.8, 0.6, 0.6, 0.64, 0.8, 1.0, 1.0])


def test_a_loss_that_ends_before_it_is_complete() -> None:
    loss = LastingLoss(START, 0.4, 100, START + 50 * DAY)
    came = [share_that_comes(loss, START + n * DAY) for n in (49, 50, 99, 400)]
    assert came == pytest.approx([0.8, 0.804, 1.0, 1.0])
    every_day = [share_that_comes(loss, START + n * DAY) for n in range(-5, 200)]
    assert all(0.6 <= share <= 1 for share in every_day)
    assert all(abs(a - b) < 0.0041 for a, b in zip(every_day, every_day[1:], strict=False))


def test_what_stores_draw() -> None:
    drawn = [lasting_loss(42, f"store-{n}", FIRST) for n in range(2000)]
    assert drawn == [lasting_loss(42, f"store-{n}", FIRST) for n in range(2000)]
    losses = [loss for loss in drawn if loss]
    assert abs(len(losses) / 2000 - HAPPENS) < 0.04
    assert abs(sum(loss.ends is None for loss in losses) / len(losses) - FOR_GOOD) < 0.07
    low, high = (FIRST + days * DAY for days in BEGINS_AFTER)
    assert all(low <= loss.begins <= high for loss in losses)
    assert all(SHARE_LOST[0] <= loss.share_lost <= SHARE_LOST[1] for loss in losses)


@pytest.mark.parametrize(
    "wrong",
    [(START, 0.0, 0, None), (START, 1.0, 0, None), (START, 0.4, -1, None), (START, 0.4, 0, START)],
)
def test_an_impossible_loss_is_refused(wrong: tuple) -> None:
    with pytest.raises(ValueError, match="impossible lasting loss"):
        LastingLoss(*wrong)
