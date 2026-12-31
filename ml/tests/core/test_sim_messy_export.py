"""The messy export: a clean export as a real till would give it (docs/rebuild/MESSY-RECORDS.md).

One small shop is written down by hand here, with two sizes of one shoe, an old shoe and a new one.
Each kind of mess is switched on by itself at a rate of 1, so what it does can be counted.
Generated shops are in tests/integration/test_sim_messy_export_world.py.
"""

import json
from collections.abc import Collection, Mapping
from dataclasses import fields, replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.simulate.export import EXPORTED, code_for_seed
from jambo_ml.simulate.messy_export import (
    KINDS,
    NO_MESS,
    RATES,
    Mess,
    draw_mess,
    main,
    messy_export,
)

SHOP = "store-0"
FIRST = datetime(2026, 1, 5, 15, tzinfo=UTC)
EIGHT, NINE, OLD, NEW = (
    f"{SHOP}/{name}" for name in ("s-1/tan/8", "s-1/tan/9", "s-2/red/8", "s-3/blue/8")
)
MOMENT = datetime(2026, 7, 1, tzinfo=UTC)
TEXT = pl.String


def day(number: int, hour: float = 3) -> datetime:
    """An hour after the opening of a day, counted from 0."""
    return FIRST + timedelta(days=number, hours=hour)


class Shop:
    """Writes the tables of a clean export, one event after the other."""

    def __init__(self) -> None:
        self.rows: dict[str, list[dict[str, object]]] = {table: [] for table in EXPORTED}
        self.number = 0
        self.add(
            "stores", FIRST, timezone="America/Toronto", currency="CAD", open_hour=10, close_hour=18
        )
        for variant, units in ((EIGHT, 10), (NINE, 10), (OLD, 0)):
            self.lists(variant, FIRST, opening=units)

    def add(self, table: str, at: datetime, **more: object) -> str:
        self.number += 1
        name = f"obs-{self.number:06}"
        row = {
            "store_id": SHOP,
            "event_id": name,
            "sequence": self.number,
            "at": at,
            "available_at": at,
        }
        if "day" in EXPORTED[table]:
            row["day"] = (at - timedelta(hours=5)).date()
        self.rows[table].append(row | more)
        return name

    def lists(self, variant: str, at: datetime, opening: int | None = None) -> None:
        _, style, color, size = variant.split("/")
        about = {"style_id": style, "color": color, "size": size, "size_index": int(size) - 8}
        prices = {"cost_cents": 5000, "list_price_cents": 12000, "supplier_id": "supplier-1"}
        self.add("catalog", at, variant_id=variant, launch_day=at.date(), **about, **prices)
        if opening is not None:
            self.add("opening_stock", at, variant_id=variant, recorded_units=opening)

    def sells(self, variant: str, at: datetime, cents: int = 12000) -> str:
        return self.add(
            "sales",
            at,
            variant_id=variant,
            units=1,
            paid_cents=cents,
            currency="CAD",
            discount_bps=0,
        )

    def takes_back(self, sale: str, variant: str, at: datetime, restocked: bool = True) -> str:
        return self.add(
            "returns", at, sale_id=sale, variant_id=variant, refund_cents=12000, restocked=restocked
        )

    def counts(self, variant: str, at: datetime, change: int) -> str:
        return self.add("adjustments", at, variant_id=variant, delta_units=change)

    def write(self, folder: Path, as_of: datetime | None = MOMENT) -> Path:
        (folder / "observed").mkdir(parents=True)
        whole = {"sequence", "units", "paid_cents", "discount_bps", "recorded_units", "delta_units"}
        whole |= {"size_index", "cost_cents", "list_price_cents", "refund_cents", "open_hour"}
        whole |= {"close_hour", "received_units", "cancelled_units", "unit_cost_cents"}
        times = {"at", "available_at", "opens_at", "closes_at"}
        for table, columns in EXPORTED.items():
            types: dict[str, pl.DataType | type[pl.DataType]] = {
                name: pl.Int64
                if name in whole
                else pl.Datetime("us", "UTC")
                if name in times
                else pl.Date
                if name.endswith("day")
                else pl.Boolean
                if name in ("restocked", "is_open")
                else TEXT
                for name in columns
            }
            rows = [r for r in self.rows[table] if as_of is None or r["available_at"] < as_of]
            pl.DataFrame(rows, schema=types).write_parquet(
                folder / "observed" / f"synthetic_observed_{table}.parquet"
            )
        note = {
            "made_from": code_for_seed(42),
            "as_of": None if as_of is None else as_of.isoformat().replace("+00:00", "Z"),
        }
        (folder / "export.json").write_text(json.dumps(note))
        return folder


