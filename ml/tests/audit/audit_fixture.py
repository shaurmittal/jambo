"""Small exports and answer keys, written by hand, for the tests of the audit."""

from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import polars as pl

from jambo_ml.simulate.export import EXPORTED, EXPORTED_WITH_ROWS

OPENS = datetime(2026, 1, 5, 15, tzinfo=UTC)
MONDAY = date(2026, 1, 5)
_DAYS = ("day", "launch_day", "promised_day", "due_day")
_TIMES = ("at", "available_at", "opens_at", "closes_at")
_NUMBERS = (
    "sequence units paid_cents discount_bps recorded_units delta_units size_index cost_cents "
    "list_price_cents unit_cost_cents received_units cancelled_units price_cents cents cash_cents "
    "payable_cents refund_cents open_hour close_hour"
).split()
_YES_NO = ("restocked", "is_open")


def kind(column: str) -> pl.DataType:
    """The type a column has in a real export."""
    if column in _DAYS:
        return pl.Date()
    if column in _TIMES:
        return pl.Datetime("us", "UTC")
    if column in _NUMBERS:
        return pl.Int64()
    return pl.Boolean() if column in _YES_NO else pl.String()


def at(day: int, hour: float = 0) -> datetime:
    """An instant: this many days and hours after the first opening."""
    return OPENS + timedelta(days=day, hours=hour)


def row(number: int, when: datetime, seen: datetime | None = None, **values: object) -> dict:
    """One observed row. Its day is the UTC day, which is right for these opening hours."""
    return {
        "store_id": "store-0",
        "event_id": f"obs-{number:06d}",
        "sequence": number,
        "at": when,
        "available_at": seen or when,
        "day": when.date(),
    } | values


def write_export(folder: Path, tables: Mapping[str, Sequence[dict]]) -> Path:
    """An export folder with these rows. A table that is not named is there and empty.

    One that an export has only with rows is there when it is named.
    """
    (folder / "observed").mkdir(parents=True)
    more = {name: columns for name, columns in EXPORTED_WITH_ROWS.items() if name in tables}
    for name, columns in {**EXPORTED, **more}.items():
        rows = [{c: r.get(c) for c in columns} for r in tables.get(name, ())]
        table = pl.DataFrame(rows, schema={c: kind(c) for c in columns})
        table.write_parquet(folder / "observed" / f"synthetic_observed_{name}.parquet")
    return folder


def write_truth(folder: Path, tables: Mapping[str, pl.DataFrame]) -> Path:
    """The hidden folder of a run, with these tables only."""
    (folder / "hidden").mkdir(parents=True)
    for name, table in tables.items():
        table.write_parquet(folder / "hidden" / f"synthetic_hidden_{name}.parquet")
    return folder


def a_quiet_week() -> dict[str, list[dict]]:
    """One shoe, three days, and nothing wrong: 5 in stock, 2 sold, 1 back, 4 more come in.

    Row 1 is the shoe itself, in the catalog and in the opening stock.
    """
    shoe = {"variant_id": "store-0/style-0/black/8"}
    catalog = shoe | {
        "style_id": "style-0",
        "color": "black",
        "size": "8",
        "size_index": 2,
        "supplier_id": "supplier-1",
        "launch_day": MONDAY,
        "cost_cents": 1000,
        "list_price_cents": 2500,
    }
    sale = shoe | {"units": 1, "paid_cents": 2500, "currency": "CAD", "discount_bps": 0}
    order = shoe | {
        "order_id": "o1",
        "supplier_id": "supplier-1",
        "units": 4,
        "unit_cost_cents": 1000,
        "promised_day": date(2026, 1, 6),
    }
    box = shoe | {
        "delivery_id": "o1/final",
        "order_id": "o1",
        "received_units": 4,
        "cancelled_units": 0,
    }
    bill = {"kind": "invoice", "reference": "supplier-1/receipt/o1/final", "cents": 4000}
    return {
        "stores": [
            {
                "store_id": "store-0",
                "event_id": "store",
                "sequence": 1,
                "at": OPENS,
                "available_at": OPENS,
                "timezone": "America/Toronto",
                "currency": "CAD",
                "open_hour": 10,
                "close_hour": 18,
            }
        ],
        "catalog": [row(1, at(0), **catalog)],
        "opening_stock": [row(1, at(0), **shoe, recorded_units=5)],
        "sales": [row(2, at(0, 1), **sale), row(9, at(1, 2), **sale)],
        "snapshots": [
            row(3, at(0, 8), **shoe, recorded_units=4),
            row(11, at(1, 8), **shoe, recorded_units=8),
        ],
        "purchase_orders": [row(4, at(0, 8), **order)],
        "postings": [
            row(5, at(0, 8), kind="sale", reference="obs-000002", cents=2500),
            row(12, at(1, 8), kind="sale", reference="obs-000009", cents=2500),
            row(13, at(1, 8), kind="refund", reference="obs-000002", cents=2500),
            row(14, at(1, 8), **bill, due_day=date(2026, 2, 5)),
        ],
        "cash": [
            row(6, at(0, 8), cash_cents=12500, payable_cents=0),
            row(15, at(1, 8), cash_cents=12500, payable_cents=4000),
        ],
        "receipts": [row(7, at(1), **box)],
        "adjustments": [row(8, at(1), **shoe, delta_units=0)],
        "returns": [
            row(10, at(1, 3), **shoe, sale_id="obs-000002", refund_cents=2500, restocked=True)
        ],
    }
