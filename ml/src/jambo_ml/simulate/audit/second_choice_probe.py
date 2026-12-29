"""Repeat the till audit with paired controls and one group of extra columns at a time."""

import argparse
import json
from collections.abc import Iterator, Mapping, Sequence
from math import isfinite
from pathlib import Path
from typing import Final

import polars as pl

from jambo_ml.simulate.audit import fitted
from jambo_ml.simulate.audit.tables import Export, Truth
from jambo_ml.simulate.weekly import observed_table

GROUPS: Final = {
    "all": fitted.TILL_DOORS,
    "sequence": ("sequence",),
    "clock": ("second", "milli", "micro"),
    "late": ("keyed_in_late",),
    "return": ("comes_back",),
}


class _StoreExport(Export):
    """Read one store per pass. Wide shops have millions of daily stock rows."""

    def __init__(self, folder: Path, store_id: str) -> None:
        self.store_id = store_id
        super().__init__(folder)

    def _read(self, name: str) -> pl.DataFrame:
        return (
            observed_table(self.folder, name).filter(pl.col("store_id") == self.store_id).collect()
        )


def evidence(export: Export) -> pl.DataFrame:
    """Compute visible features before joining any labels. No cross-store rolling windows."""
    parts = []
    for store_id in sorted(export.table("stores")["store_id"].unique()):
        store = _StoreExport(export.folder, store_id)
        part = fitted.sales_at_the_till(store).select(
            "store_id", "event_id", "variant_id", *fitted.TILL_HONEST, *fitted.TILL_DOORS
        )
        if part.height != store.table("sales").height:
            raise ValueError("sale count changed while building evidence")
        parts.append(part)
        store.table.cache_clear()
    if not parts:
        raise ValueError("no stores")
    return pl.concat(parts)


def labelled(rows: pl.DataFrame, truth: Truth) -> pl.DataFrame:
    asked = (
        truth.table("outcomes")
        .filter(pl.col("sale_event_id").is_not_null())
        .select("store_id", "first_choice", event_id="sale_event_id", fulfilled="fulfilled_variant")
    )
    joined = rows.join(asked, on=["store_id", "event_id"], validate="1:1", maintain_order="left")
    # A pair that was rung up as another one: its row names what nobody bought.
    another = joined.filter(pl.col("fulfilled").ne_missing(pl.col("variant_id")))
    wrong = truth.rung_up_wrong().rename({"observed_event_id": "event_id"})
    keys = ["store_id", "event_id"]
    if (
        joined.height != rows.height
        or asked.height != rows.height
        or not another.select(keys).sort(keys).equals(wrong.sort(keys))
    ):
        raise ValueError("export and answer key disagree")
    return joined.with_columns(
        answer=(pl.col("first_choice") != pl.col("fulfilled")).cast(pl.Int64)
    ).drop("first_choice", "fulfilled")


def samples(rows: pl.DataFrame, repeats: int, size: int = 60_000) -> Iterator[pl.DataFrame]:
    if min(repeats, size) < 1:
        raise ValueError("positive repeat and sample counts required")
    for i in range(repeats):
        yield rows.sample(size, seed=i) if rows.height > size else rows


def permute(rows: pl.DataFrame, columns: Sequence[str], seed: int) -> pl.DataFrame:
    return rows.with_columns(pl.struct(columns).shuffle(seed=seed).over("store_id").struct.unnest())


def within_day(
    rows: pl.DataFrame, seed: int, columns: Sequence[str] = ("sequence",)
) -> pl.DataFrame:
    """Move intact bundles of fields across sampled sales from the same store and day."""
    return rows.with_columns(
        pl.struct(columns).shuffle(seed=seed).over("store_id", "day_number").struct.unnest()
    )


def comparisons(
    rows: pl.DataFrame, seed: int, *, groups: Mapping[str, Sequence[str]] = GROUPS
) -> dict[str, float]:
    """Match the existing probe's four held-out store folds. Never skip an invalid pair."""
    if rows["store_id"].n_unique() < 2 or rows["answer"].n_unique() < 2:
        raise ValueError("need multiple stores and both answers")
    honest = fitted._fit(rows, fitted.TILL_HONEST)
    if not isfinite(honest):
        raise ValueError("no usable held-out folds")
    report = {"honest_auc": honest}
    for name, extra in groups.items():
        cols = [*fitted.TILL_HONEST, *extra]
        real = fitted._fit(rows, cols)
        control = fitted._fit(permute(rows, extra, seed), cols)
        if not (isfinite(real) and isfinite(control)):
            raise ValueError("no usable held-out folds")
        report[name + "_auc"] = real
        report[name + "_control"] = control
        report[name] = real - control
        if name in ("sequence", "all") and "sequence" in extra:
            local = within_day(rows, seed, extra)
            control_day = fitted._fit(local, cols)
            if not isfinite(control_day):
                raise ValueError("no usable held-out folds")
            report[name + "_day_control"] = control_day
            report[name + "_day"] = real - control_day
            if name == "sequence":
                report["fraction_moved"] = float((local["sequence"] != rows["sequence"]).mean())
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", required=True, type=Path)
    parser.add_argument("--run", required=True, type=Path)
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    rows = labelled(evidence(Export(args.export)), Truth(args.run))
    for i, draw in enumerate(samples(rows, args.repeats)):
        print(
            json.dumps(
                dict(
                    sample=i, rows=draw.height, yes=draw["answer"].sum(), **comparisons(draw, i + 1)
                )
            ),
            flush=True,
        )


if __name__ == "__main__":
    main()
