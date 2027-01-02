# ruff: noqa: ANN001, ANN201, E401, E501, I001
"""How soon could the best possible reader notice a brand_turns turn for the worse? No simulator."""

import random, math

d = random.Random(5)


def odds(p, t):
    return p * t / (1 - p + p * t)


def boxes(mean):  # Poisson
    L, k, p = math.exp(-mean), 0, 1.0
    while True:
        p *= d.random()
        if p < L:
            return k
        k += 1


def auc(a, b):
    r = sorted([(x, 1) for x in a] + [(x, 0) for x in b])
    n = len(r)
    s = 0
    i = 0
    while i < n:
        j = i
        while j < n and r[j][0] == r[i][0]:
            j += 1
        s += (i + j + 1) / 2 * sum(y for _, y in r[i:j])
        i = j
    return (s - len(a) * (len(a) + 1) / 2) / (len(a) * len(b))


for a_year in (9, 26, 52):
    for months in (6, 12):
        T, N = [], []
        for turned in (1, 0):
            for _ in range(6000):
                p = min(0.6, d.betavariate(1.7, 9.6))  # about 15 of 100 late, brands differ
                t = math.exp(d.uniform(math.log(1.5), math.log(4))) if turned else 1
                n0, n1 = boxes(a_year), boxes(a_year * months / 12)
                k0 = sum(d.random() < p for _ in range(n0))
                k1 = sum(d.random() < odds(p, t) for _ in range(n1))
                # score: late share since then, less the share before, both pulled to 15 of 100, over its noise
                x = (k1 + 0.15 * 6) / (n1 + 6) - (k0 + 0.15 * 6) / (n0 + 6)
                (T if turned else N).append(x)
        print(
            a_year,
            "boxes a year, the day of the turn known,",
            months,
            "months after:",
            round(auc(T, N), 2),
        )
