"""Read-only: tabulate what the suppliers of the 128 audited shops were given.
Input: the JSON written by dump_owner.py.
Run from ml/:  uv run python docs/reality-audit/checks/sum5.py <owner_128.json>"""
import json, sys
from collections import Counter
from statistics import median

d = json.load(open(sys.argv[1]))

def q(xs, digits=2):
    xs = sorted(xs)
    if not xs:
        return "none"
    n = len(xs)
    f = lambda p: round(xs[min(n - 1, int(p * n))], digits)
    return f"n={n} min={round(xs[0], digits)} p10={f(.1)} p25={f(.25)} med={round(median(xs), digits)} p75={f(.75)} p90={f(.9)} max={round(xs[-1], digits)}"

# One row per supplier of a seed (a supplier is the same for every shop of its seed).
sup = {}          # (seed, name) -> dict of what is the same in every shop
shops_of = Counter()
per_shop_pairs = []   # (shop, supplier) rows: what is the shop's own
for shop, v in d.items():
    seed = shop.split("/")[0]
    s = v["settings"]
    for name, h in s["supplier_habits"].items():
        key = (seed, name)
        shops_of[key] += 1
        row = sup.setdefault(key, {})
        row["habits"] = h
        row["kind"] = s["supplier_kinds"][name]
        row["ships"] = s["one_shipment"][name]
        row["smallest"] = s["smallest_order"]["brands"][name]
        row["credit"] = s["supplier_credit"]["rules"][name]
        row["book"] = s["season_orders"]["books"][name]
        row["billing"] = s["billing_rules"][name]
        per_shop_pairs.append((shop, name, s["supplier_terms"][name], s["carton_terms"].get(name),
                               s["opening_pack_limit"], h))

print("shops", len(d), " distinct suppliers (seed, name)", len(sup), " shop-supplier pairs", len(per_shop_pairs))
for seed in ("42", "7", "11", "23"):
    print("  seed", seed, "distinct suppliers", sum(1 for k in sup if k[0] == seed))
print("shops served by one supplier:", q(list(shops_of.values()), 0))
print("  suppliers serving just 1 shop:", sum(1 for n in shops_of.values() if n == 1),
      " serving 2 or more:", sum(1 for n in shops_of.values() if n > 1))

print("\n-- kinds (per distinct supplier)")
print(Counter(r["kind"]["kind"] for r in sup.values()))
print("short_boxes est:", q([r["kind"]["short_boxes"] for r in sup.values() if r["kind"]["kind"] == "established"]))
print("short_boxes small:", q([r["kind"]["short_boxes"] for r in sup.values() if r["kind"]["kind"] == "small"]))

print("\n-- habits after kinds (per distinct supplier)")
names = list(next(iter(sup.values()))["habits"])
for kind in ("ALL", "established", "small", "badly run"):
    rows = [r["habits"] for r in sup.values() if kind == "ALL" or r["kind"]["kind"] == kind]
    print(" ", kind, len(rows))
    for n in names:
        print("    ", n, q([h[n] for h in rows]))
print("net_days == 0 (cash on delivery):", sum(1 for r in sup.values() if r["habits"]["net_days"] == 0))

# All causes together: chance a box is late = 1-(1-late)(1-trouble)
late_all = {k: 1 - (1 - r["habits"]["late_probability"]) * (1 - r["habits"]["trouble_probability"]) for k, r in sup.items()}
for kind in ("established", "small", "badly run"):
    print("late, all causes,", kind, q([late_all[k] for k, r in sup.items() if r["kind"]["kind"] == kind]))
never = {k: 1 - (1 - r["habits"]["cancel_probability"]) * (1 - r["habits"]["trouble_probability"] * r["habits"]["trouble_cancel_probability"]) for k, r in sup.items()}
for kind in ("established", "small", "badly run"):
    print("never comes, all causes,", kind, q([never[k] for k, r in sup.items() if r["kind"]["kind"] == kind], 3))

