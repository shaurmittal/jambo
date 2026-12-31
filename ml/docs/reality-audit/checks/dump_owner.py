"""Read-only: build (not run) the 128 audited shops and save what each owner, its suppliers and
its money were given (WorldBackOffice.settings and interim_settings).
Run from ml/:  uv run python docs/reality-audit/checks/dump_owner.py <output.json>"""
import json, sys, time
from datetime import date
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.assembly import world_store

out = {}
t = time.time()
for seed in (42, 7, 11, 23):
    for index in range(32):
        s = world_store(seed, index, date(2026, 1, 5), 480, EVERYTHING)
        b = s.back_office
        out[f"{seed}/{index}"] = {"settings": b.settings(), "interim": b.interim_settings(),
                                  "segment": s.store.segment, "weekly_visits": s.store.weekly_visits}
    print(seed, round(time.time() - t), file=sys.stderr)
json.dump(out, open(sys.argv[1], "w"), default=str)
