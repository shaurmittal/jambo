"""The messy export: a clean export as a real till would hand it over.

    uv run python -m jambo_ml.simulate.messy_export --export <a clean export> \\
        --out <a new folder> --answers <another new folder> --seed <a large random number>

A run can have wrong records in it, but the file they come in is perfect: every line has the right
name of an item, every return points at its sale, and the stock of every size is there for every
day. No till gives that. This turns the folder that export.py made into what one does give:

    <out>/messy_export.json
    <out>/till/synthetic_till_<table>.parquet
    <answers>/answers.json
    <answers>/synthetic_hidden_messy_<table>.parquet

- Off by default: nothing calls it, and export.py and every run stay as they are.
- It has the till's own names. An item is a code and a text, and never its variant_id. The answers
  say which item, sale and return each line really is, and name every line that was damaged.
- **Never give a model the answers, nor the clean export of the same run beside the messy one.**
- The stock follows from the lines. A pair that was rung up as another size is still there by the
  till, the other one is missing, and the next count mends both.
- The shop in the run never felt any of it: its owner bought by the clean record. wrong_rings,
  wrong_boxes and late entries are the mistakes that an owner acts on. A run with wrong_rings has
  wrong scans already, so leave them out here (--without "wrong scan").
- An export of an earlier moment has the same damage as far as it had happened by then. Lines that
  somebody edits later are the exception on purpose: two exports can disagree about one day.

That tills can do each of these things is documented for most of them. How often they do it is known
for none, so every rate is OUR ASSUMPTION. docs/rebuild/MESSY-RECORDS.md says what each rests on and
what would settle it.
"""

import argparse
import json
import sys
from collections import defaultdict
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, replace
from datetime import UTC, date, datetime, time, timedelta
from hashlib import blake2b
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from types import MappingProxyType
from typing import Any, Final, Literal, get_args
from zoneinfo import ZoneInfo

import polars as pl

from jambo_ml.simulate.weekly import observed_table

StockHistory = Literal["none", "month ends", "180 days", "all days"]

# What can be wrong. Each can be left out, and that never moves the dice of another.
KINDS: Final = (
    "misc line",
    "wrong scan",
    "shared code",
    "reused code",
    "refund without sale",
    "split refund",
    "edited later",
    "history lost",
    "stock means something else",
    "blank field",
)

# The least, the usual and the most of a shop. ALL OUR ASSUMPTION: that it can happen is documented
# (evidence/stock.md, sections 7 and 8) or likely, and nobody has counted how often it does.
RATES: Final[Mapping[str, tuple[float, float, float]]] = MappingProxyType(
    {
        "misc": (0.01, 0.04, 0.10),  # of the sale lines have no item
        "wrong_scan": (0.005, 0.015, 0.04),  # of the sale lines are of another size or colour
        "unlinked": (0.02, 0.10, 0.25),  # of the refunds point at no sale
        "shared_code": (0.0, 0.01, 0.05),  # of the items have the code of another size
        "reused_code": (0.0, 0.05, 0.20),  # of the items that come later get the code of an old one
        "split_refund": (0.0, 0.02, 0.08),  # of the refunds are paid out in two ways
        "edited": (0.0, 0.003, 0.02),  # of the sale lines are changed or deleted later
        "blank": (0.0, 0.05, 0.25),  # of the items lack a size or a colour in the product file
        "held": (0.0, 0.02, 0.06),  # of the items in stock have a pair put by for somebody
        "keeps_months": (3.0, 12.0, 36.0),  # how far back the lines go
    }
)
# Of the shops: what their till has of the stock of past days. One documented till has the ends of
# the months, one the changes of 180 days, and for one nothing was found.
HISTORY_KEPT: Final[Mapping[StockHistory, float]] = MappingProxyType(
    {"none": 0.4, "month ends": 0.4, "180 days": 0.2}
)
CHANGES_KEPT_DAYS: Final = 180
NEW_TILL: Final = (
    0.2  # of shops change to another till within the first two years, and lose the old
)
A_GAP: Final = 0.25  # of shops lack the lines of some days
GAP_DAYS: Final = (1, 14)
NEW_MEANING: Final = 0.3  # of shops: from one day on the number of the stock means something else
SOME_DAY: Final = (1, 730)  # the days of the run on which these three can happen

GONE_FOR_DAYS: Final = 60  # nothing sold for so long and none left: its code can be given away
EDITED_WITHIN: Final = (1, 60)  # days after the sale
MOVED_BACK: Final = (1, 7)  # days, when somebody changes the day of a sale
EDITS: Final = (("day moved back", 0.4), ("price changed", 0.4), ("line deleted", 0.2))
CHEAPER: Final = (0.5, 0.95)  # what is left of a price that somebody changes
BESIDE: Final = 0.8  # of wrong scans are of the size next to it, if there is one
TENDERS: Final = (("card", 0.80), ("cash", 0.15), ("gift card", 0.05))
MISC_TEXTS: Final = ("MISC", "misc", "Shoes", "Open item", "Custom sale", "")

_NOTE: Final = "messy_export.json"
_DAYS_A_MONTH: Final = 30.4
_ABOUT: Final = (
    "This is generated data. A program made up these stores and played through their days, and "
    "another one made the records as untidy as a till can. No row describes a real store, product "
    "or person."
)
_WARNING: Final = (
    "made_from is a code for the starting number of the run. Never give a model two exports with "
    "one code, or put them on both sides of a split between training and testing. That holds for "
    "a messy and a clean export of one run as well."
)


