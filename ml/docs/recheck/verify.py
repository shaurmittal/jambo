"""Separate row-by-row tally. Compare every input to the scores, before rounding."""

import sys
from collections import Counter, defaultdict
from collections.abc import Iterator
from datetime import date
from pathlib import Path

from pyarrow.parquet import ParquetFile
from recount import SEEDS, Count, check_run, read_run


def tally(folder: Path) -> dict[str, Count]:
    def rows(table: str, cols: str) -> Iterator[tuple]:
        files = list(folder.glob(f"*/synthetic_*_{table}.parquet"))
        if not files and table == "stayed_home":
            return
        [path] = files
        for batch in ParquetFile(path).iter_batches(65536, columns=["store_id", *cols.split()]):
            yield from zip(*(col.to_pylist() for col in batch.columns), strict=True)

    days = defaultdict(set)
    put_off = defaultdict(set)
    total = Counter()
    right = Counter()
    sales = Counter()
    early = Counter()
    late = Counter()
    last = {}
    for sid, day in rows("store_days", "day"):
        last[sid] = max(day, last.get(sid, day))
    for sid, wanted, got in rows("outcomes", "first_choice fulfilled_variant"):
        total[sid] += 1
        if got and got == wanted:
            right[sid] += 1
    for sid, n in rows("stayed_home", "requests"):
        total[sid] += n
    for sid, day in rows("purchase_orders", "day"):
        days[sid].add(day)
    for sid, day in rows("deferred_orders", "day"):
        put_off[sid].add(day)
    for sid, n in rows("sales", "units"):
        sales[sid] += n
    for sid, day, n in rows("snapshots", "day recorded_units"):
        if n > 0:
            if day == date(2026, 3, 30):
                early[sid] += n
            elif day == date(2027, 1, 4):
                late[sid] += n
    return {
        s: Count(
            total[s] - right[s],
            total[s],
            len(put_off[s]),
            len(days[s] | put_off[s]),
            last.get(s, date.min) < date(2027, 1, 4),
            sales[s],
            early[s],
            late[s],
        )
        for (s,) in rows("stores", "")
    }


if __name__ == "__main__":
    for seed in SEEDS:
        for arm in ("without", "with"):
            if sys.argv[1:] and f"{seed}-{arm}" not in sys.argv[1:]:
                continue
            folder = check_run(seed, arm)
            a, b = read_run(folder), tally(folder)
            if a != b or len(b) != 32:
                wrong = [k for k in a.keys() | b.keys() if a.get(k) != b.get(k)]
                raise ValueError(f"Disagreement for {seed}-{arm}: {wrong}")
            print(seed, arm, len(b), "stores agree", flush=True)
