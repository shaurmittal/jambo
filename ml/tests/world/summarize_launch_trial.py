"""Pair complete first-buy experiments by seed and store. Keep currencies separate."""

import argparse
import csv
from collections.abc import Iterable
from pathlib import Path

from launch_carton_trial import MODES, SCREEN

Key = tuple[int, int]
Row = dict[str, str]


def pair(rows: Iterable[Row], stores: int, days: int) -> dict[Key, dict[str, Row]]:
    groups: dict[Key, dict[str, Row]] = {}
    for row in rows:
        key = int(row["seed"]), int(row["index"])
        mode = row["mode"]
        group = groups.setdefault(key, {})
        if mode in group or mode not in MODES or int(row["days"]) != days:
            raise ValueError(f"duplicate, unknown or mismatched case {key} {mode}")
        if row["currency"] not in ("USD", "CAD") or not (
            0
            <= int(row["walks"])
            <= int(row["misses"])
            <= int(row["requests"])
            <= int(row["visits"])
        ):
            raise ValueError(f"invalid case {key} {mode}")
        group[mode] = row
    if not groups or stores < 1 or days < 1:
        raise ValueError("no cases or invalid dimensions")
    for seed in {s for s, _ in groups}:
        if {i for s, i in groups if s == seed} != set(range(stores)):
            raise ValueError(f"incomplete store panel for {seed}")
    for key, group in groups.items():
        if (
            set(group) != set(MODES)
            or len({(r["currency"], r["visits"]) for r in group.values()}) != 1
        ):
            raise ValueError(f"unmatched cases for {key}")
    return groups


def report(groups: dict[Key, dict[str, Row]]) -> None:
    for mode in MODES:
        pairs = [(g["reference"], g[mode]) for g in groups.values()]
        print(mode)
        if mode == "reference" and all(k in pairs[0][1] for k in SCREEN):
            for name in SCREEN:
                print(name, sum(int(r[name]) for _, r in pairs))
        for field in ("existing", "added", "requests", "misses", "walks", "post_start_empty"):
            print(field, sum(int(r[field]) for _, r in pairs))
        print("stores with a new carton", sum(int(r["added"]) > 0 for _, r in pairs))
        print("negative minimum cash", sum(int(r["min_cash"]) < 0 for _, r in pairs))
        for field in ("misses", "walks"):
            differences = [
                int(r[field]) * int(b["requests"]) - int(b[field]) * int(r["requests"])
                for b, r in pairs
                if int(r["requests"]) and int(b["requests"])
            ]
            print(
                field,
                "rate lower",
                sum(n < 0 for n in differences),
                "higher",
                sum(n > 0 for n in differences),
                "same",
                differences.count(0),
            )
        for currency in ("USD", "CAD"):
            local = [(b, r) for b, r in pairs if r["currency"] == currency]
            print(currency, len(local), "stores. Changes from reference in cents")
            for field in ("extra_cents", "net_sales_cents", "ordered_cents"):
                print(field, sum(int(r[field]) - int(b[field]) for b, r in local))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    parser.add_argument("--stores", type=int, default=32)
    parser.add_argument("--days", type=int, default=365)
    args = parser.parse_args()
    rows = []
    for path in args.files:
        with path.open(newline="", encoding="utf-8") as stream:
            rows.extend(csv.DictReader(stream))
    report(pair(rows, args.stores, args.days))


if __name__ == "__main__":
    main()