@dataclass(frozen=True, slots=True)
class Mess:
    """How untidy the records of one shop are. Days are counted from its first one, which is 0."""

    misc: float
    wrong_scan: float
    shared_code: float
    reused_code: float
    unlinked: float
    split_refund: float
    edited: float
    blank: float
    held: float
    keeps_months: float | None  # None: everything
    till_since_day: int | None  # None: always the same till
    gap_from_day: int | None
    gap_days: int
    stock_history: StockHistory
    # Until this day the number is what is free to sell, and from it on what is there, with the
    # pairs that are put by. None: always what is there.
    means_on_hand_from_day: int | None

    def __post_init__(self) -> None:
        shares = [getattr(self, name) for name in RATES if name != "keeps_months"]
        days = (self.till_since_day, self.gap_from_day, self.means_on_hand_from_day)
        if (
            not all(0 <= share <= 1 for share in shares)
            or (self.keeps_months is not None and not 0 < self.keeps_months < float("inf"))
            or any(day is not None and day < 0 for day in days)
            or self.gap_days < 0
            or self.stock_history not in get_args(StockHistory)
        ):
            raise ValueError(f"impossible records: {self!r}")


NO_MESS: Final = Mess(
    **dict.fromkeys((name for name in RATES if name != "keeps_months"), 0.0),
    keeps_months=None,
    till_since_day=None,
    gap_from_day=None,
    gap_days=0,
    stock_history="all days",
    means_on_hand_from_day=None,
)


def draw_mess(seed: int, store_id: str) -> Mess:
    """One shop's records, for good. Each part has dice of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def dice(name: str) -> Random:
        return Random(f"messy-shop-v1/{seed}/{store_id}/{name}")

    def some_day(name: str, share: float) -> int | None:
        draw = dice(name)
        return draw.randint(*SOME_DAY) if draw.random() < share else None

    rates = {
        name: dice(name).triangular(low, high, usual) for name, (low, usual, high) in RATES.items()
    }
    kept = dice("stock history").choices(list(HISTORY_KEPT), list(HISTORY_KEPT.values()))[0]
    gap = some_day("gap", A_GAP)
    return Mess(
        **rates,
        till_since_day=some_day("new till", NEW_TILL),
        gap_from_day=gap,
        gap_days=0 if gap is None else dice("gap days").randint(*GAP_DAYS),
        stock_history=kept,
        means_on_hand_from_day=some_day("new meaning", NEW_MEANING),
    )


def _only(mess: Mess, kinds: Collection[str]) -> Mess:
    """The same shop without the kinds that are left out."""
    part = {
        "misc line": ("misc",),
        "wrong scan": ("wrong_scan",),
        "shared code": ("shared_code",),
        "reused code": ("reused_code",),
        "refund without sale": ("unlinked",),
        "split refund": ("split_refund",),
        "edited later": ("edited",),
        "history lost": (
            "keeps_months",
            "till_since_day",
            "gap_from_day",
            "gap_days",
            "stock_history",
        ),
        "stock means something else": ("held", "means_on_hand_from_day"),
        "blank field": ("blank",),
    }
    tidy = {
        name: getattr(NO_MESS, name)
        for kind, names in part.items()
        if kind not in kinds
        for name in names
    }
    return replace(mess, **tidy)


def messy_export(
    export_dir: Path,
    out: Path,
    answers: Path,
    *,
    seed: int,
    kinds: Collection[str] = KINDS,
    mess: Mapping[str, Mess] | None = None,
) -> Path:
    """Write a till's version of a clean export to out, and what is true of it to answers.

    seed is for the damage only. Take a large random one: whoever has it can undo the damage. mess
    can say how untidy a shop is, by store_id, and every other shop draws. Both folders get their
    names only when everything is in them.
    """
    if unknown := sorted(set(kinds) - set(KINDS)):
        raise ValueError(f"no such kind of damage: {', '.join(unknown)}")
    note = _check_folders(export_dir, out, answers)
    tables = {
        name: observed_table(export_dir, name).collect()
        for name in (
            "stores",
            "catalog",
            "opening_stock",
            "sales",
            "returns",
            "adjustments",
            "purchase_orders",
            "receipts",
        )
    }
    changes = export_dir / "observed" / "synthetic_observed_price_list_changes.parquet"
    tables["price_list_changes"] = pl.read_parquet(changes) if changes.is_file() else pl.DataFrame()
    moment = _moment(note, tables)

    parts: defaultdict[str, list[pl.DataFrame]] = defaultdict(list)
    for store in tables["stores"].sort("store_id").iter_rows(named=True):
        name = store["store_id"]
        its_mess = (mess or {}).get(name) or draw_mess(seed, name)
        own = {
            table: rows.filter(pl.col("store_id") == name) if rows.width else rows
            for table, rows in tables.items()
        }
        till = _Till(seed, store, own, _only(its_mess, kinds), moment)
        for table, rows in till.hand_over().items():
            parts[table].append(rows)
    whole = {table: pl.concat(rows) for table, rows in parts.items()}

    out.parent.mkdir(parents=True, exist_ok=True)
    answers.parent.mkdir(parents=True, exist_ok=True)
    with (
        TemporaryDirectory(prefix=".unfinished-messy-", dir=out.parent) as first,
        TemporaryDirectory(prefix=".unfinished-messy-", dir=answers.parent) as second,
    ):
        work, hidden = Path(first) / "till", Path(second) / "answers"
        (work / "till").mkdir(parents=True)
        hidden.mkdir()
        about = {}
        for table, rows in whole.items():
            if table in _ANSWERS:
                rows.write_parquet(hidden / f"synthetic_hidden_messy_{table}.parquet")
            else:
                rows.write_parquet(work / "till" / f"synthetic_till_{table}.parquet")
                about[table] = {"rows": rows.height, "columns": rows.columns}
        made_from = note.get("made_from")
        said = {"about": _ABOUT, "warning": _WARNING, "made_from": made_from}
        said |= {"as_of": note.get("as_of"), "tables": about}
        _write(work / _NOTE, said)
        truth = {"about": _ABOUT, "made_from": made_from, "seed": seed}
        truth |= {"kinds": [kind for kind in KINDS if kind in kinds]}
        _write(hidden / "answers.json", truth)
        hidden.rename(answers)
        work.rename(out)
    return out


# The tables that go into the answers. All others are what the till hands over.
_ANSWERS: Final = {
    "shops",
    "true_items",
    "true_sale_lines",
    "true_refund_lines",
    "damage",
}


_TIME: Final = pl.Datetime("us", "UTC")
_WHERE: Final = {"day_": pl.Date, "at_": _TIME}  # for what is lost. They are not handed over
_SALE_LINE: Final = (
    "receipt_no",
    "line",
    "sold_at",
    "item_code",
    "item_text",
    "units",
    "paid_cents",
    "tender",
)
_TRUE_SALE: Final = (
    "receipt_no",
    "line",
    "event_id",
    "variant_id",
    "rung_as",
    "true_sold_at",
    "true_paid_cents",
)
_SALES: Final = {
    "receipt_no": pl.Int64,
    "line": pl.Int64,
    "sold_at": _TIME,
    "item_code": pl.String,
    "item_text": pl.String,
    "units": pl.Int64,
    "paid_cents": pl.Int64,
    "tender": pl.String,
    "event_id": pl.String,
    "variant_id": pl.String,
    "scanned": pl.String,
    "rung_as": pl.String,
    "true_sold_at": _TIME,
    "true_paid_cents": pl.Int64,
    "deleted": pl.Boolean,
    **_WHERE,
}
_REFUND_LINE: Final = ("item_code", "item_text", "units", "refund_cents", "tender", "restocked")
_TRUE_REFUND: Final = (
    "refund_no",
    "tender",
    "event_id",
    "sale_event_id",
    "receipt_no",
    "line",
    "variant_id",
)
_REFUNDS: Final = {
    "refund_no": pl.Int64,
    "refunded_at": _TIME,
    "receipt_no": pl.Int64,
    "line": pl.Int64,
    "item_code": pl.String,
    "item_text": pl.String,
    "units": pl.Int64,
    "refund_cents": pl.Int64,
    "tender": pl.String,
    "restocked": pl.Boolean,
    "event_id": pl.String,
    "sale_event_id": pl.String,
    "variant_id": pl.String,
    "unlinked_": pl.Boolean,
    **_WHERE,
}
_ORDERS: Final = {
    "order_no": pl.Int64,
    "line": pl.Int64,
    "ordered_at": _TIME,
    "item_code": pl.String,
    "item_text": pl.String,
    "supplier": pl.String,
    "units": pl.Int64,
    "unit_cost_cents": pl.Int64,
    "promised_day": pl.Date,
    **_WHERE,
}
_ORDER_LINE: Final = tuple(name for name in _ORDERS if name not in _WHERE)
_DELIVERIES: Final = {
    "order_no": pl.Int64,
    "line": pl.Int64,
    "delivered_at": _TIME,
    "item_code": pl.String,
    "item_text": pl.String,
    "received_units": pl.Int64,
    "cancelled_units": pl.Int64,
    **_WHERE,
}
_DELIVERY_LINE: Final = tuple(name for name in _DELIVERIES if name not in _WHERE)
_ITEMS: Final = {
    "item_code": pl.String,
    "item_text": pl.String,
    "size": pl.String,
    "color": pl.String,
    "supplier": pl.String,
    "cost_cents": pl.Int64,
    "price_cents": pl.Int64,
    "added_at": _TIME,
}
_STOCK: Final = ("item_code", "item_text", "units")
_CHANGE: Final = ("changed_at", "item_code", "item_text", "change")


@dataclass(slots=True)
class _Item:
    """One line of the till's product file."""

    row: dict[str, Any]
    code: str
    text: str
    # What the till takes a scan of this item for. It is another one when they share a code, or
    # when the code was given to a newer item.
    is_for: str
    given_away_at: datetime | None = None

    @property
    def name(self) -> str:
        """The true name, which the till does not have."""
        return self.row["variant_id"]


