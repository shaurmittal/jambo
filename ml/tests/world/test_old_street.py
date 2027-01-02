from datetime import date, timedelta
from statistics import mean, median

import pytest

from jambo_ml.simulate.world.lasting_loss import LASTS, SETS_IN, lasting_loss, share_that_comes
from jambo_ml.simulate.world.old_street import STRETCH_DAYS, changes, people_by

D = date(2026, 1, 5)
STREETS = range(1_500)


def years(store: int) -> list[float]:
    """The mean of each of six years."""
    return [
        mean(
            people_by(1, f"s{store}", D, D + timedelta(days=364 * year + 14 * week))
            for week in range(26)
        )
        for year in range(6)
    ]


@pytest.fixture(scope="module")
def streets() -> list[list[float]]:
    return [years(store) for store in STREETS]


def test_as_many_come_in_every_year(streets: list[list[float]]) -> None:
    usual = mean(one[0] for one in streets)
    for year in range(1, 6):
        assert mean(one[year] for one in streets) / usual == pytest.approx(1, abs=0.03)
    # Without it the second year is the one in which everything happens.
    was = []
    for store in STREETS:
        loss = lasting_loss(1, f"s{store}", D)
        was.append(
            [
                mean(
                    share_that_comes(loss, D + timedelta(days=364 * year + 14 * week))
                    for week in range(26)
                )
                for year in (0, 1)
            ]
        )
    assert mean(one[1] for one in was) / mean(one[0] for one in was) < 0.97


def test_streets_change_as_much_in_late_years_as_in_early_ones(
    streets: list[list[float]],
) -> None:
    for year in range(1, 6):
        ratios = [one[year] / one[year - 1] for one in streets]
        assert 0.05 < mean(ratio < 0.9 for ratio in ratios) < 0.2
        assert 0.05 < mean(ratio > 1.1 for ratio in ratios) < 0.2
        assert median(ratios) == pytest.approx(1, abs=0.01)


def test_the_first_day_is_what_the_shop_calls_usual() -> None:
    assert all(people_by(1, f"s{store}", D, D) == 1 for store in STREETS)
    with pytest.raises(ValueError, match="from the first day on"):
        people_by(1, "s", D, D - timedelta(days=1))


def test_who_begins_in_a_loss_that_ends_gets_people_back() -> None:
    found = 0
    for store in STREETS:
        lost, won = changes(1, f"s{store}", D, -1)
        now = [changes(1, f"s{store}", D, stretch) for stretch in (0, 1)]
        if lost is None or lost.ends is None or won or any(any(pair) for pair in now):
            continue
        share = share_that_comes(lost, D)
        late = people_by(1, f"s{store}", D, D + timedelta(days=LASTS[1] + 2 * SETS_IN[1]))
        assert late == pytest.approx(1 / share)
        found += share < 0.9
    assert found > 10


def test_what_is_won_stays_and_what_a_stretch_holds_lies_in_it() -> None:
    lost, won = [], []
    for store in STREETS:
        for stretch in (-1, 0, 2):
            pair = changes(1, f"s{store}", D, stretch)
            for one, kind in zip(pair, (lost, won), strict=True):
                if one is not None:
                    assert 0 <= (one.begins - D).days - stretch * STRETCH_DAYS < STRETCH_DAYS
                    kind.append(one)
    assert all(one.ends is None for one in won)
    assert len(won) / len(lost) == pytest.approx(0.5, abs=0.06)
    assert mean(one.ends is None for one in lost) == pytest.approx(0.5, abs=0.05)
    assert len(lost) / (3 * len(STREETS)) == pytest.approx(0.3, abs=0.03)


def test_every_shop_has_a_street_of_its_own() -> None:
    far = D + timedelta(days=1_400)
    assert len({people_by(1, f"s{store}", D, far) for store in range(60)}) > 20
    assert [people_by(1, f"s{store}", D, far) for store in range(60)] != [
        people_by(2, f"s{store}", D, far) for store in range(60)
    ]
