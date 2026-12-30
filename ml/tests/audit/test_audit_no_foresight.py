"""Nothing in a store's records may tell of what has not happened yet."""

from collections.abc import Mapping
from dataclasses import asdict, dataclass, fields, replace
from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest

from jambo_ml.simulate.assembly import WorldDemand, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import DayDemand, StoreScenario
from jambo_ml.simulate.core.run import run_stores

MONDAY = date(2026, 1, 5)


@pytest.mark.parametrize(
    ("seed", "index", "begins"),
    [
        (7, 10, date(2026, 3, 7)),
        # Here the store was offline the day before, and typed in those sales after it began.
        (11, 54, date(2026, 3, 15)),
    ],
)
def test_the_days_before_a_lasting_loss_are_as_if_it_never_came(
    seed: int, index: int, begins: date
) -> None:
    days = (begins - MONDAY).days + 6
    with_it, without = (
        world_store(seed, index, MONDAY, days, replace(EVERYTHING, lasting_loss=on))
        for on in (True, False)
    )
    assert with_it.crowd_loss is not None
    assert with_it.crowd_loss.begins == begins
    the_same_until(begins, with_it, without)


@dataclass(frozen=True)
class OtherShoppers:
    """The shoppers of a store, until a day from which nobody asks for anything any more."""

    usual: WorldDemand
    until: date

    def __getattr__(self, name: str) -> object:
        return getattr(self.usual, name)

    def requests_for(self, day: BusinessDay, discount_bps: Mapping[str, int]) -> DayDemand:
        made = self.usual.requests_for(day, discount_bps)
        return made if day.day < self.until else DayDemand(visits=made.visits, requests=())


@pytest.mark.parametrize(("seed", "index"), [(42, 1), (7, 8), (11, 3), (23, 5)])
def test_nothing_a_store_does_depends_on_what_shoppers_will_want(seed: int, index: int) -> None:
    """All demand stops on one day. Orders, prices and money before it may not know.

    A season that is about to begin is part of it: an owner may believe in a style, but not see
    how it will do.
    """
    until = date(2026, 4, 1)
    days = (until - MONDAY).days + 14
    usual = world_store(seed, index, MONDAY, days, EVERYTHING)
    stopped = replace(usual, demand=OtherShoppers(usual.demand, until))
    the_same_until(until, usual, stopped)


def the_same_until(begins: date, with_it: StoreScenario, without: StoreScenario) -> None:
    zone = ZoneInfo(with_it.demand.store.timezone)
    start = datetime.combine(begins, datetime.min.time(), zone)
    logs = [next(iter(run_stores(run_id="x", scenarios=(s,))))[0] for s in (with_it, without)]
    compared = changed_later = 0
    for table in fields(logs[0]):
        # The numbers are left out. A sale typed in a day late has a number of the day after.
        before, later = (
            [
                [
                    {k: v for k, v in asdict(row).items() if k not in ("event_id", "sequence")}
                    for row in getattr(log, table.name)
                    if (row.at < start) is early
                ]
                for log in logs
            ]
            for early in (True, False)
        )
        assert before[0] == before[1], table.name
        compared += len(before[0])
        changed_later += later[0] != later[1]
    assert compared > 10_000
    assert changed_later  # or the setting did nothing, and this proved nothing
