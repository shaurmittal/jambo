"""Count the paired stores from raw tables. Run from ml with Python 3.13."""

import json
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from pathlib import Path
from statistics import median

import polars as pl

ROOT = Path("data/recheck")
SEEDS = (42, 7, 11, 23)
START = date(2026, 1, 5)
EARLY = date(2026, 3, 30)
END = date(2027, 1, 4)
FLAGS = """
store_product_rules store_traffic_rules store_operation_rules store_range
low_traffic_floor cash_for_range flexible_launch partial_refills sold_is_established
cartons supplier_bills price_replay flat_weekends_27 collections catalog_habits
demand_habits drawn_spells owner_habits supplier_habits store_calendar season_view
first_buys_by_sales shop_sizes many_suppliers range_drops style_markdowns record_habits
fixed_costs lost_shoppers supplier_credit lasting_loss other_costs level_shelves
late_patience shopper_types
""".split()


@dataclass(frozen=True)
class Count:
    missed: int
    requested: int
    deferred: int
    evenings: int
    closed: bool
    sold: int
    early: int
    final: int

    @property
    def rate(self) -> Fraction:
        return Fraction(self.missed, self.requested or 1)

    @property
    def broken(self) -> bool:
        return self.rate > Fraction(1, 2) or (
            self.rate > Fraction(3, 10)
            and self.evenings > 0
            and 10 * self.deferred >= 9 * self.evenings
        )

    @property
    def growth(self) -> Fraction | None:
        if self.closed or not self.early:
            return None
        return Fraction(self.final, self.early)


def check_run(seed: int, arm: str) -> Path:
    paths = list((ROOT / f"{seed}-{arm}").glob("*/manifest.json"))
    if len(paths) != 1:
        raise ValueError(f"{seed}-{arm}: expected one finished run")
    manifest = json.loads(paths[0].read_text())
    stores = manifest["scenario"]["stores"]
    if manifest["seed"] != seed or len({s["store_id"] for s in stores}) != 32:
        raise ValueError("Wrong seed or store count")
    for store in stores:
        options = store["source"]["options"]
        if any(options.get(k) is not True for k in FLAGS):
            raise ValueError(f"Missing setting in {store['store_id']}")
        if options.get("careful_refills", False) != (arm == "with"):
            raise ValueError("Wrong refill rule")
        if store["first_day"] != START.isoformat() or store["days"] != 365:
            raise ValueError("Wrong run period")
    return paths[0].parent


def read_run(folder: Path) -> dict[str, Count]:
    def scan(layer: str, name: str) -> pl.LazyFrame:
        return pl.scan_parquet(folder / layer / f"synthetic_{layer}_{name}.parquet")

    def seen(name: str) -> pl.LazyFrame:
        return scan("observed", name)

    sid = "store_id"
    stores = seen("stores").select(sid).unique()
    calendar = seen("store_days").group_by(sid).agg(last=pl.col("day").max())
    fulfilled = pl.col("fulfilled_variant")
    outcomes = (
        scan("hidden", "outcomes")
        .group_by(sid)
        .agg(
            total=pl.len(),
            missed=(
                fulfilled.is_null() | (fulfilled == "") | (fulfilled != pl.col("first_choice"))
            ).sum(),
        )
    )
    home = (
        scan("hidden", "stayed_home").group_by(sid).agg(home=pl.col("requests").sum())
        if (folder / "hidden/synthetic_hidden_stayed_home.parquet").exists()
        else stores.with_columns(home=pl.lit(0))
    )
    orders = seen("purchase_orders").select(sid, "day", later=pl.lit(False))
    delayed = scan("hidden", "deferred_orders").select(sid, "day", later=pl.lit(True))
    evenings = (
        pl.concat([orders, delayed])
        .group_by(sid, "day")
        .agg(pl.col("later").any())
        .group_by(sid)
        .agg(evenings=pl.len(), deferred=pl.col("later").sum())
    )
    sales = seen("sales").group_by(sid).agg(sold=pl.col("units").cast(pl.Int64).sum())
    day = pl.col("day")
    units = pl.col("recorded_units").cast(pl.Int64).clip(lower_bound=0)
    stock = (
        seen("snapshots")
        .filter(day.is_in([EARLY, END]))
        .group_by(sid)
        .agg(early=units.filter(day == EARLY).sum(), final=units.filter(day == END).sum())
    )
    for t in (calendar, outcomes, home, evenings, sales, stock):
        stores = stores.join(t, on=sid, how="left", validate="1:1")
    result = {}
    for row in stores.collect().to_dicts():
        last = row.pop("last")
        key = row.pop(sid)
        n = {k: v or 0 for k, v in row.items()}
        result[key] = Count(
            n["missed"] + n["home"],
            n["total"] + n["home"],
            n["deferred"],
            n["evenings"],
            last is None or last < END,
            n["sold"],
            n["early"],
            n["final"],
        )
    return result


def summary(rows: list[Count]) -> dict:
    growth = [r.growth for r in rows if r.growth is not None]
    return dict(
        stores=len(rows),
        median_miss=float(median(r.rate for r in rows)),
        over_30=sum(r.rate > Fraction(3, 10) for r in rows),
        broken=sum(r.broken for r in rows),
        closed=sum(r.closed for r in rows),
        sold=sum(r.sold for r in rows),
        growth_n=len(growth),
        median_growth=float(median(growth)) if growth else None,
        no_requests=sum(not r.requested for r in rows),
        no_evenings=sum(not r.evenings for r in rows),
        zero_base_open=sum(not r.closed and not r.early for r in rows),
    )


def compare(before: dict, after: dict) -> dict:
    if before.keys() != after.keys() or not before:
        raise ValueError("Cannot pair stores")
    diff = [after[k].rate - before[k].rate for k in before]
    return dict(
        without=summary(list(before.values())),
        with_rule=summary(list(after.values())),
        more=sum(x > 0 for x in diff),
        fewer=sum(x < 0 for x in diff),
        same=diff.count(0),
    )


def main() -> None:
    off, on = {}, {}
    for seed in SEEDS:
        a, b = (read_run(check_run(seed, arm)) for arm in ("without", "with"))
        if len(a) != 32 or len(b) != 32:
            raise ValueError("Incomplete store roster")
        print(seed, json.dumps(compare(a, b)), flush=True)
        off.update({(seed, k): v for k, v in a.items()})
        on.update({(seed, k): v for k, v in b.items()})
    print("All", json.dumps(compare(off, on)))


if __name__ == "__main__":
    main()
