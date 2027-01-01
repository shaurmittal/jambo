# ruff: noqa: ANN001, ANN201, ANN202, B023, B905, E501
"""The tables of the report, from data/audit/paired. From ml/: python .../table.py [base plan]"""

import json
import os
import sys
from pathlib import Path
from statistics import mean, median

FOLDER = Path("data/audit/paired")
SEEDS = tuple(int(s) for s in os.environ.get("SEEDS", "313 577 911").split())


def rows(plan, seed):
    path = FOLDER / f"chk-{plan}-{seed}.jsonl"
    if not path.exists():
        return {}
    return {r["index"]: r for r in map(json.loads, path.read_text().splitlines())}


def of_sales(r, cents):
    return 100 * cents / max(1, r["sales"] - r["refunds"])


# The joined version values what is left at what it fetches after 26 weeks.
WEAKER = "earned_26w" if os.environ.get("JOINED") else "earned_if_dead_is_worth_less"
base = sys.argv[1] if len(sys.argv) > 1 else "none"
plans = sorted({p.stem[4:].rsplit("-", 1)[0] for p in FOLDER.glob("chk-*.jsonl")} - {base})
print(
    f"against '{base}'. better: shops that earn more. earned: middle change, points of the base's sales"
)
print(
    "plan | shops | better | by seed | earned | earned, dead stock at 30% | margin % | units % | asked % | closed"
)
for plan in plans:
    pairs = {
        s: [(a, b) for i, b in rows(plan, s).items() if (a := rows(base, s).get(i))] for s in SEEDS
    }
    every = [pair for seed in SEEDS for pair in pairs[seed]]
    if not every:
        continue

    def won(pair):
        return pair[1]["earned"] > pair[0]["earned"]

    def points(what):
        return median(of_sales(a, b[what] - a[what]) for a, b in every)

    def percent(what):
        return median(100 * (b[what] / a[what] - 1) for a, b in every if a[what] > 0)

    seeds = " ".join(f"{sum(map(won, pairs[s]))}/{len(pairs[s])}" for s in SEEDS)
    print(
        f"{plan} | {len(every)} | {sum(map(won, every))} | {seeds} | {points('earned'):+.1f} | "
        f"{points(WEAKER):+.1f} | {percent('margin'):+.0f} | "
        f"{percent('units'):+.0f} | {percent('asked'):+.0f} | "
        f"{sum(a['closed'] for a, _ in every)}->{sum(b['closed'] for _, b in every)}"
    )

shops = [r for s in SEEDS for r in rows(base, s).values()]
print(f"\n'{base}' itself: {len(shops)} shops, {sum(r['closed'] for r in shops)} closed")
for what in ("rent", "wages", "keeping", "outside", "unpacking", "freight", "margin", "earned"):
    found = sorted(of_sales(r, r[what]) for r in shops if what in r)
    if found:
        n = len(found)
        low, high = found[n // 10], found[-1 - n // 10]
        print(
            f"  {what}, of 100 of sales: middle {median(found):.1f}, 8 of 10 {low:.1f} to {high:.1f}"
        )
came = [r["asked"] + r["walked_out"] + r["not_found"] for r in shops]
for what in ("walked_out", "not_found", "missed"):
    found = [100 * r[what] / max(1, c) for r, c in zip(shops, came, strict=True)]
    print(
        f"  {what}, of 100 who wanted something: middle {median(found):.1f}, "
        f"average {mean(found):.1f}, most {max(found):.1f}"
    )
