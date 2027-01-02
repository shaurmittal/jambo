"""How many shops a test needs before a win can be trusted. From ml/, no model in it:

    PYTHONPATH=src python -m arithmetic.enough RUN [RUN ...]

It takes the gains that one plain rule really has over another, shop by shop, and asks how much the
middle shop's gain moves when only so many shops are looked at.
"""

import sys
from itertools import permutations
from random import Random
from statistics import median

from arithmetic.bench import HORIZONS, ROOT, RULES, miss, run_bench

SHOPS = (15, 30, 60, 120, 240)


def wobble(gains: list[float], shops: int, draws: int = 1000) -> float:
    """Half the width that holds the middle shop's gain in 90 of 100 draws of so many shops."""
    dice = Random(1)
    got = sorted(median(dice.choices(gains, k=shops)) for _ in range(draws))
    return (got[int(0.95 * draws) - 1] - got[int(0.05 * draws)]) / 2


def main(names: list[str]) -> None:
    rows = run_bench([ROOT / n for n in names])
    print("| Weeks | Compared | " + " | ".join(f"{n} shops" for n in SHOPS) + " |")
    for ahead in HORIZONS:
        by_shop = {}
        for (name, shop, days), part in rows.group_by("method", "shop", "ahead"):
            if days == ahead and part["wanted"].sum():
                by_shop.setdefault(name, {})[shop] = miss(part)
        for a, b in permutations([r for r in RULES if r != "nothing"], 2):
            if a < b:
                gains = [100 * (1 - by_shop[a][s] / by_shop[b][s]) for s in by_shop[a]]
                found = " | ".join(f"{wobble(gains, n):.1f}" for n in SHOPS)
                print(f"| {ahead // 7} | {a} / {b} | {found} |")


if __name__ == "__main__":
    main(sys.argv[1:])
