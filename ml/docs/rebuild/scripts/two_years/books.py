# ruff: noqa
"""books.py OUT: where every pair and every dollar of the arm "base" went, in half-years."""

import json, statistics as st, sys

R = [json.loads(l) for l in open(sys.argv[1])]
R = [r for r in R if r.get("arm") == "base"]
g = lambda r, q, m: r["halves"][q].get(m, 0) if q < len(r["halves"]) else 0
S = [r for r in R if not r["closed"]]
C = [r for r in R if r["closed"]]
print(
    "shops",
    len(R),
    "closed y1",
    sum(r["days"] <= 364 for r in C),
    "y2",
    sum(r["days"] > 364 for r in C),
    [(r["seed"], r["i"], r["days"]) for r in C],
)


def row(n, f, G=S):
    print(
        "%-26s" % n,
        " ".join("%9.0f" % sum(f(r, q) for r in G) for q in range(4)),
        "| middle ch y2/y1 %+.0f%%"
        % (
            100
            * st.median(
                (f(r, 2) + f(r, 3)) / (f(r, 0) + f(r, 1)) if f(r, 0) + f(r, 1) else 1 for r in G
            )
            - 100
        ),
    )


print("SURVIVORS", len(S))
for n in "visits asked found sold sold_new sales_c given_off_c ordered received typed_wrong lost cleared back cleared_c lost_c sold_cost back_c end_units end_new_units end_c".split():
    row(n, lambda r, q: g(r, q, n) / (100 if n.endswith("_c") else 1))
ks = sorted(
    {k for r in S for h in r["halves"] for k in h if k.startswith("p_") and "invoice" not in k}
)
for n in ks:
    row(n, lambda r, q: g(r, q, n) / 100)
for n in ("cash_end", "owed_end", "late_end", "late60_end"):
    row(n, lambda r, q: g(r, q, n) / 100)
print(
    "UNIT CHECK (pairs off)",
    [
        (
            r["seed"],
            r["i"],
            [
                (r["opening"]["units"] if q == 0 else g(r, q - 1, "end_units"))
                + g(r, q, "received")
                + g(r, q, "typed_wrong")
                + g(r, q, "back")
                - g(r, q, "back_damaged")
                - g(r, q, "back_worn")
                - g(r, q, "sold")
                - g(r, q, "lost")
                - g(r, q, "cleared")
                - g(r, q, "end_units")
                for q in range(len(r["halves"]))
                if g(r, q, "end_units") or not r["closed"]
            ],
        )
        for r in R
    ],
)


def cash(r, q):
    h = r["halves"][q]
    i = sum(
        v
        for k, v in h.items()
        if k.startswith("p_sale") or k.startswith("p_clearing") or k.startswith("p_loan")
    )
    return i


print("equity = cash+stock at cost-owed: open, q0..q3, (k$)")
for r in sorted(R, key=lambda r: (r["seed"], r["i"])):
    e0 = r["open_cash"] + r["opening"]["cents"]
    own = [sum(v for k, v in h.items() if k == "p_owner_owner") / 1e5 for h in r["halves"]]
    print(
        (r["seed"], r["i"]),
        "new" if r["new"] else "   ",
        "closed %d" % r["days"] if r["closed"] else "open",
        "%6.0f" % (e0 / 1e5),
        [
            round((g(r, q, "cash_end") + g(r, q, "end_c") - g(r, q, "owed_end")) / 1e5)
            for q in range(4)
        ],
        "cash",
        round(r["open_cash"] / 1e5),
        [round(g(r, q, "cash_end") / 1e5) for q in range(4)],
        "stock",
        round(r["opening"]["cents"] / 1e5),
        [round(g(r, q, "end_c") / 1e5) for q in range(4)],
        "owner",
        [round(x) for x in own],
    )
