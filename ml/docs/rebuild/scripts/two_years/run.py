# ruff: noqa
"""Two years of whole shops with one thing changed. Measures only, and changes no rule.

From ml/, with the source on the path:

    python docs/rebuild/scripts/two_years/run.py OUT ARM,ARM SEED,SEED SHOPS [DAYS] [PROCESSES]

One JSON row a shop and arm goes to OUT, in half-years of 182 days. Jobs that OUT has already are left
out. ONLY=7-1,42-2 in the environment keeps to those shops (seed-number). Never commit OUT.

base       as REBUILT has it
later      the same shops begun 364 days later, for 364 days
cash       every evening the bank is filled up to the opening cash and all that is owed
oracle     the buyer sees what people first asked for in place of what sold
exact      nothing stolen or broken, no mistakes in the records
nopay      owners take no money out
ageless    a shoe never loses appeal by age: none of Goods._age, carry_over, next_versions
ageonly, nocarry, nonext      one of the three is off
onlynext, onlycarry           two are off, and this one is left
"""

import os, sys, json, dataclasses, time
from collections import Counter, defaultdict
from dataclasses import replace
from datetime import date, timedelta
from concurrent.futures import ProcessPoolExecutor, as_completed
import jambo_ml.simulate.assembly_back_office as bo, jambo_ml.simulate.core.store_run as sr
from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.scorecard import InMemory, scorecard
from jambo_ml.simulate.world.costs_of_sales import is_new_opening
from jambo_ml.simulate.world.finance import Posting

D0 = date(2026, 1, 5)
H = 182
EXACT = dict(
    shrinkage=False, receipt_errors=False, late_entries=False, wrong_rings=False, wrong_boxes=False
)
E0, L0, R0 = bo.WorldBackOffice.evening, bo.WorldBackOffice._line, sr.RequestOutcome
WANT = defaultdict(Counter)
GIVEN = [0]


def evening(self, day, visible):
    need = self.opening_cash + self.book.due_through(date.max) - self.book.cash_cents
    if need > 0:
        n = f"test/cash/{day.day}"
        self.book.post(Posting(n, self.store_id, self.currency, day.day, "sale", n, need))
        GIVEN[0] += need
    return E0(self, day, visible)


def outcome(**k):
    if sr.is_first_ask(k["event_id"]):
        WANT[k["first_choice"]][k["at"].date()] += 1
    return R0(**k)


def line(self, row, today, visible, *a, **k):
    l = L0(self, row, today, visible, *a, **k)
    v = l.visible
    since = self._look_back_from(today)
    asked = sum(n for d, n in WANT[row.variant_id].items() if d >= since)
    days = min(v.look_back_days, (today - max(self.first_day, row.launch)).days + 1)
    return replace(l, visible=replace(v, sold_28d=asked, in_stock_days_28d=max(1, days)))


from jambo_ml.simulate.world.goods import Goods

A0 = Goods._age
AGELESS = dict(carry_over=False, next_versions=False)


