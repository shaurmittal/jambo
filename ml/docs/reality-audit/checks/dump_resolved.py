"""Read-only: build (not run) the 128 audited shops and save what each one drew."""
import json, sys, time
from dataclasses import asdict
from datetime import date
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.assembly import world_store

out = {}
t = time.time()
for seed in (42, 7, 11, 23):
    for index in range(32):
        s = world_store(seed, index, date(2026, 1, 5), 480, EVERYTHING)
        st = s.store
        out[f"{seed}/{index}"] = {
            "store": {k: getattr(st, k) for k in ("store_id","segment","currency","timezone","open_hour","close_hour","weekly_visits","weekend_weight","size_weights")},
            "variants": len(s.opening_units),
            "opening_units": sum(s.opening_units.values()),
            "closed_days": len([d for d in s.closed_days if d < date(2026,1,5).replace(year=2027, month=4, day=30)]),
            "resolved": s.source["resolved"],
            "interim": s.source.get("interim"),
            "opening_cash": s.back_office.opening_cash,
        }
    print(seed, round(time.time()-t), file=sys.stderr)
json.dump(out, open(sys.argv[1], "w"), default=str)
