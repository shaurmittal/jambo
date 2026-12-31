import json, sys, statistics as S
from collections import Counter
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.shopper import preferences
from jambo_ml.simulate.world.markdown import markdown_profile
from jambo_ml.simulate.world.choice import moved_by_a_discount
d = json.load(open(sys.argv[1]))
def q(xs):
    xs = sorted(xs); n=len(xs)
    return f"min {xs[0]:.3g} p10 {xs[n//10]:.3g} med {S.median(xs):.3g} p90 {xs[9*n//10]:.3g} max {xs[-1]:.3g} (n={n})"
prefs=[]; moved=0; kinds_moved=0
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.assembly import _profile, _number_of_the_shop
from datetime import date
for key,x in d.items():
    seed,idx = map(int,key.split("/"))
    n=_number_of_the_shop(seed, idx, date(2026,1,5), EVERYTHING)
    st=_profile(seed,n,EVERYTHING)
    p,prod = markdown_profile(seed, st, store_product_rules=True)
    prefs.append(p)
    moved += moved_by_a_discount(p, prod)
v=list(d.values())
print("conversion", q([p.conversion for p in prefs]))
print("markdown_response zero:", sum(p.markdown_response==0 for p in prefs), "nonzero", q([p.markdown_response for p in prefs if p.markdown_response]))
print("stores where usual shopper is moved by discount:", moved)
print("substitution zero:", sum(p.substitution==0 for p in prefs), "nonzero", q([p.substitution for p in prefs if p.substitution]))
print("return_probability", q([p.return_probability for p in prefs]))
R=[x["resolved"] for x in v]
print("product response", Counter(r["product_rules"]["response"] for r in R), "trends", Counter(r["trends"] for r in R), "mix", Counter(str(r["product_rules"]["mix"]) for r in R))
print("operation rules returns", Counter(r["operation_rules"]["returns"] for r in R), "shrink", Counter(r["operation_rules"]["shrinkage"] for r in R), "rcpt", Counter(r["operation_rules"]["receipt_errors"] for r in R), "late", Counter(r["operation_rules"]["late_entries"] for r in R))
st=[r["shopper_types"] for r in R]
print("one kind:", sum(s["shares"]["usual"]==1 for s in st))
for k in ("usual","bargain","exact","easy","returner"): print(" share",k,q([s["shares"][k] for s in st]))
print("tries zero", sum(s["tries"]==0 for s in st), q([s["tries"] for s in st if s["tries"]]))
print("full_price",q([s["full_price"] for s in st]),"pull",q([s["pull"] for s in st]),"brings_back",q([s["brings_back"] for s in st]))
b=[r["baskets"] for r in R]
print("second_wish", q([x["second_wish"] for x in b]), "same_again", q([x["same_again"] for x in b]))
print("next_size takes", q([r["next_size"]["takes_it"] for r in R]))
w=[r["on_the_wall"] for r in R]
print("wall by_name", q([x["by_name"] for x in w]), "half life", q([x["half_life_days"] for x in w]), "finds", q([x["finds"] for x in w]))
l=[r["lost_shoppers"] for r in R]
print("lost strength zero", sum(x["strength"]==0 for x in l), q([x["strength"] for x in l if x["strength"]]))
p=[r["patient_shoppers"] for r in R]
print("patient zero", sum(x["strength"]==0 for x in p), q([x["strength"] for x in p if x["strength"]]))
c=[r["comes_again"] for r in R]
print("comes again zero", sum(x["share"]==0 for x in c), q([x["share"] for x in c if x["share"]]), "names zero", sum(x["names"]==0 for x in c))
e=[r["exchanges"] for r in R]
print("exch for size", q([x["for_the_size"] for x in e]))
rs=[r["runs_small"] for r in R]
print("styles that run off-size per store", q([len(x["fits"]) for x in rs]))
dh=[r["demand_habits"] for r in R]
for k in dh[0]: print(" dh",k,q([x[k] for x in dh]))
cs=[r["core_styles"] for r in R]
for k in ("core_share","mistaken","wanted_after","season_days","depth","refilled_share","remembers"): print(" core",k,q([x[k] for x in cs]))
print(" core counts: core", q([x["core"] for x in cs]), "seasonal", q([x["seasonal"] for x in cs]), "share core actual", q([x["core"]/(x["core"]+x["seasonal"]) for x in cs]))
