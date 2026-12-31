"""Read-only: tabulate what the 128 owners drew. Run: python3 sum4.py <owner_128.json> (from dump_owner.py)"""
import json, sys
from collections import Counter
from statistics import median
d = json.load(open(sys.argv[1]))
S = [v["settings"] for v in d.values()]
def q(xs):
    xs = sorted(x for x in xs if x is not None); n = len(xs)
    if not n: return "none"
    return f"n={n} min {xs[0]:.3g} p10 {xs[n//10]:.3g} median {median(xs):.3g} p90 {xs[-max(1,n//10)]:.3g} max {xs[-1]:.3g}"
H = [s["owner_habits"] for s in S]
for k in ("markdown_after_days","full_price_share","campaign_review_days","look_back_days","cover_pct","margin_pct","quiet_days","recount_rest_days","changes_share","doubt_share","review_days","skip_probability","launch_packs","cash_buffer_bps"):
    print(f"{k:22}", q([h[k] for h in H]))
print("markdown mildest %", q([h["markdown_bps"][0]/100 for h in H]), "| deepest %", q([h["markdown_bps"][1]/100 for h in H]))
print("campaign mildest %", q([h["campaign_bps"][0]/100 for h in H]), "| deepest %", q([h["campaign_bps"][1]/100 for h in H]))
print("follows the rule (no hand, no doubt):", sum(not h["changes_share"] and not h["doubt_share"] for h in H), "| round_to:", Counter(h["round_to"] for h in H), "| doubts:", sum(bool(h["doubt_share"]) for h in H))
print("order_days:", Counter(s["order_days"]["kind"] for s in S), Counter(s["order_days"]["every_days"] for s in S))
print("careful_refills never:", sum(s["careful_refills"] is None for s in S), "| proof_days", q([s["careful_refills"]["proof_days"] for s in S if s["careful_refills"]]), "| fast_is", q([s["careful_refills"]["fast_is"] for s in S if s["careful_refills"]]))
print("late_patience never cancels:", sum(s["late_patience"]["days"] is None for s in S), "| days", q([s["late_patience"]["days"] for s in S]))
print("range_drops per_arrival:", Counter(s["range_drops"]["per_arrival"] for s in S), "taste", q([s["range_drops"]["taste"] for s in S]))
L = [s["level_shelves"] for s in S]
print("level per_arrival:", Counter(l["per_arrival"] for l in L), "| never clears:", sum(l["clears_after_days"] is None for l in L), "| clears_after", q([l["clears_after_days"] for l in L]), "| clearing %", q([l["clearing_pct"] for l in L]), "| start_weeks", q([l["start_weeks"] for l in L]), "| first_units", q([l["first_units"] for l in L]))
print("style_markdowns quiet_share", q([s["style_markdowns"]["quiet_share"] for s in S]), "| whole_share", q([s["style_markdowns"]["whole_share"] for s in S]))
M = [s["markdown_steps"] for s in S]
print("markdown_steps keys:", list(M[0].keys()))
print("refills:", Counter(m["refills"] for m in M), "| never deeper:", sum(m["again_after_days"] is None for m in M), "| again_after", q([m["again_after_days"] for m in M]), "| step %", q([m["step_bps"]/100 if m["step_bps"] else None for m in M]), "| deepest %", q([m["deepest_bps"]/100 if m["deepest_bps"] else None for m in M]), "| by shoe:", sum(bool(m["by_shoe"]) for m in M))
print("season_view none:", sum(s["season_view"] is None for s in S), "| sight", q([s["season_view"]["sight"] for s in S if s["season_view"]]))
books = [b for s in S for b in s["season_orders"]["books"].values()]
print("brand books (shop-brand pairs):", len(books), "from stock:", sum(b["closes_days"] is None for b in books), "| closes", q([b["closes_days"] for b in books]))
A = [s["season_orders"]["orders_ahead"] for s in S]
print("orders_ahead none:", sum(a is None for a in A), "| at_most_weeks", q([a["at_most_weeks"] for a in A if a]), "| counts_days", q([a["counts_days"] for a in A if a]))
print("nearest_box one_more", q([s["nearest_box"]["one_more_share"] for s in S]))
print("owner careful", q([s["owner_types"]["careful"] for s in S]))
print("fair_beliefs avg", q([s["fair_beliefs"]["average_belief"] for s in S]))
print("pack limit:", Counter(s["opening_pack_limit"] for s in S))
