# ruff: noqa
"""compare.py OUT: year 2 against year 1 in each arm, for the shops that stay open in "base"."""

import json, sys, collections, statistics as st

R = collections.defaultdict(dict)
for l in open(sys.argv[1]):
    r = json.loads(l)
    if "halves" in r:
        R[r["seed"], r["i"]][r["arm"]] = r
g = lambda r, q, m: r["halves"][q].get(m, 0) if q < len(r["halves"]) else 0


def ch(r, m):
    return 100 * (g(r, 2, m) + g(r, 3, m)) / max(1, g(r, 0, m) + g(r, 1, m)) - 100


S = [k for k, v in sorted(R.items()) if not v["base"]["closed"]]
print("open in base", len(S), S)
for a in (
    "base",
    "ageless",
    "ageonly",
    "nopay",
    "cash",
    "oracle",
    "exact",
    "nocarry",
    "nonext",
    "onlynext",
    "onlycarry",
):
    done = [k for k in R if a in R[k]]
    cl = [k for k in done if R[k][a]["closed"]]
    s = [k for k in S if a in R[k] and not R[k][a]["closed"]]
    if not s:
        continue
    f = lambda m: "%+5.0f" % st.median(ch(R[k][a], m) for k in s)
    tot = (
        100
        * sum(g(R[k][a], q, "sales_c") for k in s for q in (2, 3))
        / sum(g(R[k][a], q, "sales_c") for k in s for q in (0, 1))
        - 100
    )
    d = [ch(R[k][a], "sales_c") - ch(R[k]["base"], "sales_c") for k in s]
    print(
        "%-8s closed %d/%d survivors %d | yr2 vs yr1: visits %s asked %s sales %s ordered %s stock %s dead %s | vs base %+.1f pts (%+.0f to %+.0f), better %d worse %d"
        % (
            a,
            len(cl),
            len(done),
            len(s),
            f("visits"),
            f("asked"),
            f("sales_c"),
            f("ordered"),
            f("stock_w"),
            f("dead_w"),
            st.median(d),
            min(d),
            max(d),
            sum(x > 1 for x in d),
            sum(x < -1 for x in d),
        )
    )
    print(
        "      found at first ask by half",
        " ".join(
            "%.0f"
            % st.median(100 * g(R[k][a], q, "found") / max(1, g(R[k][a], q, "asked")) for k in s)
            for q in range(4)
        ),
    )