class Made:
    """A messy export with its answers, read back."""

    def __init__(self, out: Path, answers: Path) -> None:
        self.out, self.answers = out, answers

    def table(self, name: str) -> pl.DataFrame:
        return pl.read_parquet(self.out / "till" / f"synthetic_till_{name}.parquet")

    def answer(self, name: str) -> pl.DataFrame:
        return pl.read_parquet(self.answers / f"synthetic_hidden_messy_{name}.parquet")

    def stock(self) -> dict[str, int]:
        """What the till says it has today, by the item it really is."""
        rows = self.table("stock_today").join(
            self.answer("true_items").select("item_text", "item_code", "variant_id"),
            on=["item_text", "item_code"],
        )
        return dict(rows.select("variant_id", "units").iter_rows())


def make(
    tmp_path: Path,
    shop: Shop,
    mess: Mess,
    *,
    name: str = "a",
    seed: int = 1,
    as_of: datetime | None = MOMENT,
    kinds: Collection[str] = KINDS,
) -> Made:
    clean = shop.write(tmp_path / f"{name}-clean", as_of)
    out, answers = tmp_path / f"{name}-till", tmp_path / f"{name}-answers"
    messy_export(clean, out, answers, seed=seed, kinds=kinds, mess={SHOP: mess})
    return Made(out, answers)


# --- Nothing is off by itself ---


def test_without_mess_the_till_says_what_the_clean_export_says(tmp_path: Path) -> None:
    shop = Shop()
    first = shop.sells(EIGHT, day(1))
    shop.sells(NINE, day(2), 9000)
    shop.takes_back(first, EIGHT, day(3))
    shop.counts(NINE, day(4, 0), -2)
    made = make(tmp_path, shop, NO_MESS)
    lines = made.table("sale_lines")
    assert lines["paid_cents"].to_list() == [12000, 9000]
    assert lines["item_code"].null_count() == 0 and lines["item_code"].n_unique() == 2
    assert made.table("refund_lines")["receipt_no"].to_list() == lines["receipt_no"].to_list()[:1]
    assert made.stock() == {EIGHT: 10, NINE: 7, OLD: 0}
    assert made.answer("damage").is_empty()


def test_two_things_bought_together_are_on_one_receipt(tmp_path: Path) -> None:
    shop = Shop()
    shop.sells(EIGHT, day(1))
    shop.sells(NINE, day(1))
    shop.sells(NINE, day(2))
    lines = make(tmp_path, shop, NO_MESS).table("sale_lines")
    first, second, third = lines["receipt_no"].to_list()
    assert first == second and third == first + 1
    assert lines["line"].to_list() == [1, 2, 1]


# --- One kind at a time ---


def test_a_misc_line_has_no_item_and_the_stock_stays(tmp_path: Path) -> None:
    shop = Shop()
    shop.sells(EIGHT, day(1))
    made = make(tmp_path, shop, replace(NO_MESS, misc=1.0))
    assert made.table("sale_lines")["item_code"].to_list() == [None]
    assert made.table("sale_lines")["paid_cents"].to_list() == [12000]
    assert made.stock()[EIGHT] == 10, "the till never heard which pair it was"
    assert made.answer("true_sale_lines")["variant_id"].to_list() == [EIGHT]
    assert made.answer("damage")["kind"].to_list() == ["misc line"]