def one(j):
    arm, s, i, days = j
    t = time.time()
    WANT.clear()
    GIVEN[0] = 0
    bo.WorldBackOffice.evening = evening if arm == "cash" else E0
    bo.WorldBackOffice._line = line if arm == "oracle" else L0
    sr.RequestOutcome = outcome if arm == "oracle" else R0
    Goods._age = (
        (lambda self, item, today: 1.0)
        if arm in ("ageless", "ageonly", "onlynext", "onlycarry")
        else A0
    )
    first = D0 + timedelta(364) if arm == "later" else D0
    sc = world_store(
        s,
        i,
        first,
        days,
        replace(
            REBUILT,
            **(
                EXACT
                if arm == "exact"
                else AGELESS
                if arm == "ageless"
                else dict(carry_over=False)
                if arm in ("nocarry", "onlynext")
                else dict(next_versions=False)
                if arm in ("nonext", "onlycarry")
                else dict(owner_pay=False)
                if arm == "nopay"
                else {}
            ),
        ),
    )
    ((o, h),) = run_stores(run_id="two", scenarios=[sc])
    st = sc.store
    half = lambda d: min((d - first).days // H, days // H - 1)
    n = days // H
    c = [Counter() for _ in range(n)]
    item = {r.variant_id: (r.style_id, r.color) for r in o.catalog}
    cost = {r.variant_id: r.cost_cents for r in o.catalog}
    for r in h.traffic:
        c[half(r.day)]["visits"] += r.visits
    for r in h.outcomes:
        if r.first_ask:
            k = c[half(r.at.date())]
            k["asked"] += 1
            k["found"] += r.fulfilled_variant == r.first_choice
            k["nothing"] += r.fulfilled_variant is None
    for r in h.not_on_the_wall:
        c[half(r.at.date())]["not_on_wall"] += 1
    for r in h.not_served:
        c[half(r.at.date())]["not_served"] += 1
    for r in getattr(h, "walked_out", ()):
        c[half(r.at.date())]["walked_out"] += 1
    for r in o.sales:
        k = c[half(r.day)]
        k["sold"] += r.units
        k["sales_c"] += r.paid_cents
        k["offer"] += r.discount_bps > 0
        k["sold_cost"] += r.units * cost[r.variant_id]
    for r in o.purchase_orders:
        k = c[half(r.day)]
        k["ordered"] += r.units
        k["ordered_c"] += r.units * r.unit_cost_cents
    for r in o.receipts:
        c[half(r.day)]["received"] += r.received_units
    for r in h.stock_losses if hasattr(h, "stock_losses") else ():
        c[half(r.day)]["lost"] += r.units
    for r in h.receipt_errors:
        c[half(r.at.date())]["typed_wrong"] += r.true_units - r.typed_units
    for r in h.return_reasons:
        c[half(r.at.date())]["back_" + r.reason] += 1
    for r in h.losses:
        k = c[half(r.day)]
        k["lost"] += r.units
        k["lost_c"] += r.units * cost[r.variant_id]
    for r in o.returns:
        k = c[half(r.at.date() if not hasattr(r, "day") else r.day)]
        k["back"] += getattr(r, "units", 1)
        k["back_c"] += getattr(r, "units", 1) * cost[r.variant_id]
    for r in o.sales:
        if 0 < r.discount_bps < 10000:
            c[half(r.day)]["given_off_c"] += round(
                r.paid_cents * r.discount_bps / (10000 - r.discount_bps)
            )
    started = {x.variant_id: x.launch_day for x in o.catalog}
    for r in o.sales:
        c[half(r.day)]["sold_new"] += r.units * (started[r.variant_id] > first)
    for r in h.clearances:
        k = c[half(r.day)]
        k["cleared"] += r.units
        k["cleared_c"] += r.units * cost[r.variant_id]
    for r in h.range_drops:
        c[half(r.day)]["dropped_items"] += 1
    for r in {item[x.variant_id]: x.launch_day for x in o.catalog}.values():
        if first < r < first + timedelta(days):
            c[half(r)]["new_items"] += 1
    for r in o.postings:
        who = r.reference.split("/")[0]
        who = (
            who
            if who in ("landlord", "staff", "bank", "owner")
            else (
                "goods"
                if "/receipt/" in r.reference
                else ("till" if r.kind in ("sale", "refund") else "other")
            )
        )
        c[half(r.day)][f"p_{r.kind}_{who}"] += r.cents
    last = {r.day for r in o.store_days}
    last = max(last)
    lastsale = {}
    sb = defaultdict(list)
    for r in o.sales:
        sb[r.variant_id].append(r.day)
    ends = {
        min(first + timedelta(H * (q + 1) - 1), last): q
        for q in range(n)
        if first + timedelta(H * q) <= last
    }
    opening = Counter()
    for r in h.opening_balances:
        opening["units"] += r.physical_units
        opening["cents"] += r.physical_units * cost[r.variant_id]
    mid = defaultdict(list)
    for r in h.balances:
        if r.day in ends and r.physical_units:
            k = c[ends[r.day]]
            k["end_units"] += r.physical_units
            k["end_c"] += r.physical_units * cost[r.variant_id]
            k["end_new_units"] += r.physical_units * (started[r.variant_id] > first)
    for r in h.balances:
        k = (r.day - first).days
        if k % 7 == 6:
            if r.physical_units > 0:
                mid[r.day].append((r.variant_id, r.physical_units))
    for d, rows in mid.items():
        k = c[half(d)]
        k["w"] += 1
        k["stock_w"] += sum(u for _, u in rows)
        k["items_w"] += len({item[v] for v, _ in rows})
        k["sizes_w"] += len(rows)
        k["stock_c_w"] += sum(u * cost[v] for v, u in rows)
        k["dead_w"] += sum(
            u for v, u in rows if not any(d - timedelta(90) < x <= d for x in sb.get(v, ()))
        )
    for r in o.cash:
        if r.day in ends:
            c[ends[r.day]]["cash_end"] = r.cash_cents
            c[ends[r.day]]["owed_end"] = r.payable_cents
    # What is owed past its day on the last evening of each half, and since when the oldest.
    for d, q in ends.items():
        left = {}
        due = {}
        for r in o.postings:
            if r.day > d:
                continue
            if r.kind == "invoice":
                left[r.reference] = left.get(r.reference, 0) + r.cents
                due[r.reference] = r.due_day
            elif r.kind in ("payment", "credit") and r.reference in left:
                left[r.reference] -= r.cents
        old = [(n, (d - due[k]).days) for k, n in left.items() if n > 0 and due[k] < d]
        c[q]["late_end"] = sum(n for n, _ in old)
        c[q]["late60_end"] = sum(n for n, x in old if x > 60)
        c[q]["late_days"] = max([x for _, x in old], default=0)
    (card,) = scorecard(InMemory(o, h, sc.source["resolved"])).to_dicts()
    return dict(
        arm=arm,
        seed=s,
        i=i,
        new=is_new_opening(s, st.store_id),
        days=(last - first).days + 1,
        closed=len(h.closings) > 0,
        given=GIVEN[0],
        open_cash=sc.source["resolved"]["opening_cash_cents"],
        opening=opening,
        halves=c,
        earned26=card["result_26w_cents"],
        secs=round(time.time() - t),
    )


if __name__ == "__main__":
    out, arms, seeds, shops = sys.argv[1:5]
    days = int(sys.argv[5]) if len(sys.argv) > 5 else 728
    jobs = [
        (a, int(s), i, 364 if a == "later" else days)
        for a in arms.split(",")
        for i in range(int(shops))
        for s in seeds.split(",")
    ]
    done = set()
    if os.path.exists(out):
        done = {(r["arm"], r["seed"], r["i"]) for r in map(json.loads, open(out)) if "arm" in r}
    jobs = [
        j
        for j in jobs
        if j[:3] not in done
        and (not os.environ.get("ONLY") or f"{j[1]}-{j[2]}" in os.environ["ONLY"].split(","))
    ]
    with (
        open(out, "a") as f,
        ProcessPoolExecutor(
            int(sys.argv[6]) if len(sys.argv) > 6 else 4, max_tasks_per_child=4
        ) as p,
    ):
        fs = {p.submit(one, j): j for j in jobs}
        for x in as_completed(fs):
            try:
                f.write(json.dumps(x.result()) + "\n")
            except Exception as e:
                f.write(json.dumps(dict(job=fs[x], error=repr(e)[:500])) + "\n")
            f.flush()
