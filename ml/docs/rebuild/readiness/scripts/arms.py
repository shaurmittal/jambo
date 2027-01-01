# ruff: noqa: ANN001, ANN003, ANN201, ANN202, B023, B905, E501, E731, E741
"""Small controlled experiments: the same shops again with one thing changed. From ml/ of the base:

    python .../arms.py SEEDS SHOPS DAYS JOBS [arm ...]      runs what is not there yet
    python .../arms.py table                                shows what came out

Nothing is fitted and no file of the simulator is changed: an arm swaps a function for one process.
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from datetime import timedelta
from multiprocessing import get_context
from pathlib import Path
from random import Random
from statistics import median

sys.path.insert(0, "scripts/realism_rebuild")

OUT = Path("data/audit/ready-arms.jsonl")
MISTAKES = {
    "receipt_errors": False,
    "wrong_rings": False,
    "wrong_boxes": False,
    "late_entries": False,
}
ARMS = {
    "as it is": {},
    "nobody makes a mistake in the records": MISTAKES,
    "no mistakes, nothing stolen or broken": {**MISTAKES, "shrinkage": False},
    "nobody ever counts": {},
    "brands always on time": {},
    "brands three weeks later": {},
    "brands always send all": {},
    "pays brands 14 days late": {},
    "pays brands 45 days late": {},
    "refills to 3 weeks": {},
    "refills to 6 weeks": {},
    "refills to 12 weeks": {},
    "never marks down": {"markdowns": False, "campaigns": False},
    "with a credit line": {"credit_line": True},
    "owner takes nothing out": {"owner_pay": False},
    "no street loses people for good": {"lasting_loss": False, "lost_shoppers": False},
}


def change(arm):
    from jambo_ml.simulate import assembly_back_office as office
    from jambo_ml.simulate import assembly_buying_rules as rules

    shop = office.WorldBackOffice
    if arm == "nobody ever counts":
        office.counts_tonight = lambda *a, **k: ()
    if arm.startswith("brands"):
        real = office.deliveries

        def other(seed, supplier_id, order, **k):
            events = real(seed, supplier_id, order, **k)
            if arm == "brands always on time":
                return tuple(replace(e, due=min(e.due, order.promised)) for e in events)
            if arm == "brands three weeks later":
                return tuple(replace(e, due=e.due + timedelta(days=21)) for e in events)
            gone = sum(e.cancelled for e in events)
            last = events[-1]
            return (
                (*events[:-1], replace(last, received=last.received + gone, cancelled=0))
                if gone
                else events
            )

        office.deliveries = other
    if arm.startswith("pays brands"):
        wait, pays = int(arm.split()[2]), shop._pay_bills

        def later(self, today):
            held = [
                b
                for b in self._unpaid
                if "/receipt/" in b.reference and self._due(b) + timedelta(days=wait) > today
            ]
            names, whole = {b.reference for b in held}, list(self._unpaid)
            self._unpaid = [b for b in whole if b.reference not in names]
            pays(self, today)
            left = {b.reference for b in self._unpaid}
            self._unpaid = [b for b in whole if b.reference in names or b.reference in left]

        shop._pay_bills = later
    if arm.startswith("refills"):
        import stress

        rules.WEEKS_OF_STOCK = int(arm.split()[2])
        shop._decide, shop._review = stress.refills_to_six_weeks, stress.keeps_the_records_open


def live(job):
    from jambo_ml.simulate.audit.dice import REBUILT
    from jambo_ml.simulate.audit.paired import one_shop

    arm, seed, index, days = job
    change(arm)
    return {"arm": arm, **one_shop((seed, index, days, replace(REBUILT, **ARMS[arm])))}


def rows():
    return [json.loads(x) for x in OUT.read_text().splitlines()] if OUT.exists() else []


def table():
    of = {(r["arm"], r["seed"], r["index"]): r for r in rows()}
    shops = sorted(k[1:] for k in of if k[0] == "as it is")
    dice = Random("ready")
    print(
        "| Changed | Shops | Reached | Points of sales, 26 weeks (90 of 100) | 13 weeks | At cost | Gain / lose over 1 point | First wishes missed, points | Units | Closed (was) |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"
    )
    for arm in ARMS:
        both = [(of["as it is", *s], of[arm, *s]) for s in shops if (arm, *s) in of]
        if not both or arm == "as it is":
            continue
        d = {
            n: [100 * (b[n] - a[n]) / max(1, a["sales"]) for a, b in both]
            for n in ("earned_26w", "earned_13w", "earned")
        }
        x = d["earned_26w"]
        draws = sorted(median(dice.choices(x, k=len(x))) for _ in range(2000))
        reached = sum(any(a[k] != b[k] for k in ("sales", "billed", "cash")) for a, b in both)
        miss = median(100 * (b["missed"] / b["asked"] - a["missed"] / a["asked"]) for a, b in both)
        units = median(100 * (b["units"] / max(1, a["units"]) - 1) for a, b in both)
        print(
            f"| {arm} | {len(both)} | {reached} | {median(x):+.2f} ({draws[100]:+.2f} to {draws[1899]:+.2f}) | {median(d['earned_13w']):+.2f} | {median(d['earned']):+.2f} | {sum(v > 1 for v in x)} / {sum(v < -1 for v in x)} | {miss:+.1f} | {units:+.1f}% | {sum(b['closed'] for _, b in both)} ({sum(a['closed'] for a, _ in both)}) |"
        )


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table()
        sys.exit()
    seeds, shops, days, jobs, *only = sys.argv[1:]
    done = {(r["arm"], r["seed"], r["index"]) for r in rows()}
    todo = [
        (a, int(s), i, int(days))
        for s in seeds.split(",")
        for i in range(int(shops))
        for a in (only or ARMS)
        if (a, int(s), i) not in done
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    # One shop after the other, so a run that is stopped leaves whole comparisons.
    # A process does one job, since an arm changes functions for the whole process.
    with ProcessPoolExecutor(
        int(jobs), mp_context=get_context("spawn"), max_tasks_per_child=1
    ) as pool:
        for f in as_completed([pool.submit(live, t) for t in todo]):
            with OUT.open("a") as out:
                out.write(json.dumps(f.result()) + "\n")
    print("ARMSDONE", len(todo))
