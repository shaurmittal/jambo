"""What becomes of a seasonal shoe after its season (SEASON-ENDS.md)."""

from statistics import mean

import pytest

from jambo_ml.simulate.world.season_ends import (
    LOOKS_AFTER_DAYS,
    PACKS_AWAY,
    SOLD_WELL,
    SeasonEnds,
    season_ends,
)


def test_what_sold_well_stays_and_the_rest_goes() -> None:
    rule = SeasonEnds(packs_away=False, after_days=30, sold_well=0.6)
    assert rule.stays(6, 4) and not rule.stays(5, 4)
    assert rule.stays(0, 0), "nothing is left to get rid of"
    assert not rule.stays(0, 3)
    assert SeasonEnds(True, 30, 0.6).stays(0, 3), "this owner packs it away"


def test_owners_differ_and_each_stays_the_same() -> None:
    owners = [season_ends(7, f"store-{n}") for n in range(3000)]
    assert owners == [season_ends(7, f"store-{n}") for n in range(3000)]
    assert mean(one.packs_away for one in owners) == pytest.approx(PACKS_AWAY, abs=0.03)
    days = [one.after_days for one in owners]
    assert LOOKS_AFTER_DAYS[0] <= min(days) < 20 and 60 < max(days) <= LOOKS_AFTER_DAYS[1]
    lines = [one.sold_well for one in owners]
    assert SOLD_WELL[0] <= min(lines) < 0.51 and 0.79 < max(lines) <= SOLD_WELL[1]


def test_it_refuses_what_cannot_be() -> None:
    with pytest.raises(ValueError, match="missing store identity"):
        season_ends(7, " ")
    for bad in ((False, -1, 0.5), (False, 30, 0.0), (1, 30, 0.5)):
        with pytest.raises(ValueError, match="impossible way to end a season"):
            SeasonEnds(*bad)
    with pytest.raises(ValueError, match="fewer than no pairs"):
        SeasonEnds(False, 30, 0.5).stays(-1, 2)
