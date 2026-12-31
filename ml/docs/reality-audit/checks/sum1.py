import json, sys, statistics as S
from collections import Counter
d = json.load(open(sys.argv[1]))
v = list(d.values())
def q(xs):
    xs = sorted(xs); n=len(xs)
    return f"min {xs[0]:.3g} p10 {xs[n//10]:.3g} med {S.median(xs):.3g} p90 {xs[9*n//10]:.3g} max {xs[-1]:.3g}"
print("keys of resolved:", sorted(v[0]["resolved"].keys()))
print("interim:", json.dumps(v[0]["interim"])[:1500])
print("segment", Counter(x["store"]["segment"] for x in v))
print("tz", Counter(x["store"]["timezone"] for x in v))
print("open", Counter(x["store"]["open_hour"] for x in v), "close", Counter(x["store"]["close_hour"] for x in v))
print("hours open", Counter(x["store"]["close_hour"]-x["store"]["open_hour"] for x in v))
print("weekly_visits", q([x["store"]["weekly_visits"] for x in v]))
print("weekend_weight", q([x["store"]["weekend_weight"] for x in v]), "flat:", sum(x["store"]["weekend_weight"]==1 for x in v), "quieter:", sum(x["store"]["weekend_weight"]<1 for x in v))
print("variants", q([x["variants"] for x in v]), "opening units", q([x["opening_units"] for x in v]))
print("styles", q([x["resolved"]["styles"] for x in v]))
print("opening cash $", q([x["opening_cash"]/100 for x in v]))
print("closed days in run", q([x["closed_days"] for x in v]))
tr = [x["resolved"]["traffic_rules"] for x in v]
print("annual", Counter(t["annual"] for t in tr), "counts", Counter(t["counts"] for t in tr), "weekly", Counter(t["weekly"] for t in tr), "hourly", Counter(t["hourly"] for t in tr))
print("new opening", Counter(x["resolved"]["costs_of_sales"]["new_opening"] for x in v))
print("lasting_loss", sum(x["resolved"]["lasting_loss"] is not None for x in v))
print("weekly_requests", q([x["resolved"]["weekly_requests"] for x in v]))
print("limits", Counter(json.dumps(x["resolved"]["limits"]) for x in v))
print("range shop", Counter(json.dumps(x["resolved"]["range"].get("shop")) for x in v).most_common(8))
cal = [x["resolved"]["store_calendar"] for x in v]
print("closed_weekday", Counter(str(c["closed_weekday"]) for c in cal))
print("closed_on count", Counter(len(c["closed_on"]) for c in cal))
for k in ("christmas","black_friday","boxing_week","back_to_school","quiet_winter","drift","swing","year_factor","level"):
    print(k, q([c[k] for c in cal]), "none:", sum(c[k] in (1.0,0.0) for c in cal))
print(json.dumps(v[0]["resolved"], default=str)[:6000])
