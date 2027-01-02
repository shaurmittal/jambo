# ruff: noqa: ANN001, ANN201, E501, PLR2004
"""Judge the last gate by the lines of LAST-GATE.md, which were written before any place was run.

python last_gate_read.py RESULTS.jsonl      the lines that last_gate_run.py wrote, put together
python last_gate_read.py --strength         how often each line comes out right, on made-up shops
"""

import json
import random
import sys
from collections import Counter
from functools import lru_cache
from math import comb, exp, log, sqrt
from statistics import mean, median, stdev

Z = 1.645  # 90 of 100
YEAR = 364
# Of 100 a year. The founders' goals of 2 January 2027.
GOALS = {
    "new openings, first year": (0.15, 0.20),
    "new openings, years two to four": (0.10, 0.12),
    "older shops, all reasons": (0.04, 0.08),
    "older shops, out of money": (0.03, 0.06),
}
LEVEL, AT_MOST = 0.02, 0.04
# Of the logs of one year, between shops: measured in FOUR-YEARS.md. Only --strength uses it.
SPREAD = {"sales": 0.13, "street": 0.11}


@lru_cache(None)
def between(closed, of):
    """Wilson's range."""
    p = closed / of
    d, c, h = 1 + Z * Z / of, p + Z * Z / 2 / of, Z * sqrt(p * (1 - p) / of + Z * Z / 4 / of / of)
    return (c - h) / d, (c + h) / d


def closing_verdict(closed, of, low, high):
    if not of:
        return "cannot say"
    a, b = between(closed, of)
    if b < low or a > high:
        return "FAILS"
    if low <= closed / of <= high and a >= low / 2 and b <= high * 1.5:
        return "holds"
    return "cannot say"


def level_verdict(steps):
    """steps: log of sales a year, for each shop that was open all through years two to four."""
    if len(steps) < 10:
        return "cannot say", None
    m, h = mean(steps), Z * stdev(steps) / sqrt(len(steps))
    falls = sum(x < 0 for x in steps)
    a, b = exp(m - h), exp(m + h)
    # Nearly all shops going one way is a ratchet, however small it is.
    one_way = max(falls, len(steps) - falls) * 3 > len(steps) * 2
    if b < 1 - LEVEL or a > 1 + LEVEL or one_way:
        word = "FAILS"
    elif abs(exp(m) - 1) <= LEVEL and a >= 1 - AT_MOST and b <= 1 + AT_MOST:
        word = "holds"
    else:
        word = "cannot say"
    return word, (exp(m), a, b, falls, len(steps))


def closings(rows, first, last, *, money=False):
    """Closed, of shops open at the start of each year. Who retires counts as open that year."""
    closed = of = 0
    for y in range(first, last):
        for r in rows:
            if r["shut"] is not None and r["shut"] < y * YEAR:
                continue
            of += 1
            gone = r["shut"] is not None and r["shut"] < (y + 1) * YEAR
            closed += gone and not (money and r["owner_left"])
    return closed, of


def street(r, a, b, what="visits"):
    """What the street of one shop did from year a to year b, a year, whatever the shop did."""
    return log(r["street"][str(b)][what] / r["street"][str(a)][what]) / (b - a)


def step(r, what, a, b, *, even=True):
    """What one shop did from year a to year b, a year, its own street divided out."""
    x, y = r["years"][str(a)], r["years"][str(b)]
    return log(y[what] / x[what]) / (b - a) - (street(r, a, b) if even else 0)


