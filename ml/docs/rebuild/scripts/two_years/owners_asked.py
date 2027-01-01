"""Ask the made-up owners what surveys asked real ones: survey.py OUT SEEDS SHOPS PROCS"""

import json
import os
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import date, timedelta

import jambo_ml.simulate.assembly_back_office as bo
from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.costs_of_sales import is_new_opening

D0 = date(2026, 1, 5)
PAY0 = bo.pay_tonight
WANT = {}


def pay(rule: object, seed: int, store: str, day: date, **k: object) -> int:
    full = PAY0(
        rule,
        seed,
        store,
        day,
        **{**k, "cash_cents": 10**12, "late_cents": 0, "owed_cents": 0, "share": 1.0},
    )
    if full:
        WANT[day] = full
    return PAY0(rule, seed, store, day, **k)


def one(k: tuple[int, int]) -> dict[str, object]:
    WANT.clear()
    bo.pay_tonight = pay
    sc = world_store(*k, D0, 364, REBUILT)
    r = sc.source["resolved"]
    ((o, h),) = run_stores(run_id="x", scenarios=[sc])
    got = Counter()
    home = 0
    for p in o.postings:
        if p.kind == "owner":
            if "/pay/" in p.reference:
                got[p.day] += p.cents
            else:
                home += p.cents
    due = {}
    late = Counter()
    for p in o.postings:
        if p.kind == "invoice":
            due[p.reference] = p.due_day
        if (
            p.kind == "payment"
            and p.reference in due
            and due[p.reference]
            and p.day > due[p.reference]
        ):
            late["goods" if "/receipt/" in p.reference else p.reference.split("/")[0]] = max(
                late["goods" if "/receipt/" in p.reference else p.reference.split("/")[0]],
                (p.day - due[p.reference]).days,
            )
    own = sum(
        p.cents
        for p in o.postings
        if p.kind == "credit"
        and p.reference.split("/")[0] in ("landlord", "staff", "premises", "bank")
    )
    last = max(c.day for c in o.cash)
    cash = {c.day: c.cash_cents for c in o.cash}
    spent = (
        sum(p.cents for p in o.postings if p.kind == "payment" and p.day > last - timedelta(91)) / 3
    )
    short = [d for d, w in WANT.items() if got[d] < w * 0.99]
    f = r["fixed_costs"]
    return dict(
        seed=k[0],
        i=k[1],
        new=is_new_opening(k[0], sc.store.store_id),
        closed=len(h.closings) > 0,
        last=str(last),
        kind=r["owner_pay"]["kind"],
        pay=r["owner_pay"]["pay_cents"],
        asked=len(WANT),
        short=len(short),
        nothing=sum(got[d] == 0 for d in WANT),
        wanted=sum(WANT.values()),
        paid=sum(got.values()),
        home=home,
        own=own,
        can=f["own_money_months"] > 0,
        loan=sum(p.kind == "loan" for p in o.postings),
        late=late,
        cash=cash[last],
        month=spent,
        months=cash[last] / max(1, spent),
        sales=sum(s.paid_cents for s in o.sales),
    )


if __name__ == "__main__":
    out, seeds, n, procs = sys.argv[1:]
    done = (
        {(r["seed"], r["i"]) for r in map(json.loads, open(out))} if os.path.exists(out) else set()
    )
    J = [(int(s), i) for i in range(int(n)) for s in seeds.split(",") if (int(s), i) not in done]
    with open(out, "a") as f, ProcessPoolExecutor(int(procs), max_tasks_per_child=4) as p:
        for x in as_completed([p.submit(one, j) for j in J]):
            f.write(json.dumps(x.result()) + "\n")
            f.flush()