class _Till:
    """The till of one shop, and what it would hand over at one moment."""

    def __init__(
        self,
        seed: int,
        store: Mapping[str, Any],
        tables: Mapping[str, pl.DataFrame],
        mess: Mess,
        moment: datetime,
    ) -> None:
        self.seed, self.store_id, self.mess = seed, store["store_id"], mess
        self.store, self.tables, self.moment = store, tables, moment
        self.zone = ZoneInfo(store["timezone"])
        self.first: date = store["at"].astimezone(self.zone).date()
        self.damage: list[dict[str, Any]] = []
        # Every change of a record: the item, when, the number of the row, what it was in the clean
        # export, what the till got wrong by it, and whether it was a count.
        self.moves: list[tuple[str, datetime, int, int, int, bool]] = []
        self.items = self._product_file()

    # --- Dice ---

    def _dice(self, *name: object) -> Callable[[], float]:
        """Numbers from 0 to 1 for one thing, the same whenever and in whatever order it is asked.

        A Random for each of a million lines takes long, and a digest does not.
        """
        text = "/".join(map(str, ("messy-v1", self.seed, self.store_id, *name)))
        numbers = blake2b(text.encode(), digest_size=64).digest()
        place = iter(range(0, 64, 8))

        def draw() -> float:
            start = next(place)
            return int.from_bytes(numbers[start : start + 8]) / 2**64

        return draw

    def _broken(
        self, kind: str, document: str, what: str, at: datetime | None, clean: str | None = None
    ) -> None:
        self.damage.append(
            {
                "store_id": self.store_id,
                "kind": kind,
                "document": document,
                "what": what,
                "at": at,
                "event_id": clean,
            }
        )

    # --- The product file ---

    def _product_file(self) -> dict[str, _Item]:
        rows = self.tables["catalog"].sort("sequence", "variant_id").to_dicts()
        items: dict[str, _Item] = {}
        used: set[str] = set()
        shoes: defaultdict[tuple[str, str], list[_Item]] = defaultdict(list)
        self.alike: defaultdict[str, list[_Item]] = defaultdict(list)
        gone = _Gone(self.tables)
        shouts, short = (self._dice("text")() < 0.5, self._dice("colours")() < 0.5)
        for row in rows:
            name = row["variant_id"]
            item = _Item(row, self._new_code(name, used), _text(row, shouts, short), name)
            share = self._dice("shared code", name)
            same = [one for one in shoes[row["style_id"], row["color"]] if one.is_for == one.name]
            if same and share() < self.mess.shared_code:
                twin = same[int(share() * len(same))]
                item.code, item.is_for = twin.code, twin.name
                self._broken("shared code", item.code, f"also {twin.text}", row["available_at"])
            elif row["available_at"] > self.store["available_at"]:
                self._maybe_take_an_old_code(item, items, gone)
            items[name] = item
            shoes[row["style_id"], row["color"]].append(item)
            self.alike[row["style_id"]].append(item)
        return items

    def _new_code(self, name: str, used: set[str]) -> str:
        """Twelve digits, and never two the same by accident."""
        turn = 0
        while (code := f"{int(self._dice('code', name, turn)() * 9e11) + 100_000_000_000}") in used:
            turn += 1
        used.add(code)
        return code

    def _maybe_take_an_old_code(
        self, item: _Item, items: Mapping[str, _Item], gone: "_Gone"
    ) -> None:
        dice = self._dice("reused code", item.name)
        if dice() >= self.mess.reused_code:
            return
        at = item.row["available_at"]
        shared = {one.is_for for one in items.values() if one.is_for != one.name}
        old = [
            one
            for one in items.values()
            if one.is_for == one.name
            and one.name not in shared
            and one.row["style_id"] != item.row["style_id"]
            and gone.by(one.name, at)
        ]
        if not old:
            return
        before = old[int(dice() * len(old))]
        item.code, before.is_for, before.given_away_at = before.code, item.name, at
        self._broken("reused code", item.code, f"was {before.text}", at)

    def _taken_for(self, name: str, at: datetime) -> str:
        """The item whose stock moves when this one is scanned at this moment."""
        while True:
            item = self.items[name]
            if item.is_for == name or (item.given_away_at is not None and at < item.given_away_at):
                return name
            name = item.is_for

    def _today(self, name: str) -> _Item:
        """The line of the product file that a code of this item leads to today."""
        return self.items[self._taken_for(name, self.moment)]

    def _in_the_file(self) -> list[_Item]:
        return [item for item in self.items.values() if item.given_away_at is None]

    # --- What is handed over ---

    def hand_over(self) -> dict[str, pl.DataFrame]:
        for row in self.tables["opening_stock"].iter_rows(named=True):
            self._moves(row["variant_id"], row, row["recorded_units"], row["variant_id"])
        sales, refunds = self._lines()
        orders, deliveries = self._orders()
        record = self._record()
        self._say_what_is_lost(sales)
        lost = pl.struct("day_", "at_").map_elements(
            lambda row: self._is_lost(row["day_"], row["at_"]), return_dtype=pl.Boolean
        )
        kept = sales.filter(~lost)
        there = kept.select("receipt_no", "line", still=pl.lit(True))
        refunds = refunds.filter(~lost).join(there, on=["receipt_no", "line"], how="left")
        linked = pl.col("still").fill_null(False) & ~pl.col("unlinked_")
        store = pl.lit(self.store_id).alias("store_id")
        return {
            "stores": pl.DataFrame(
                [
                    {
                        name: self.store[name]
                        for name in ("store_id", "timezone", "currency", "open_hour", "close_hour")
                    }
                ]
            ),
            "items": self._items_today(),
            "sale_lines": kept.select(store, *_SALE_LINE),
            "refund_lines": refunds.select(
                store,
                "refund_no",
                "refunded_at",
                pl.when(linked).then("receipt_no").alias("receipt_no"),
                pl.when(linked).then("line").alias("line"),
                *_REFUND_LINE,
            ),
            "order_lines": orders.filter(~lost).select(store, *_ORDER_LINE),
            "delivery_lines": deliveries.filter(~lost).select(store, *_DELIVERY_LINE),
            "stock_today": self._stock_today(record).select(store, *_STOCK),
            "stock_history": self._stock_history(record).select(store, "day", *_STOCK),
            "stock_changes": self._stock_changes(record).select(store, *_CHANGE),
            "shops": pl.DataFrame(
                [{"store_id": self.store_id, "first_day": self.first, **asdict(self.mess)}],
                schema_overrides={
                    "keeps_months": pl.Float64,
                    "till_since_day": pl.Int64,
                    "gap_from_day": pl.Int64,
                    "means_on_hand_from_day": pl.Int64,
                },
            ),
            "true_items": self._frame(
                (
                    {
                        "item_code": item.code,
                        "item_text": item.text,
                        "variant_id": item.name,
                        "scans_as": self._today(item.name).name,
                        "code_given_away_at": item.given_away_at,
                    }
                    for item in self.items.values()
                ),
                {
                    "item_code": pl.String,
                    "item_text": pl.String,
                    "variant_id": pl.String,
                    "scans_as": pl.String,
                    "code_given_away_at": _TIME,
                },
            ),
            "true_sale_lines": sales.select(store, *_TRUE_SALE),
            "true_refund_lines": refunds.select(store, *_TRUE_REFUND),
            "damage": self._frame(
                self.damage,
                {
                    "store_id": pl.String,
                    "kind": pl.String,
                    "document": pl.String,
                    "what": pl.String,
                    "at": _TIME,
                    "event_id": pl.String,
                },
            ),
        }

    def _frame(self, rows: Iterable[Mapping[str, Any]], schema: Mapping[str, Any]) -> pl.DataFrame:
        whole = {"store_id": pl.String, **schema}
        return pl.DataFrame([{"store_id": self.store_id, **row} for row in rows], schema=whole)

    # --- Sales and refunds ---

    def _lines(self) -> tuple[pl.DataFrame, pl.DataFrame]:
        starts_at = 1000 + int(self._dice("first receipt")() * 90_000)
        receipts: dict[tuple[datetime, datetime], int] = {}
        lines: defaultdict[int, int] = defaultdict(int)
        sales: dict[str, dict[str, Any]] = {}
        for sale in self.tables["sales"].sort("available_at", "sequence").iter_rows(named=True):
            number = receipts.setdefault(
                (sale["at"], sale["available_at"]), starts_at + len(receipts)
            )
            lines[number] += 1
            sales[sale["event_id"]] = self._rung_up(sale, number, lines[number])
        refunds: list[dict[str, Any]] = []
        for number, back in enumerate(
            self.tables["returns"].sort("available_at", "sequence").iter_rows(named=True), 1
        ):
            refunds += self._refunded(back, number, sales[back["sale_id"]])
        rows = [sale for sale in sales.values() if not sale["deleted"]]
        return self._frame(rows, _SALES), self._frame(refunds, _REFUNDS)

    def _rung_up(self, sale: Mapping[str, Any], number: int, line: int) -> dict[str, Any]:
        """One line of a receipt: what the till wrote, and how its stock moved."""
        true, clean, at = sale["variant_id"], sale["event_id"], sale["available_at"]
        document = f"{number}/{line}"
        scanned: str | None = true
        # Two draws for whether, so that leaving out one kind does not move the other.
        dice = self._dice("scan", clean)
        misc, wrong = dice() < self.mess.misc, dice() < self.mess.wrong_scan
        if misc:
            scanned = None
            self._broken("misc line", document, f"was {self.items[true].text}", at, clean)
        elif wrong and (other := self._mistaken(true, at, dice)) is not None:
            scanned = other
            self._broken("wrong scan", document, f"was {self.items[true].text}", at, clean)
        rung_as = None if scanned is None else self._taken_for(scanned, at)
        self._moves(true, sale, -1, rung_as)
        shown = None if scanned is None else self._today(scanned)
        texts = self._dice("misc text", clean)
        row = {
            "receipt_no": number,
            "line": line,
            # One time: when it was keyed in. That it was sold the day before is not in the till.
            "sold_at": at,
            "item_code": None if scanned is None else self.items[scanned].code,
            "item_text": MISC_TEXTS[int(texts() * len(MISC_TEXTS))]
            if shown is None
            else shown.text,
            "units": sale["units"],
            "paid_cents": sale["paid_cents"],
            "tender": _pick(TENDERS, self._dice("tender", number)()),
            "event_id": clean,
            "variant_id": true,
            "scanned": scanned,
            "rung_as": rung_as,
            "true_sold_at": sale["at"],
            "true_paid_cents": sale["paid_cents"],
            "deleted": False,
        }
        self._maybe_edit(row, document)
        return row | {"day_": self._day(row["sold_at"]), "at_": row["sold_at"]}

    def _mistaken(self, true: str, at: datetime, dice: Callable[[], float]) -> str | None:
        """Another size or colour of the same shoe that the till knew by then."""
        row = self.items[true].row
        known = [
            one
            for one in self.alike[row["style_id"]]
            if one.name != true and one.row["available_at"] <= at and one.given_away_at is None
        ]
        beside = [
            one
            for one in known
            if one.row["color"] == row["color"]
            and abs(one.row["size_index"] - row["size_index"]) == 1
        ]
        near, which = dice() < BESIDE, dice()
        among = beside if near and beside else known
        return among[int(which * len(among))].name if among else None

    def _maybe_edit(self, row: dict[str, Any], document: str) -> None:
        """Somebody changes a line days later, and nothing in it says so."""
        dice = self._dice("edit", row["event_id"])
        if dice() >= self.mess.edited:
            return
        at = row["sold_at"] + timedelta(days=_whole(dice(), EDITED_WITHIN), minutes=7)
        what, size = _pick(EDITS, dice()), dice()
        if at >= self.moment:
            return
        if what == "day moved back":
            back = row["sold_at"] - timedelta(days=_whole(size, MOVED_BACK))
            if self._day(back) < self.first:
                return
            row["sold_at"] = back
        elif what == "price changed":
            low, high = CHEAPER
            cents = int(row["paid_cents"] * (low + size * (high - low)))
            if cents == row["paid_cents"]:
                return
            row["paid_cents"] = cents
        else:
            row["deleted"] = True
            if row["rung_as"] is not None:
                self.moves.append((self._taken_for(row["rung_as"], at), at, 0, 0, 1, False))
        self._broken("edited later", document, what, at, row["event_id"])

    def _refunded(
        self, back: Mapping[str, Any], number: int, sale: Mapping[str, Any]
    ) -> list[dict[str, Any]]:
        """The rows of one refund. A till looks the item up on the receipt, if there is one."""
        true, clean, at = back["variant_id"], back["event_id"], back["available_at"]
        unlinked = self._dice("unlinked", clean)() < self.mess.unlinked
        scanned = true if unlinked else sale["scanned"]
        if back["restocked"]:
            onto = None if scanned is None else self._taken_for(scanned, at)
            self._moves(true, back, 1, onto)
        row = {
            "refund_no": number,
            "refunded_at": at,
            "receipt_no": sale["receipt_no"],
            "line": sale["line"],
            "item_code": None if scanned is None else self.items[scanned].code,
            "item_text": sale["item_text"] if scanned is None else self._today(scanned).text,
            "units": 1,
            "refund_cents": back["refund_cents"],
            # The one till that says what it does without a receipt gives no money (ES-018).
            "tender": "gift card" if unlinked else sale["tender"],
            "restocked": back["restocked"],
            "event_id": clean,
            "sale_event_id": back["sale_id"],
            "variant_id": true,
            "unlinked_": unlinked,
            "day_": self._day(at),
            "at_": at,
        }
        if unlinked:
            self._broken("refund without sale", str(number), "no receipt", at, clean)
            return [row]
        dice = self._dice("split", clean)
        cents = back["refund_cents"]
        if dice() >= self.mess.split_refund or cents < 2:
            return [row]
        part = min(max(int(cents * (0.2 + 0.6 * dice())), 1), cents - 1)
        other = "cash" if row["tender"] == "gift card" else "gift card"
        self._broken("split refund", str(number), f"part on {other}", at, clean)
        return [row | {"refund_cents": cents - part}, row | {"refund_cents": part, "tender": other}]

    # --- Orders and deliveries ---

    def _orders(self) -> tuple[pl.DataFrame, pl.DataFrame]:
        """What was ordered and what came. They are typed in from paper, by the name of the item."""
        numbers: dict[tuple[date, str], int] = {}
        lines: defaultdict[int, int] = defaultdict(int)
        places: dict[str, tuple[int, int]] = {}
        orders, deliveries = [], []
        for row in self.tables["purchase_orders"].sort("sequence").iter_rows(named=True):
            number = numbers.setdefault((row["day"], row["supplier_id"]), len(numbers) + 1)
            lines[number] += 1
            places[row["order_id"]] = number, lines[number]
            item = self._today(row["variant_id"]) if self._is_away(row["variant_id"]) else None
            item = item or self.items[row["variant_id"]]
            orders.append(
                {
                    "order_no": number,
                    "line": lines[number],
                    "ordered_at": row["available_at"],
                    "item_code": item.code,
                    "item_text": item.text,
                    "supplier": row["supplier_id"],
                    "units": row["units"],
                    "unit_cost_cents": row["unit_cost_cents"],
                    "promised_day": row["promised_day"],
                    "day_": row["day"],
                    "at_": row["available_at"],
                }
            )
        for row in self.tables["receipts"].sort("sequence").iter_rows(named=True):
            true, at = row["variant_id"], row["available_at"]
            given = self.items[true].given_away_at
            onto = true if given is None or at < given else self._taken_for(true, at)
            self._moves(true, row, row["received_units"], onto)
            item = self._today(true) if given is not None else self.items[true]
            number, line = places.get(row["order_id"], (None, None))
            deliveries.append(
                {
                    "order_no": number,
                    "line": line,
                    "delivered_at": at,
                    "item_code": item.code,
                    "item_text": item.text,
                    "received_units": row["received_units"],
                    "cancelled_units": row["cancelled_units"],
                    "day_": row["day"],
                    "at_": at,
                }
            )
        return self._frame(orders, _ORDERS), self._frame(deliveries, _DELIVERIES)

    def _is_away(self, name: str) -> bool:
        return self.items[name].given_away_at is not None

    # --- The stock ---

    def _moves(self, true: str, row: Mapping[str, Any], units: int, onto: str | None) -> None:
        """A change of the clean record, and which item's record the till changed instead."""
        at, number = row["available_at"], row["sequence"]
        same = onto == true
        self.moves.append((true, at, number, units, 0 if same else -units, False))
        if onto is not None and not same:
            self.moves.append((onto, at, number, 0, units, False))

    def _record(self) -> pl.DataFrame:
        """What the till has of every item after each change.

        A count sets it to what is on the shelf, so it ends every mistake from before it.
        """
        moves = list(self.moves)
        for row in self.tables["adjustments"].iter_rows(named=True):
            name, units = row["variant_id"], row["delta_units"]
            moves.append((name, row["available_at"], row["sequence"], units, 0, True))
        schema = {
            "variant_id": pl.String,
            "at": _TIME,
            "number": pl.Int64,
            "clean": pl.Int64,
            "wrong": pl.Int64,
            "is_count": pl.Boolean,
        }
        own = "variant_id"
        wrong_at_count = pl.when("is_count").then("wrong_so_far")
        return (
            pl.DataFrame(moves, schema=schema, orient="row")
            .sort("at", "number", own, "is_count")
            .with_columns(
                clean_so_far=pl.col("clean").cum_sum().over(own),
                wrong_so_far=pl.col("wrong").cum_sum().over(own),
            )
            .with_columns(
                mended=wrong_at_count.forward_fill().over(own).fill_null(0),
                mended_before=wrong_at_count.forward_fill().shift(1).over(own).fill_null(0),
            )
            .with_columns(
                units=pl.col("clean_so_far") + pl.col("wrong_so_far") - pl.col("mended"),
                change=pl.col("clean") - pl.col("wrong_so_far") + pl.col("mended_before"),
            )
        )

    def _known_items(self) -> pl.DataFrame:
        rows = [
            (item.name, item.code, item.text, item.row["available_at"])
            for item in self._in_the_file()
        ]
        schema = {
            "variant_id": pl.String,
            "item_code": pl.String,
            "item_text": pl.String,
            "known_from": _TIME,
        }
        return pl.DataFrame(rows, schema=schema, orient="row")

    def _stock_at(
        self, record: pl.DataFrame, moments: Sequence[tuple[date, datetime]]
    ) -> pl.DataFrame:
        """The number that the till showed for every item at each of these moments."""
        days = pl.DataFrame(moments, schema={"day": pl.Date, "at": _TIME}, orient="row")
        wanted = (
            days.join(self._known_items(), how="cross")
            .filter(pl.col("known_from") < pl.col("at"))
            .sort("at")
        )
        # What changed at midnight itself belongs to the next day.
        then = record.select("variant_id", "at", "units").with_columns(
            at=pl.col("at") + timedelta(microseconds=1)
        )
        found = wanted.join_asof(
            then, on="at", by="variant_id", check_sortedness=False
        ).with_columns(pl.col("units").fill_null(0))
        return self._as_it_is_meant(found).sort("day", "item_code", "item_text")

    def _as_it_is_meant(self, stock: pl.DataFrame) -> pl.DataFrame:
        """Without the pairs that are put by, as long as the number means what is free to sell."""
        begins = self.mess.means_on_hand_from_day
        if begins is None or not self.mess.held:
            return stock
        until = self.first + timedelta(days=begins)
        old = stock.filter((pl.col("day") < until) & (pl.col("units") > 0))
        pairs = old.select("variant_id", month=pl.col("day").dt.truncate("1mo")).unique()
        put_by = [
            row
            for row in pairs.iter_rows()
            if self._dice("put by", row[0], row[1])() < self.mess.held
        ]
        schema = {"variant_id": pl.String, "month": pl.Date}
        held = pl.DataFrame(put_by, schema=schema, orient="row").with_columns(held=pl.lit(1))
        return (
            stock.with_columns(month=pl.col("day").dt.truncate("1mo"))
            .join(held, on=["variant_id", "month"], how="left")
            .with_columns(
                units=pl.when((pl.col("day") < until) & (pl.col("units") > 0))
                .then(pl.col("units") - pl.col("held").fill_null(0))
                .otherwise("units")
            )
        )

    def _stock_today(self, record: pl.DataFrame) -> pl.DataFrame:
        return self._stock_at(record, [(self._day(self.moment), self.moment)])

    def _stock_history(self, record: pl.DataFrame) -> pl.DataFrame:
        """The stock at the end of past days, as many of them as this till keeps."""
        kept = self.mess.stock_history
        days = []
        for number in range((self._day(self.moment) - self.first).days):
            day = self.first + timedelta(days=number)
            midnight = datetime.combine(day + timedelta(days=1), time(), self.zone).astimezone(UTC)
            old = (self._day(self.moment) - day).days > CHANGES_KEPT_DAYS
            if (
                kept == "none"
                or (kept == "month ends" and (day + timedelta(days=1)).day != 1)
                or (kept == "180 days" and old)
                or midnight > self.moment
                or self._is_lost(day, midnight)
            ):
                continue
            days.append((day, midnight))
        return self._stock_at(record, days)

    def _stock_changes(self, record: pl.DataFrame) -> pl.DataFrame:
        """What counts did to the record. One that changed nothing leaves no line in a till."""
        begin = self.moment - timedelta(days=CHANGES_KEPT_DAYS)
        rows = record.filter(pl.col("is_count") & (pl.col("change") != 0)).join(
            self._known_items(), on="variant_id"
        )
        if self.mess.stock_history != "all days":
            rows = rows.filter(pl.col("at") >= begin)
        lost = pl.col("at").map_elements(
            lambda at: self._is_lost(self._day(at), at), return_dtype=pl.Boolean
        )
        return rows.filter(~lost).rename({"at": "changed_at"}).sort("changed_at", "number")

    def _items_today(self) -> pl.DataFrame:
        """The product file. A till has one price for an item, and it is the one of today."""
        changes = self.tables["price_list_changes"]
        latest = {}
        if changes.width:
            for row in changes.sort("available_at", "sequence").iter_rows(named=True):
                latest[row["variant_id"]] = row
        rows = []
        for item in self._in_the_file():
            prices = latest.get(item.name, item.row)
            size, color = self._dice("blank size", item.name), self._dice("blank color", item.name)
            no_size, no_color = size() < self.mess.blank, color() < self.mess.blank
            for lacks, what in ((no_size, "size"), (no_color, "color")):
                if lacks:
                    self._broken("blank field", item.code, what, item.row["available_at"])
            rows.append(
                {
                    "item_code": item.code,
                    "item_text": item.text,
                    "size": None if no_size else item.row["size"],
                    "color": None if no_color else item.row["color"],
                    "supplier": item.row["supplier_id"],
                    "cost_cents": prices["cost_cents"],
                    "price_cents": prices["list_price_cents"],
                    "added_at": item.row["available_at"],
                }
            )
        return self._frame(rows, _ITEMS).sort("item_code", "item_text")

    # --- What is not there any more ---

    def _day(self, at: datetime) -> date:
        return at.astimezone(self.zone).date()

    def _is_lost(self, day: date, at: datetime) -> bool:
        return self._why_lost(day, at) is not None

    def _why_lost(self, day: date, at: datetime) -> str | None:
        mess, number = self.mess, (day - self.first).days
        since, gap = self._till_since(), mess.gap_from_day
        if since is not None and number < since:
            return "from before the new till"
        months = mess.keeps_months
        if months is not None and at < self.moment - timedelta(days=months * _DAYS_A_MONTH):
            return "older than the till keeps"
        if gap is not None and gap <= number < gap + mess.gap_days:
            return "missing days"
        return None

    def _till_since(self) -> int | None:
        """The day of the new till, once it is there."""
        since = self.mess.till_since_day
        today = (self._day(self.moment) - self.first).days
        return since if since is not None and since <= today else None

    def _say_what_is_lost(self, sales: pl.DataFrame) -> None:
        counted: defaultdict[str, int] = defaultdict(int)
        for day, at in sales.select("day_", "at_").iter_rows():
            if (why := self._why_lost(day, at)) is not None:
                counted[why] += 1
        for why, lines in sorted(counted.items()):
            self._broken("history lost", why, f"{lines} sale lines", None)
        begins = self.mess.means_on_hand_from_day
        if begins is not None and begins <= (self._day(self.moment) - self.first).days:
            at = datetime.combine(self.first + timedelta(days=begins), time(), self.zone)
            what = "free to sell before, and on hand from then on"
            self._broken("stock means something else", "stock", what, at.astimezone(UTC))


