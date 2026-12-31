"""Read-only: the record-keeping settings of the 128 audited shops.
Run from ml/:  uv run python docs/reality-audit/checks/sum11.py resolved_128.json owner_128.json opening_record_128.json"""
import json, sys
from collections import Counter
from statistics import median

r = json.load(open(sys.argv[1])); o = json.load(open(sys.argv[2])); op = json.load(open(sys.argv[3]))

def line(name, xs, f="{:.4g}"):
    xs = sorted(xs)
    if not xs:
        print(f"  {name}: none"); return
    q = lambda p: xs[min(len(xs) - 1, int(p * len(xs)))]
    print(f"  {name}: n={len(xs)} least {f.format(xs[0])}, 10th {f.format(q(.1))}, middle {f.format(median(xs))}, 90th {f.format(q(.9))}, most {f.format(xs[-1])}")

print("WHICH OF THE FOUR TROUBLES ARE ON (128 shops)")
rules = [x["resolved"]["operation_rules"] for x in r.values()]
for k in ("returns", "shrinkage", "receipt_errors", "late_entries"):
    print(f"  {k}: on in {sum(bool(z[k]) for z in rules)}")
print("  combos:", Counter(tuple(k for k in ("shrinkage", "receipt_errors", "late_entries") if z[k]) for z in rules).most_common())

print("RECORD HABITS (only shops where that trouble is on; None = idle)")
hab = [x["resolved"]["record_habits"] for x in r.values()]
for k in hab[0]:
    line(k, [h[k] for h in hab if h[k] is not None])
print("  late_day_chance exactly 0:", sum(h["late_day_chance"] == 0 for h in hab), " None (late entries off):", sum(h["late_day_chance"] is None for h in hab))
print("  ever late (chance > 0):", sum((h["late_day_chance"] or 0) > 0 for h in hab))
line("late days a year, of those ever late (open ~300 days)", [h["late_day_chance"] * 300 for h in hab if (h["late_day_chance"] or 0) > 0], "{:.1f}")

print("WRONG RINGS (share of sales rung up as another size/colour)")
wr = [x["resolved"]["wrong_rings"] for x in r.values()]
print("  never:", sum(w == 0 for w in wr)); line("of the others", [w for w in wr if w > 0])
print("  shops over 2%:", sum(w > 0.02 for w in wr), " under 0.5%:", sum(0 < w < 0.005 for w in wr))

print("WRONG BOXES (share of asks after which a pair is in the wrong box)")
wb = {k: x["resolved"]["wrong_boxes"] for k, x in r.items()}
seg = {k: x["store"]["segment"] for k, x in r.items()}
print("  segments:", Counter(seg.values()))
print("  never:", sum(w == 0 for w in wb.values()))
for s in sorted(set(seg.values())):
    line(f"of the others, {s}", [w for k, w in wb.items() if w > 0 and seg[k] == s])

print("STOCK COUNTS")
sc = [x["settings"]["stock_counts"] for x in o.values()]
print("  times a year:", sorted(Counter(z["times_a_year"] for z in sc).items()))
line("sizes a morning", [z["sizes_a_morning"] for z in sc if z["sizes_a_morning"] is not None], "{:.0f}")
print("  blank fields:", {k: sum(z[k] is None for z in sc) for k in sc[0]})
print("  odd a night = 0 (never look):", sum(not z["odd_a_night"] for z in sc))
line("odd a night, of the others", [z["odd_a_night"] for z in sc if z["odd_a_night"]], "{:.0f}")
print("  odd a night spread:", sorted(Counter(z["odd_a_night"] or 0 for z in sc).items()))
line("writes down", [z["writes_down"] for z in sc if z["writes_down"] is not None], "{:.2f}")
# day of year 1 = 2 Jan? begins is ordinal % 365; report share between 2 Jan and 28 Feb by the code's own rule
from datetime import date
first, last = date(2026, 1, 2).toordinal() % 365, date(2026, 2, 28).toordinal() % 365
print("  begins in the quiet weeks:", sum(z["begins"] is not None and first <= z["begins"] <= last for z in sc), "(window", first, "to", last, ")")
never_both = sum(z["times_a_year"] == 0 and not z["odd_a_night"] for z in sc)
print("  never count the whole shop AND never look at odd items:", never_both)
mornings = []
for k, zz in o.items():
    z = zz["settings"]["stock_counts"]
    n = op[k]["sizes"]
    if z["sizes_a_morning"]: mornings.append(-(-n // z["sizes_a_morning"]))
line("mornings a whole count takes (all sizes the shop ever has / sizes a morning)", mornings, "{:.0f}")
print("  whole count done in one morning:", sum(m == 1 for m in mornings))

print("OWNER: recount rest days, sellable share")
line("recount_rest_days", [x["interim"]["recount_rest_days"] for x in r.values()], "{:.0f}")

print("THE RECORD ON THE FIRST MORNING")
has = {k: v for k, v in op.items() if v["has_opening_record"]}
print("  shops that start with a record of their own (exist already):", len(has), " new openings (record right):", len(op) - len(has))
line("weeks since the last whole count", [v["weeks_since_count"] for v in has.values()], "{:.1f}")
print("  shops at 156 weeks (never count):", sum(v["weeks_since_count"] == 156 for v in has.values()))
share = {k: v["wrong"] / v["sizes_with_stock_either_way"] for k, v in has.items() if v["sizes_with_stock_either_way"]}
line("share of sizes with stock whose record is wrong", list(share.values()), "{:.3f}")
print("  shops with none wrong:", sum(v["wrong"] == 0 for v in has.values()))
print("  shops over 35% wrong:", sum(s > .35 for s in share.values()), " in 35-65%:", sum(.35 <= s <= .65 for s in share.values()), " over 65%:", sum(s > .65 for s in share.values()), " under 10%:", sum(s < .10 for s in share.values()))
yr = {k: s for k, s in share.items() if 44 <= has[k]["weeks_since_count"] <= 52}
line("the same, shops that counted 44-52 weeks ago", list(yr.values()), "{:.3f}")
tot = lambda f: sum(v[f] for v in has.values())
print("  all shops: sizes", tot("sizes_with_stock_either_way"), "wrong", tot("wrong"), "too high", tot("record_too_high"), "too low", tot("record_too_low"))
print("  record says some, shelf empty:", tot("says_some_shelf_empty"), " record says none, shelf has:", tot("says_none_shelf_has"))
print("  units really there", tot("units"), " units by the record", tot("record_units"))
line("record units / real units", [v["record_units"] / v["units"] for v in has.values() if v["units"]], "{:.3f}")
line("biggest gap in one size", [v["biggest_gap"] for v in has.values()], "{:.0f}")