def test_a_count_mends_what_a_wrong_line_did_to_the_stock(tmp_path: Path) -> None:
    shop = Shop()
    shop.sells(EIGHT, day(1))
    shop.counts(EIGHT, day(9, 0), 0)
    shop.sells(EIGHT, day(10))
    made = make(tmp_path, shop, replace(NO_MESS, misc=1.0))
    assert made.stock()[EIGHT] == 9, "9 were counted, and one more left on the misc key"
    assert made.table("stock_changes")["change"].to_list() == [-1], "the till had 10 before"


def test_a_wrong_scan_makes_two_records_wrong(tmp_path: Path) -> None:
    shop = Shop()
    shop.sells(EIGHT, day(1))
    made = make(tmp_path, shop, replace(NO_MESS, wrong_scan=1.0))
    assert made.stock() == {EIGHT: 10, NINE: 9, OLD: 0}
    line = made.answer("true_sale_lines").row(0, named=True)
    assert (line["variant_id"], line["rung_as"]) == (EIGHT, NINE)


def test_a_shoe_with_one_size_cannot_be_scanned_as_another(tmp_path: Path) -> None:
    shop = Shop()
    shop.sells(OLD, day(1))
    made = make(tmp_path, shop, replace(NO_MESS, wrong_scan=1.0))
    assert made.answer("damage").is_empty()
    assert made.stock()[OLD] == -1


def test_a_refund_puts_back_what_the_line_took_off(tmp_path: Path) -> None:
    for name, mess in (
        ("misc", replace(NO_MESS, misc=1.0)),
        ("scan", replace(NO_MESS, wrong_scan=1.0)),
    ):
        shop = Shop()
        shop.takes_back(shop.sells(EIGHT, day(1)), EIGHT, day(5))
        made = make(tmp_path, shop, mess, name=name)
        assert made.stock() == {EIGHT: 10, NINE: 10, OLD: 0}, name


def test_a_shared_code_sells_the_other_size(tmp_path: Path) -> None:
    shop = Shop()
    shop.sells(EIGHT, day(1))
    shop.sells(NINE, day(2))
    made = make(tmp_path, shop, replace(NO_MESS, shared_code=1.0))
    items = made.answer("true_items").filter(pl.col("variant_id").is_in([EIGHT, NINE]))
    assert items["item_code"].n_unique() == 1, "both sizes have one code"
    assert made.table("sale_lines")["item_text"].n_unique() == 1
    assert made.stock() == {EIGHT: 8, NINE: 10, OLD: 0}


def test_a_reused_code_turns_old_sales_into_the_new_shoe(tmp_path: Path) -> None:
    shop = Shop()
    shop.add(
        "receipts",
        day(1),
        delivery_id="d",
        order_id="o",
        variant_id=OLD,
        received_units=1,
        cancelled_units=0,
    )
    shop.sells(OLD, day(2))
    shop.lists(NEW, day(100, 0))
    shop.sells(NEW, day(101))
    mess = replace(NO_MESS, reused_code=1.0)
    made = make(tmp_path, shop, mess)
    lines = made.table("sale_lines")
    assert lines["item_code"].n_unique() == 1 and lines["item_text"].n_unique() == 1
    assert made.answer("true_sale_lines")["variant_id"].to_list() == [OLD, NEW]
    assert OLD not in made.stock(), "the old shoe has no line in the product file any more"
    # Before the new shoe was listed, nothing had happened yet.
    before = make(tmp_path, shop, mess, name="before", as_of=day(90))
    assert before.answer("damage").is_empty() and OLD in before.stock()


def test_a_code_is_only_reused_when_the_old_shoe_is_gone(tmp_path: Path) -> None:
    shop = Shop()
    for size in (EIGHT, NINE):
        shop.counts(size, day(1, 0), 0)
    shop.sells(OLD, day(80))  # sold within two months, so nobody thinks that it is over
    shop.lists(NEW, day(100, 0))
    made = make(tmp_path, shop, replace(NO_MESS, reused_code=1.0))
    assert made.answer("damage").is_empty()