class _Gone:
    """Which items a shop has done with: none left by the record, and none sold for a long time."""

    def __init__(self, tables: Mapping[str, pl.DataFrame]) -> None:
        moves = [
            tables["opening_stock"].select("variant_id", "available_at", n="recorded_units"),
            tables["receipts"].select("variant_id", "available_at", n="received_units"),
            tables["sales"].select("variant_id", "available_at", n=-pl.col("units")),
            tables["returns"].select(
                "variant_id", "available_at", n=pl.col("restocked").cast(pl.Int64)
            ),
            tables["adjustments"].select("variant_id", "available_at", n="delta_units"),
        ]
        self.moves: defaultdict[str, list[tuple[datetime, int]]] = defaultdict(list)
        for name, at, units in pl.concat(moves).sort("available_at").iter_rows():
            self.moves[name].append((at, units))
        self.sold: defaultdict[str, list[datetime]] = defaultdict(list)
        sales = tables["sales"].select("variant_id", "available_at").sort("available_at")
        for name, at in sales.iter_rows():
            self.sold[name].append(at)

    def by(self, name: str, at: datetime) -> bool:
        """Only by what had happened before this moment."""
        sold = [one for one in self.sold[name] if one < at]
        if not sold or sold[-1] > at - timedelta(days=GONE_FOR_DAYS):
            return False
        return sum(units for when, units in self.moves[name] if when < at) <= 0


