"""season_ends in a whole shop (SEASON-ENDS.md)."""

from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.season_ends import SeasonEnds

SEED, INDEX, FIRST, DAYS = 6505, 2, date(2026, 1, 5), 170
ON = replace(REBUILT, season_ends=True)


def test_it_is_off_and_says_what_it_needs() -> None:
    assert not WorldOptions().season_ends
    with pytest.raises(ValueError, match="season_ends is about"):
        WorldOptions(season_ends=True)


def gone(monkeypatch: pytest.MonkeyPatch, *, packs_away: bool) -> tuple:
    """The seasonal shoes that went, each with its day, and the seasons of this shop."""
    rule = SeasonEnds(packs_away, 20, 0.7)
    monkeypatch.setattr(assembly_back_office, "season_ends", lambda *_: rule)
    scenario = world_store(SEED, INDEX, FIRST, DAYS, ON)
    went = []
    real = type(scenario.back_office)._end_the_seasons

    def noted(self: object, today: date, visible: object) -> None:
        before = set(self._dropped)
        real(self, today, visible)
        went.extend((item, today) for item in set(self._dropped) - before)

    monkeypatch.setattr(type(scenario.back_office), "_end_the_seasons", noted)
    ((observed, hidden),) = run_stores(run_id="ends", scenarios=[scenario])
    seasons = scenario.back_office._seasons_begin
    assert {(r.style_id, r.color) for r in hidden.range_drops} >= {item for item, _ in went}
    return went, seasons, observed


def test_leftovers_of_a_season_go_after_it_and_not_in_it(monkeypatch: pytest.MonkeyPatch) -> None:
    went, seasons, observed = gone(monkeypatch, packs_away=False)
    assert len(went) >= 5
    shoe = {row.variant_id: (row.style_id, row.color) for row in observed.catalog}
    for item, day in went:
        assert item in seasons, "a shoe that sells all year has no end of a season"
        # No season begins right after it, and something had been sold or was left.
        later = (seasons[item].replace(year=day.year) - day).days % 365
        assert later > 30
        assert not any(shoe[r.variant_id] == item and r.day > day for r in observed.purchase_orders)


def test_an_owner_who_packs_away_lets_nothing_go(monkeypatch: pytest.MonkeyPatch) -> None:
    assert gone(monkeypatch, packs_away=True)[0] == []
