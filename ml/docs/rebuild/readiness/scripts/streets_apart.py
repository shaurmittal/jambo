# ruff: noqa: ANN201, E501
"""Sales of older shops from year to year with each one's own street divided out. FOUR-YEARS.md.

PYTHONPATH=src python streets_apart.py ROWS.jsonl
Each row: [seed, store_id, closing day or null, [sales of four years], [[visits, wishes] of four years]].
The last are who would come and who would want something by the rules alone (the_street in last_gate_run.py).
"""

import json
import sys
from math import exp, log
from statistics import mean, median, stdev

from jambo_ml.simulate.assembly import _way_to_keep_up

WHAT = {
    "sales": lambda r, y: r[3][y],
    "street": lambda r, y: r[4][y][0],
    "wishes for each visitor, by the rules": lambda r, y: r[4][y][1] / r[4][y][0],
    "sales, street divided out": lambda r, y: r[3][y] / r[4][y][0],
}

if __name__ == "__main__":
    with open(sys.argv[1]) as lines:
        rows = [json.loads(x) for x in lines]
    for low in (True, False):
        part = [r for r in rows if (_way_to_keep_up(r[0], r[1]).replaces < 0.7) is low]
        lived = [r for r in part if r[2] is None]
        print("lets the range run down" if low else "keeps up", len(lived), "open of", len(part))
        for a, b in ((0, 1), (1, 2), (2, 3), (1, 3)):
            for name, of in WHAT.items():
                v = [log(of(r, b) / of(r, a)) for r in lived]
                h = 1.645 * stdev(v) / len(v) ** 0.5
                print(
                    f"  year {b + 1} of {a + 1} {name:<38} middle {exp(median(v)):.2f} mean {exp(mean(v)):.2f} ({exp(mean(v) - h):.2f} to {exp(mean(v) + h):.2f}) fell {sum(x < 0 for x in v)}"
                )
