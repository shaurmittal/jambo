"""Rebuild the pack counts from rows, without joining sales to all orders."""

import json
from collections import Counter
from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path

from pack_frequency import measure
from pyarrow.parquet import ParquetFile
from recount import SEEDS, START, check_run


def independent(folder: Path) -> tuple[Counter, int, int]:
    def read(name: str, fields: str) -> Iterator[tuple]:
        file = ParquetFile(folder / "observed" / f"synthetic_observed_{name}.parquet")
        for batch in file.iter_batches(columns=["store_id", *fields.split()]):
            yield from zip(*(c.to_pylist() for c in batch.columns), strict=True)

    owners = {}
    for shop in json.loads((folder / "manifest.json").read_text())["scenario"]["stores"]:
        details = shop["source"]["resolved"]
        if details["careful_refills"] is not None:
            days = details["careful_refills"]["proof_days"]
            owners[shop["store_id"]] = (START + timedelta(days=days - 1), details["supplier_terms"])

    times = {(s, d): t for s, d, t in read("store_days", "day closes_at")}
    catalog = {
        (s, v): (style, color, launch)
        for s, v, style, color, launch in read("catalog", "variant_id style_id color launch_day")
    }
    first = {}
    nlines = Counter()
    for s, v, d, n, supplier in read("purchase_orders", "variant_id day units supplier_id"):
        if s not in owners or d >= owners[s][0]:
            continue
        style, color, launch = catalog[s, v]
        group = (s, d, style, color)
        nlines[group] += 1
        if launch <= START and ((s, v) not in first or first[s, v][0] > d):
            first[s, v] = d, group, owners[s][1][supplier]["pack"], n
    sales = Counter()
    for s, v, t, n in read("sales", "variant_id available_at units"):
        if (s, v) in first and t < times[s, first[s, v][0]]:
            sales[s, v] += n

    matched = Counter()
    stores = set()
    for key, (_, group, pack, units) in first.items():
        if sales[key] == 1 and nlines[group] == 1:
            matched[pack, units] += 1
            stores.add(key[0])
    return matched, len(stores), len(owners)


if __name__ == "__main__":
    for seed in SEEDS:
        folder = check_run(seed, "with")
        result, stores, owners = independent(folder)
        if measure(folder) != result:
            raise ValueError(f"Counts disagree for {seed}")
        print(
            seed,
            owners,
            stores,
            sum(result.values()),
            sum(c for (_, n), c in result.items() if n > 1),
            sum(c for (_, n), c in result.items() if n >= 6),
            flush=True,
        )