def test_a_refund_without_a_receipt_points_at_nothing(tmp_path: Path) -> None:
    shop = Shop()
    shop.takes_back(shop.sells(EIGHT, day(1)), EIGHT, day(5))
    made = make(tmp_path, shop, replace(NO_MESS, unlinked=1.0))
    row = made.table("refund_lines").row(0, named=True)
    assert row["receipt_no"] is None and row["line"] is None and row["tender"] == "gift card"
    assert made.answer("true_refund_lines")["receipt_no"].null_count() == 0, "the answers know"


def test_a_split_refund_is_two_rows_and_the_same_money(tmp_path: Path) -> None:
    shop = Shop()
    shop.takes_back(shop.sells(EIGHT, day(1)), EIGHT, day(5))
    made = make(tmp_path, shop, replace(NO_MESS, split_refund=1.0))
    rows = made.table("refund_lines")
    assert rows.height == 2 and rows["refund_no"].n_unique() == 1 and rows["tender"].n_unique() == 2
    assert rows["refund_cents"].sum() == 12000 and rows["refund_cents"].min() > 0
    assert made.stock()[EIGHT] == 10, "one pair came back and not two"


def test_an_edit_changes_the_past_without_a_mark(tmp_path: Path) -> None:
    shop = Shop()
    for number in range(60):
        shop.sells(EIGHT if number % 2 else NINE, day(20 + number))
    mess = replace(NO_MESS, edited=1.0)
    clean = make(tmp_path, shop, NO_MESS, name="clean").table("sale_lines")
    made = make(tmp_path, shop, mess)
    lines, damage = made.table("sale_lines"), made.answer("damage")
    assert set(damage["what"]) == {"day moved back", "price changed", "line deleted"}
    deleted = damage.filter(pl.col("what") == "line deleted").height
    assert lines.height == 60 - deleted
    both = lines.join(clean, on=["receipt_no", "line"], suffix="_was")
    assert (both["sold_at"] <= both["sold_at_was"]).all()
    assert (
        (both["sold_at"] != both["sold_at_was"]) | (both["paid_cents"] != both["paid_cents_was"])
    ).all()
    # 60 pairs left. The till put back the ones of the lines that it lost.
    assert sum(made.stock().values()) == 20 - 60 + deleted
    # Nothing is edited before the day on which somebody edits it.
    early = make(tmp_path, shop, mess, name="early", as_of=day(50))
    old, now = early.table("sale_lines"), lines
    same = old.join(now, on=["receipt_no", "line", "sold_at", "paid_cents"]).height
    assert same < old.height, "so two exports of one shop disagree about the same day"


def test_a_short_memory_loses_the_start(tmp_path: Path) -> None:
    shop = Shop()
    long_ago = shop.sells(EIGHT, day(1))
    shop.sells(EIGHT, day(170))
    shop.takes_back(long_ago, EIGHT, day(171))
    made = make(tmp_path, shop, replace(NO_MESS, keeps_months=3))
    assert made.table("sale_lines").height == 1
    assert made.table("refund_lines")["receipt_no"].to_list() == [None], "its sale is not there"
    assert made.stock()[EIGHT] == 9, "the stock of today does not mind"
    assert "history lost" in made.answer("damage")["kind"].to_list()


def test_a_new_till_begins_empty_and_a_gap_is_a_gap(tmp_path: Path) -> None:
    shop = Shop()
    for number in range(0, 100, 10):
        shop.sells(EIGHT, day(number))
    new_till = replace(NO_MESS, till_since_day=35)
    assert make(tmp_path, shop, new_till, name="new").table("sale_lines").height == 6
    gap = replace(NO_MESS, gap_from_day=15, gap_days=20)
    assert make(tmp_path, shop, gap, name="gap").table("sale_lines").height == 8


