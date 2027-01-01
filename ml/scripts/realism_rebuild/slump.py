"""The same shops with the economy and without, in years that are bad.

    PYTHONPATH=src python scripts/realism_rebuild/slump.py 803,880 5

The first number is the economies (seeds), the second how many shops to run side by side.
"""

import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from statistics import median

from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.audit.paired import one_shop

SHOPS = 10


def main() -> None:
    seeds = [int(seed) for seed in sys.argv[1].split(",")]
    jobs = [
        (seed, index, 365, replace(REBUILT, economy=on))
        for on in (False, True)
        for seed in seeds
        for index in range(SHOPS)
    ]
    with ProcessPoolExecutor(int(sys.argv[2])) as pool:
        rows = list(pool.map(one_shop, jobs))
    half = len(rows) // 2
    pairs = list(zip(rows[:half], rows[half:], strict=True))
    for key in ("visits", "asked", "units", "sales", "cash"):
        middle = 100 * (median(now[key] / max(1, was[key]) for was, now in pairs) - 1)
        whole = 100 * (sum(now[key] for _, now in pairs) / sum(was[key] for was, _ in pairs) - 1)
        print(f"{key}: middle {middle:+.1f}%, all together {whole:+.1f}%")
    points = [100 * (now["earned_26w"] - was["earned_26w"]) / was["sales"] for was, now in pairs]
    print(f"earned, 26 weeks: {median(points):+.1f} points, less in {sum(p < 0 for p in points)}")
    closed = [sum(row[n]["closed"] for row in pairs) for n in (0, 1)]
    print(f"closed: {closed[0]} without, {closed[1]} with, of {half}")


if __name__ == "__main__":
    main()