def judge(rows):
    new, old = [r for r in rows if r["new"]], [r for r in rows if not r["new"]]
    towns = Counter((r["seed"], r["new"]) for r in rows)
    print(
        f"{len(old)} older shops, {len(new)} new openings, most of one kind from one town: {max(towns.values())}"
    )
    print("settings", {" ".join(r["settings"]) for r in rows}, "\n")
    verdicts = []
    for name, part, first, last, money in (
        ("new openings, first year", new, 0, 1, False),
        ("new openings, years two to four", new, 1, 4, False),
        ("older shops, all reasons", old, 0, 4, False),
        ("older shops, out of money", old, 0, 4, True),
    ):
        k, n = closings(part, first, last, money=money)
        low, high = GOALS[name]
        if not n:
            print(f"cannot say {name}: none")
            verdicts.append("cannot say")
            continue
        verdicts.append(closing_verdict(k, n, low, high))
        seen = "{:.0f} of 100 ({:.0f} to {:.0f})".format(
            100 * k / n, *(100 * x for x in between(k, n))
        )
        print(
            f"{closing_verdict(k, n, low, high):<11}{name}: {k} of {n}, {seen}; goal {100 * low:.0f} to {100 * high:.0f}"
        )
        each = [closings(part, y, y + 1, money=money) for y in range(first, last)]
        print("           year by year", ", ".join(f"{a} of {b}" for a, b in each))
    lived = [r for r in old if r["shut"] is None]
    for what in ("sales", "pairs"):
        word, seen = level_verdict([step(r, what, 1, 3) for r in lived])
        if what == "sales":
            verdicts.append(word)
        note = "" if what == "sales" else " (beside it, no line)"
        print(f"{word:<11}{what} of older shops a year, years two to four{note}:", end=" ")
        if seen:
            at, a, b, falls, of = seen
            print(f"{at:.2f} ({a:.2f} to {b:.2f}), falls in {falls} of {of}")
        else:
            print(f"{len(lived)} shops, too few")

    # Of all older shops, closed ones too, or only those on good streets would be counted.
    word, seen = level_verdict([street(r, 1, 3) for r in old])
    verdicts.append(word)
    print(f"{word:<11}visitors by the street alone, all older shops, years two to four:", end=" ")
    print("{:.2f} ({:.2f} to {:.2f}), falls in {} of {}".format(*seen) if seen else "too few")
    print("\nTHE WHOLE GATE:", together(verdicts))
    print("\nBeside the lines, older shops")
    if not lived:
        return
    for a, b in ((0, 1), (1, 2), (2, 3)):
        v = [step(r, "sales", a, b) for r in lived]
        raw = [step(r, "sales", a, b, even=False) for r in lived]
        print(
            f"  year {b + 1} against {a + 1}: middle {exp(median(v)):.2f}, mean {exp(mean(v)):.2f}, falls in {sum(x < 0 for x in v)} of {len(v)}; with the luck left in {exp(median(raw)):.2f}"
        )
    last = []
    for r in old:
        whole = 0 if r["shut"] is None else (r["shut"] + 1) // YEAR
        if whole >= 2:
            last.append(exp(step(r, "sales", whole - 2, whole - 1)))
    if last:
        print(
            f"  shops that closed after two whole years, their last whole year against the one before: middle {median(last):.2f} ({len(last)})"
        )
    for tag in (
        "got_it",
        "missing_size",
        "retired_sku",
        "sold_out_shoe",
        "size_was_there",
        "wanted",
    ):
        per = "visits" if tag == "wanted" else "wanted"
        v = [
            median(100 * r["years"][str(y)].get(tag, 0) / r["years"][str(y)][per] for r in lived)
            for y in range(4)
        ]
        print(f"  {tag:<15}of 100 {per:<7}", " ".join(f"{x:5.1f}" for x in v))
    for what in ("stock_cost", "shoes_there", "sizes_there"):
        v = [
            median(r["years"][str(y)][what] / r["years"]["0"][what] for r in lived)
            for y in range(4)
        ]
        print(f"  {what:<15}against year 1", " ".join(f"{x:5.2f}" for x in v))