@pytest.mark.parametrize(("kept", "days"), [("none", 0), ("month ends", 5), ("180 days", 176)])
def test_how_much_stock_history_there_is(tmp_path: Path, kept: str, days: int) -> None:
    shop = Shop()
    shop.sells(EIGHT, day(40))
    mess = replace(NO_MESS, stock_history=kept)
    made = make(tmp_path, shop, mess, name=kept.replace(" ", ""))
    history = made.table("stock_history")
    assert history["day"].n_unique() == days
    if days:
        eight = history.join(made.answer("true_items"), on="item_code").filter(
            pl.col("variant_id") == EIGHT
        )
        by_day = dict(eight.select("day", "units").iter_rows())
        assert by_day[date(2026, 1, 31)] == 10 and by_day[date(2026, 2, 28)] == 9


def test_what_the_stock_number_means_changes_on_one_day(tmp_path: Path) -> None:
    shop = Shop()
    mess = replace(NO_MESS, held=1.0, means_on_hand_from_day=60, stock_history="180 days")
    made = make(tmp_path, shop, mess)
    history = made.table("stock_history").group_by("day").agg(pl.col("units").sum()).sort("day")
    units = history["units"].to_list()
    # One pair of each size is kept for somebody. It is not "available", and it is "on hand".
    assert set(units[:59]) == {18} and set(units[62:]) == {20}
    assert made.answer("damage").filter(pl.col("kind") == "stock means something else").height == 1


def test_a_sale_keyed_in_late_has_only_the_time_of_the_typing(tmp_path: Path) -> None:
    shop = Shop()
    shop.sells(EIGHT, day(1))
    shop.rows["sales"][0]["available_at"] = day(2, 0)
    made = make(tmp_path, shop, NO_MESS)
    assert made.table("sale_lines")["sold_at"].to_list() == [day(2, 0)]
    assert made.answer("true_sale_lines")["true_sold_at"].to_list() == [day(1)]


def test_no_sale_is_moved_to_before_the_first_day(tmp_path: Path) -> None:
    shop = Shop()
    for hours in range(1, 60):
        shop.sells(EIGHT, FIRST + timedelta(hours=hours / 10))
    lines = make(tmp_path, shop, replace(NO_MESS, edited=1.0)).table("sale_lines")
    assert lines["sold_at"].min() >= FIRST


def test_a_new_shoe_is_unknown_to_the_till_before_it_is_listed(tmp_path: Path) -> None:
    shop = Shop()
    shop.sells(EIGHT, day(1))
    ten = f"{SHOP}/s-1/tan/10"
    shop.lists(ten, day(50, 0))
    shop.sells(ten, day(51))
    mess = replace(NO_MESS, wrong_scan=1.0, stock_history="month ends")
    made = make(tmp_path, shop, mess)
    history = made.table("stock_history").join(made.answer("true_items"), on="item_code")
    assert history.filter(pl.col("variant_id") == ten)["day"].min() == date(2026, 2, 28)
    for seed in range(8):
        lines = make(tmp_path, shop, mess, name=f"s{seed}", seed=seed).answer("true_sale_lines")
        assert lines["rung_as"][0] == NINE, "nobody can scan what is not in the till yet"


def test_a_code_is_never_given_to_another_colour_of_the_same_shoe(tmp_path: Path) -> None:
    shop = Shop()
    shop.sells(OLD, day(2))
    shop.lists(f"{SHOP}/s-2/red/9", day(100, 0))
    made = make(tmp_path, shop, replace(NO_MESS, reused_code=1.0))
    assert made.answer("damage").is_empty()


def test_the_product_file_has_the_price_of_today(tmp_path: Path) -> None:
    clean = Shop().write(tmp_path / "clean")
    about = {"store_id": SHOP, "sequence": 99, "variant_id": EIGHT, "available_at": day(30, 0)}
    pl.DataFrame(
        [about | {"cost_cents": 5300, "list_price_cents": 12600}],
        schema_overrides={"available_at": pl.Datetime("us", "UTC")},
    ).write_parquet(clean / "observed" / "synthetic_observed_price_list_changes.parquet")
    messy_export(clean, tmp_path / "till", tmp_path / "true", seed=1, mess={SHOP: NO_MESS})
    items = Made(tmp_path / "till", tmp_path / "true").table("items")
    assert sorted(items["price_cents"].to_list()) == [12000, 12000, 12600]