print("\n-- shipping")
print("apart == 0:", sum(1 for r in sup.values() if r["ships"]["apart"] == 0), "of", len(sup))
print("apart (others):", q([r["ships"]["apart"] for r in sup.values() if r["ships"]["apart"] > 0]))
print("no_box_on:", Counter(tuple(r["ships"]["no_box_on"]) for r in sup.values()))

print("\n-- smallest order (per distinct supplier)")
print("no sum:", sum(1 for r in sup.values() if r["smallest"]["cents"] == 0))
print("sum dollars:", q([r["smallest"]["cents"] / 100 for r in sup.values() if r["smallest"]["cents"]], 0))
print("no pairs:", sum(1 for r in sup.values() if r["smallest"]["of_a_new_style"] == 0))
print("pairs:", q([r["smallest"]["of_a_new_style"] for r in sup.values() if r["smallest"]["of_a_new_style"]], 0))
print("pairs counts:", sorted(Counter(r["smallest"]["of_a_new_style"] for r in sup.values()).items()))
tm = [v["settings"]["smallest_order"]["takes_more"] for v in d.values()]
print("owner takes more, weeks:", q([t["weeks"] for t in tm]), " share:", q([t["share"] for t in tm]))

print("\n-- supplier credit")
wa = [v["settings"]["supplier_credit"]["weeks_ahead"] for v in d.values()]
print("owners with weeks_ahead 0:", sum(1 for w in wa if w == 0), " others:", q([w for w in wa if w > 0]))
for n in ("limit_weeks", "cash_after", "stop_after", "trust_days"):
    print("  ", n, q([r["credit"][n] for r in sup.values()]))
eb = [sum(v["settings"]["supplier_credit"]["expected_buying_cents"].values()) / 100 for v in d.values()]
print("expected buying a week, all suppliers, dollars:", q(eb, 0))

print("\n-- season books (per distinct supplier)")
print("no book:", sum(1 for r in sup.values() if r["book"]["closes_days"] is None), "of", len(sup))
print("closes_days:", q([r["book"]["closes_days"] for r in sup.values() if r["book"]["closes_days"] is not None], 0))
print("shows_days:", q([r["book"]["shows_days"] for r in sup.values() if r["book"]["shows_days"] is not None], 0))

print("\n-- billing")
print(Counter(r["billing"]["error"] for r in sup.values()))
print("error_probability", q([r["billing"]["error_probability"] for r in sup.values()], 3))
print("credit_probability", q([r["billing"]["credit_probability"] for r in sup.values()]))
print("credit_days", q([r["billing"]["credit_days"] for r in sup.values()], 0))

print("\n-- the shop's own terms (per shop and supplier)")
print("opening_pack_limit per shop:", sorted(Counter(v["settings"]["opening_pack_limit"] for v in d.values()).items()))
print("pack the supplier usually sells (habit):", sorted(Counter(p[5]["pack"] for p in per_shop_pairs).items()))
print("pack this shop gets:", sorted(Counter(p[2]["pack"] for p in per_shop_pairs).items()))
print("pairs where shop's pack < habit pack:", sum(1 for p in per_shop_pairs if p[2]["pack"] < p[5]["pack"]), "of", len(per_shop_pairs))
print("lead_days shop terms:", q([p[2]["lead_days"] for p in per_shop_pairs], 0))
print("lead_days differs from habit:", sum(1 for p in per_shop_pairs if p[2]["lead_days"] != p[5]["lead_days"]))
ct = [p[3] for p in per_shop_pairs if p[3] is not None]
print("carton terms rows:", len(ct), "of", len(per_shop_pairs))
print("  minimum_cartons:", sorted(Counter(c["minimum_cartons"] for c in ct).items()))
print("  tiers:", Counter(json.dumps(c["tiers"]) for c in ct))
print("  net_days:", sorted(Counter(c["net_days"] for c in ct).items()))
oc = [v["settings"]["opening_cash_cents"] / 100 for v in d.values()]
print("opening cash dollars:", q(oc, 0))