def strength():
    print("of 100 tests: holds / cannot say / FAILS")
    for name, sizes, truths in (
        ("older shops, all reasons", (180, 330), (0.06, 0.10, 0.12, 0.14, 0.19)),
        ("older shops, out of money", (180, 330), (0.045, 0.08, 0.11, 0.16)),
        ("new openings, first year", (60, 100), (0.10, 0.175, 0.25, 0.30, 0.40)),
        ("new openings, years two to four", (120, 210), (0.05, 0.11, 0.15, 0.20, 0.25)),
    ):
        for n in sizes:
            print(f"{name}, {n}")
            for t in truths:
                c = Counter()
                for k in range(n + 1):
                    c[closing_verdict(k, n, *GOALS[name])] += comb(n, k) * t**k * (1 - t) ** (n - k)
                print(
                    f"   true {100 * t:4.1f}: {100 * c['holds']:3.0f} {100 * c['cannot say']:3.0f} {100 * c['FAILS']:3.0f}"
                )
    rng = random.Random(9931)
    for n in (40, 75):
        for spread in (0.10, 0.15):
            print(f"level sales, {n} shops, spread between shops {spread}")
            for t in (1.0, 0.98, 0.96, 0.93):
                c = Counter(
                    level_verdict([rng.gauss(log(t), spread) for _ in range(n)])[0]
                    for _ in range(4000)
                )
                print(
                    f"   true {t:.2f}: {c['holds'] / 40:3.0f} {c['cannot say'] / 40:3.0f} {c['FAILS'] / 40:3.0f}"
                )
    for towns in (100, 200):
        print(f"the whole gate, {towns} towns: passes / cannot say / FAILS")
        for name, a_year, step_mean in (
            ("a world just as the goals say", (0.175, 0.11, 0.045, 0.015), 0.0),
            ("half as many closings again", (0.26, 0.165, 0.0675, 0.0225), 0.0),
            ("twice as many closings", (0.35, 0.22, 0.09, 0.03), 0.0),
            ("right closings, sales fall 4 of 100 a year", (0.175, 0.11, 0.045, 0.015), log(0.96)),
        ):
            c = Counter(whole(rng, a_year, step_mean, towns) for _ in range(2000))
            print(
                f"   {name}: {c['passes'] / 20:.0f} {c['cannot say'] / 20:.0f} {c['FAILS'] / 20:.0f}"
            )


def whole(rng, a_year, step_mean, towns=100):
    """One made-up gate. Spread between shops as in the shops of FOUR-YEARS.md."""
    first, later, money, left = a_year
    counts, lived = Counter(), 0
    for _ in range(towns):
        for y in range(4):
            line = "new first" if y == 0 else "new later"
            counts[line, "of"] += 1
            if rng.random() < (first if y == 0 else later):
                counts[line, "gone"] += 1
                break
        for _y in range(4):
            counts["old", "of"] += 1
            luck = rng.random()
            counts["money", "gone"] += luck < money
            if luck < money + left:
                counts["old", "gone"] += 1
                break
        else:
            lived += 1
    counts["money", "of"] = counts["old", "of"]
    verdicts = [
        closing_verdict(counts[line, "gone"], counts[line, "of"], *goal)
        for line, goal in zip(
            ("new first", "new later", "old", "money"), GOALS.values(), strict=True
        )
    ]
    verdicts.append(level_verdict([rng.gauss(step_mean, SPREAD["sales"]) for _ in range(lived)])[0])
    verdicts.append(level_verdict([rng.gauss(0, SPREAD["street"]) for _ in range(towns)])[0])
    return together(verdicts)


def together(verdicts):
    """In the order of GOALS, then level sales and level streets. All about older shops must hold."""
    if "FAILS" in verdicts:
        return "FAILS"
    return "passes" if all(v == "holds" for v in verdicts[2:]) else "cannot say"


if __name__ == "__main__":
    if sys.argv[1] == "--strength":
        strength()
    else:
        with open(sys.argv[1]) as lines:
            judge([json.loads(x) for x in lines if x.strip()])