def test_only_half_a_year_of_stock_and_of_counts_is_kept(tmp_path: Path) -> None:
    shop = Shop()
    for number in (5, 100, 290):
        shop.counts(EIGHT, day(number, 0), -1)
        shop.counts(NINE, day(number, 0), 0)
    late = day(300)
    mess = replace(NO_MESS, stock_history="180 days")
    made = make(tmp_path, shop, mess, as_of=late)
    assert made.table("stock_history")["day"].n_unique() == 180
    # A count that changed nothing leaves no line.
    assert made.table("stock_changes")["change"].to_list() == [-1]
    assert make(tmp_path, shop, NO_MESS, name="all", as_of=late).table("stock_changes").height == 3


def test_fields_of_the_product_file_can_be_empty(tmp_path: Path) -> None:
    items = make(tmp_path, Shop(), replace(NO_MESS, blank=1.0)).table("items")
    assert items["size"].null_count() == items["color"].null_count() == items.height


# --- What holds for all of it ---

ALL = Mess(
    misc=0.2, wrong_scan=0.2, shared_code=0.5, reused_code=0.5, unlinked=0.3, split_refund=0.3,
    edited=0.3, blank=0.3, held=0.2, keeps_months=5, till_since_day=None, gap_from_day=None,
    gap_days=0, stock_history="month ends", means_on_hand_from_day=70,
)  # fmt: skip


def busy_shop() -> Shop:
    shop = Shop()
    for number in range(1, 120):
        sale = shop.sells((EIGHT, NINE, OLD)[number % 3], day(number))
        if number % 7 == 0:
            shop.takes_back(sale, (EIGHT, NINE, OLD)[number % 3], day(number, 4))
        if number % 30 == 0:
            shop.counts(EIGHT, day(number, 5), -1)
    return shop


def test_the_same_seed_gives_the_same_files_and_another_gives_others(tmp_path: Path) -> None:
    one, again, other = (
        make(tmp_path, busy_shop(), ALL, name=name, seed=seed)
        for name, seed in (("one", 5), ("again", 5), ("other", 6))
    )
    names = [path.name for path in sorted((one.out / "till").iterdir())]
    assert all(
        pl.read_parquet(one.out / "till" / n).equals(pl.read_parquet(again.out / "till" / n))
        for n in names
    )
    assert not one.table("sale_lines").equals(other.table("sale_lines"))


def test_taking_one_kind_away_leaves_the_others_alone(tmp_path: Path) -> None:
    whole = make(tmp_path, busy_shop(), ALL, name="whole").answer("damage")
    for number, kind in enumerate(KINDS):
        rest = [other for other in KINDS if other != kind]
        made = make(tmp_path, busy_shop(), ALL, name=f"no-{number}", kinds=rest).answer("damage")
        assert kind not in made["kind"].to_list()
        if kind in ("misc line", "refund without sale"):
            continue  # a misc line is no wrong scan too, and a refund on a gift card is not split
        assert made.sort(made.columns).equals(
            whole.filter(pl.col("kind") != kind).sort(whole.columns)
        ), kind


def test_nothing_in_the_till_says_what_was_damaged(tmp_path: Path) -> None:
    made = make(tmp_path, busy_shop(), ALL, seed=271828)
    for path in (made.out / "till").iterdir():
        table = pl.read_parquet(path)
        text = table.write_csv()
        assert "obs-" not in text, "the number of a clean row"
        assert f"{SHOP}/" not in text, "the true name of an item"
        assert not {"event_id", "sequence", "variant_id", "available_at"} & set(table.columns)
    note = (made.out / "messy_export.json").read_text()
    assert "271828" not in note and str(made.answers) not in note
    assert json.loads(note)["made_from"] == code_for_seed(42)
    assert "generated" in note
    assert json.loads((made.answers / "answers.json").read_text())["seed"] == 271828


