"""Read-only: tabulate what the 128 built shops drew for catalog, collections and price rises.
Run: python3 sum3.py <resolved_128.json>   (made by dump_resolved.py)"""
import json, sys
from collections import Counter
from statistics import median
d = json.load(open(sys.argv[1]))
R = [v["resolved"] for v in d.values()]
def q(xs):
    xs = sorted(xs); n = len(xs)
    return f"min {xs[0]:.3g}  p10 {xs[n//10]:.3g}  median {median(xs):.3g}  p90 {xs[-n//10]:.3g}  max {xs[-1]:.3g}"
C = [r["catalog_habits"] for r in R]
print("cost low  ($):", q([c["cost_cents"][0]/100 for c in C]))
print("cost high ($):", q([c["cost_cents"][1]/100 for c in C]))
print("cost middle($):", q([(c["cost_cents"][0]+c["cost_cents"][1])/200 for c in C]))
print("markup low   :", q([c["markup"][0] for c in C]))
print("markup high  :", q([c["markup"][1] for c in C]))
print("markup middle:", q([(c["markup"][0]+c["markup"][1])/2 for c in C]))
print("endings      :", Counter(len(c["endings"]) for c in C), "main:", Counter((c["endings"] or ["raw"])[0] for c in C))
print("whole prices :", sum(c["whole_from_cents"] is not None for c in C))
print("cover_weeks  :", q([c["cover_weeks"] for c in C]))
print("traffic_guess:", q([c["traffic_guess"] for c in C]))
print("eye          :", q([c["eye"] for c in C]))
print("suppliers    :", q([len(c["suppliers"]) for c in C]))
print("top supplier share:", q([max(s for _, s in c["suppliers"]) for c in C]))
print("top-10 share (shops with >10):", q([sum(sorted((s for _, s in c["suppliers"]), reverse=True)[:10]) for c in C if len(c["suppliers"]) > 10] or [0]))
print("colors_most  :", Counter(c["colors_most"] for c in C))
K = [r["collections"] for r in R]
print("collections a year:", Counter(k["rule"]["a_year"] for k in K))
print("renewed share:", q([k["rule"]["renewed_share"] for k in K]))
print("notice days  :", q([k["rule"]["notice_days"] for k in K]))
print("styles added in run:", q([k["styles_added"] for k in K]))
print("added / opening styles:", q([k["styles_added"]/r["styles"] for k, r in zip(K, R)]))
print("opening styles:", q([r["styles"] for r in R]))
P = [r.get("price_rises") or {} for r in R]
print("styles with a rise:", q([len(p) for p in P]))
print("share of all styles with a rise:", q([len(p)/(r["styles"]+k["styles_added"]) for p, r, k in zip(P, R, K)]))
print("range kinds:", Counter((r["range"] or {}).get("shop") for r in R))
print("keys of collections:", list(K[0].keys()))