def _text(row: Mapping[str, Any], shouts: bool, short: bool) -> str:
    """The name of an item as this shop writes it."""
    color = row["color"][:3] if short else row["color"]
    text = f"{row['style_id'].replace('-', ' ')} {color} {row['size']}"
    return text.upper() if shouts else text


def _pick(shares: Sequence[tuple[str, float]], place: float) -> str:
    for name, share in shares:
        if place < share:
            return name
        place -= share
    return shares[-1][0]


def _whole(place: float, between: tuple[int, int]) -> int:
    low, high = between
    return low + int(place * (high - low + 1))


# --- Folders ---


def _check_folders(export_dir: Path, out: Path, answers: Path) -> dict[str, Any]:
    """Refuse folders that would put the truth beside the mess. Returns the note of the export."""
    note = export_dir / "export.json"
    if not note.is_file():
        raise ValueError(
            f"{export_dir} is no export. Make one with jambo_ml.simulate.export first: a run has "
            "the hidden tables in it"
        )
    for new in (out, answers):
        if new.exists():
            raise ValueError(f"{new} already exists. Nothing is ever written over")
    clean, till, truth = (folder.resolve() for folder in (export_dir, out, answers))
    for one, other in ((till, truth), (truth, till), (till, clean), (truth, clean), (clean, till)):
        if one.is_relative_to(other):
            raise ValueError(f"{one} may not be inside {other}: one gives the other away")
    return json.loads(note.read_text(encoding="utf-8"))


