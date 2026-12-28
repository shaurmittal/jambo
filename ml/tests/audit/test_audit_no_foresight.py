"""Nothing in a store's records may tell of a lasting loss of customers before it begins."""

from dataclasses import asdict, fields, replace
from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import WITH_SHOPS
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
        world_store(seed, index, MONDAY, days, replace(WITH_SHOPS, lasting_loss=on))
        for on in (True, False)
    )
    assert with_it.crowd_loss is not None
    assert with_it.crowd_loss.begins == begins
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
