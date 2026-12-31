"""Read-only: run a few of the 128 audited shops through their 480 days and save every table
(what the owner's records hold, and the hidden truth) to one pickle file per shop.
Nothing in the simulator is changed. One shop at a time, in memory.
Run from ml/:  uv run python docs/reality-audit/checks/run_few.py <output folder> 42/1 7/1 ..."""
import pickle, sys, time
from datetime import date
from pathlib import Path
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.core.store_run import StoreRun

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
for name in sys.argv[2:]:
    seed, index = (int(x) for x in name.split("/"))
    t = time.time()
    scenario = world_store(seed, index, date(2026, 1, 5), 480, EVERYTHING)
    observed, hidden = StoreRun(f"audit-{seed}", scenario).run()
    with open(out / f"{seed}_{index}.pkl", "wb") as f:
        pickle.dump({"observed": observed, "hidden": hidden,
                     "settings": scenario.back_office.settings()}, f)
    print(name, "sales", len(observed.sales), "orders", len(observed.purchase_orders),
          "seconds", round(time.time() - t), file=sys.stderr)
