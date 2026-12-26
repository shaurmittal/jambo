"""What a forecast may be shown: one row per store, variant and day, built from observed rows.

Two rules keep a model from seeing what a real store could not have known:

- The only input is the observed log. The hidden layer cannot be passed in.
- Only rows that were available before the cutoff count. A correction made tomorrow does not
  change what was known yesterday. A sale that is keyed in tomorrow is not in today's table
  either, and once it is in, it counts for the day it was made.

The columns a model may learn from are named in FEATURE_ALLOWLIST. Adding one is a decision,
so it is a change to that list and to its test.
"""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Final

from jambo_ml.simulate.core.clock import is_utc
from jambo_ml.simulate.observations.observed import ObservedLog

# These say which row is which. They join tables and are not for a model to learn from.
KEY_COLUMNS: Final = ("store_id", "variant_id", "day")
FEATURE_ALLOWLIST: Final = ("units_sold", "paid_cents", "adjustment_units", "recorded_units")


@dataclass(frozen=True)
class FeatureRow:
    store_id: str
    variant_id: str
    day: date  # on the store's own calendar
    units_sold: int
    paid_cents: int
    # The net change people made to the recorded units that day, for example after a recount.
    adjustment_units: int
    # The record at closing time. None means the snapshot is not in yet. That is unknown, not 0.
    recorded_units: int | None


def daily_features(log: ObservedLog, cutoff: datetime) -> tuple[FeatureRow, ...]:
    """The rows a forecast made at the cutoff may use, in store, day and variant order.

    There is a row for every store, variant and day that has at least one observed row
    available before the cutoff.
    """
    if not is_utc(cutoff):
        raise ValueError(f"The cutoff has to be a UTC time, not {cutoff!r}")
    visible = log.visible_before(cutoff)

    units: dict[tuple[str, date, str], int] = {}
    paid: dict[tuple[str, date, str], int] = {}
    adjusted: dict[tuple[str, date, str], int] = {}
    recorded: dict[tuple[str, date, str], int] = {}
    for sale in visible.sales:
        key = (sale.store_id, sale.day, sale.variant_id)
        units[key] = units.get(key, 0) + sale.units
        paid[key] = paid.get(key, 0) + sale.paid_cents
    for adjustment in visible.adjustments:
        key = (adjustment.store_id, adjustment.day, adjustment.variant_id)
        adjusted[key] = adjusted.get(key, 0) + adjustment.delta_units
    for snapshot in visible.snapshots:
        recorded[(snapshot.store_id, snapshot.day, snapshot.variant_id)] = snapshot.recorded_units

    return tuple(
        FeatureRow(
            store_id=store_id,
            variant_id=variant_id,
            day=day,
            units_sold=units.get((store_id, day, variant_id), 0),
            paid_cents=paid.get((store_id, day, variant_id), 0),
            adjustment_units=adjusted.get((store_id, day, variant_id), 0),
            recorded_units=recorded.get((store_id, day, variant_id)),
        )
        for store_id, day, variant_id in sorted(units.keys() | adjusted.keys() | recorded.keys())
    )