def test_the_answers_lead_back_to_every_line(tmp_path: Path) -> None:
    shop = busy_shop()
    made = make(tmp_path, shop, ALL)
    lines = made.table("sale_lines").join(
        made.answer("true_sale_lines"),
        on=["store_id", "receipt_no", "line"],
        how="left",
        validate="1:1",
    )
    assert lines["event_id"].null_count() == 0
    true = {row["event_id"]: row["variant_id"] for row in shop.rows["sales"]}
    assert all(
        true[name] == variant
        for name, variant in lines.select("event_id", "variant_id").iter_rows()
    )


def test_folders_that_would_give_it_away_are_refused(tmp_path: Path) -> None:
    clean = Shop().write(tmp_path / "clean")
    good = {"seed": 1, "mess": {SHOP: NO_MESS}}
    for out, answers in (
        (tmp_path / "till", tmp_path / "till" / "answers"),
        (tmp_path / "answers" / "till", tmp_path / "answers"),
        (clean / "till", tmp_path / "answers"),
        (tmp_path / "same", tmp_path / "same"),
        (clean, tmp_path / "answers"),
    ):
        with pytest.raises(ValueError):
            messy_export(clean, out, answers, **good)
    with pytest.raises(ValueError, match="export"):
        messy_export(tmp_path / "nothing", tmp_path / "x", tmp_path / "y", **good)
    with pytest.raises(ValueError, match="kind"):
        messy_export(clean, tmp_path / "x", tmp_path / "y", seed=1, kinds=["spelling"])
    assert not (tmp_path / "x").exists() and not (tmp_path / "y").exists()


# --- How messy a shop is ---


def test_every_shop_draws_its_own_mess_within_the_ranges() -> None:
    shops = [draw_mess(3, f"store-{n}") for n in range(3000)]
    assert shops[:5] == [draw_mess(3, f"store-{n}") for n in range(5)]
    for name, (low, middle, high) in RATES.items():
        drawn = [getattr(shop, name) for shop in shops]
        assert low <= min(drawn) and max(drawn) <= high, name
        assert len(set(drawn)) > 1000, name
        # Half of the way from the least to the middle has some, and so has the upper half.
        assert any(x < (low + middle) / 2 for x in drawn) and any(
            x > (middle + high) / 2 for x in drawn
        )
    assert {shop.stock_history for shop in shops} == {"none", "month ends", "180 days"}
    for name in ("till_since_day", "gap_from_day", "means_on_hand_from_day"):
        has = sum(getattr(shop, name) is not None for shop in shops) / len(shops)
        assert 0.05 < has < 0.6, name


@pytest.mark.parametrize(
    "wrong",
    [
        {"misc": 1.2},
        {"unlinked": -0.1},
        {"keeps_months": 0},
        {"stock_history": "weekly"},
        {"gap_days": -1},
    ],
)
def test_an_impossible_mess_is_refused(wrong: Mapping[str, object]) -> None:
    with pytest.raises(ValueError):
        replace(NO_MESS, **wrong)


def test_every_rate_has_a_field() -> None:
    assert set(RATES) <= {field.name for field in fields(Mess)}


def test_the_command(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    clean = busy_shop().write(tmp_path / "clean")
    given = [
        "--export",
        str(clean),
        "--out",
        str(tmp_path / "till"),
        "--answers",
        str(tmp_path / "a"),
    ]
    assert main([*given, "--seed", "7", "--without", "wrong scan", "--without", "misc line"]) == 0
    said = capsys.readouterr().out
    assert "sale_lines" in said and "Never give a model" in said
    kinds = pl.read_parquet(tmp_path / "a" / "synthetic_hidden_messy_damage.parquet")["kind"]
    assert not {"wrong scan", "misc line"} & set(kinds)
    with pytest.raises(SystemExit):
        main([*given, "--seed", "7"])  # the folders are there already