def _moment(note: Mapping[str, Any], tables: Mapping[str, pl.DataFrame]) -> datetime:
    """The moment of the clean export. A whole run ends after its last row."""
    if note.get("as_of"):
        return datetime.fromisoformat(note["as_of"]).astimezone(UTC)
    last = [rows["available_at"].max() for rows in tables.values() if rows.height]
    return max(last) + timedelta(microseconds=1)


def _write(path: Path, note: Mapping[str, Any]) -> None:
    path.write_text(json.dumps(note, indent=2) + "\n", encoding="utf-8")


# --- The command ---


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m jambo_ml.simulate.messy_export",
        description="Turn a clean export of generated stores into what a real till hands over.",
    )
    parser.add_argument("--export", type=Path, required=True, help="a folder that export.py made")
    parser.add_argument("--out", type=Path, required=True, help="a new folder for the till's files")
    parser.add_argument(
        "--answers", type=Path, required=True, help="a new folder somewhere else for what is true"
    )
    parser.add_argument(
        "--seed", type=int, required=True, help="for the damage. Take a large random number"
    )
    parser.add_argument(
        "--without",
        action="append",
        default=[],
        choices=KINDS,
        help="a kind of damage to leave out",
    )
    given = parser.parse_args(argv)
    kinds = [kind for kind in KINDS if kind not in given.without]
    try:
        messy_export(given.export, given.out, given.answers, seed=given.seed, kinds=kinds)
    except ValueError as error:
        parser.error(str(error))
    note = json.loads((given.out / _NOTE).read_text(encoding="utf-8"))
    print(f"The till's files: {given.out}")
    for table, about in note["tables"].items():
        print(f"  {table}: {about['rows']:,} rows")
    print(f"What is true: {given.answers}")
    print("  Never give a model that folder, nor the clean export beside this one.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
