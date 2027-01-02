# ruff: noqa
# S is the folder with the runs it reads. It has to be set.
"""SEED INDEX KIND OUT [DAYS]: one shop over two years with its second winter made full or without snow."""
import sys,time,pickle
from collections import Counter,defaultdict
from datetime import date
from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.audit.paired import options_with
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world import winters as W
seed,i=map(int,sys.argv[1:3]); kind=sys.argv[3]; days=int(sys.argv[5]) if len(sys.argv)>5 else 728
t=time.time(); F=date(2026,1,5); real=W.winter_of
def made(s,region,year):
    w=real(s,region,year)
    if year!=2026: return w
    return W.Winter(date(2026,11,18),0.2,w.more,w.less) if kind=="full" else W.Winter(date(2027,1,18),0.99,w.more,w.less)
W.winter_of=made
sc=world_store(seed,i,F,days,options_with(["place_year=true","winters=true"],REBUILT)); g=sc.demand.goods
((o,h),)=run_stores(run_id="x",scenarios=[sc])
kindof={r.variant_id:g.kinds.get(r.style_id,"all_year") for r in o.catalog}; cost={r.variant_id:r.cost_cents for r in o.catalog}
sold=defaultdict(Counter); paid=defaultdict(Counter); rows=defaultdict(list)
for r in o.sales:
    m=(r.day.year-2026)*12+r.day.month; sold[kindof[r.variant_id]][m]+=r.units; paid[kindof[r.variant_id]][m]+=r.paid_cents
    rows["sales"].append((r.day,repr(r)))
ordered=defaultdict(Counter)
for r in o.purchase_orders:
    d=r.day; m=(d.year-2026)*12+d.month
    ordered[kindof[r.variant_id]][m]+=r.units
    rows["orders"].append((d,repr(r)))
stock=defaultdict(Counter)
for r in h.balances:
    if r.day.day==1 or r.day in(date(2026,11,17),): stock[kindof[r.variant_id]][r.day]+=max(0,r.physical_units)
    rows["balances"].append((r.day,f"{r.variant_id}{r.physical_units}"))
post=Counter()
for r in o.postings: post[((r.day.year-2026)*12+r.day.month,r.kind)]+=r.cents; rows["postings"].append((r.day,repr(r)))
import hashlib
fp=defaultdict(dict)
for k,v in rows.items():
    by=defaultdict(list)
    for d,x in v: by[d].append(x)
    for d,x in by.items(): fp[k][d]=hashlib.md5("".join(sorted(x)).encode()).hexdigest()
pickle.dump(dict(seed=seed,i=i,kind=kind,sold=dict(sold),paid=dict(paid),ordered=dict(ordered),stock=dict(stock),post=dict(post),fp=dict(fp),shut=[c.day for c in h.closings],hard=g.hard,secs=time.time()-t),open(sys.argv[4],"wb"))
