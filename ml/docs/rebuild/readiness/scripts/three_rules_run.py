# ruff: noqa
"""One shop, one arm: SEED INDEX DAYS OUT [setting=value ...]. Writes a pickle of plain numbers."""
import sys,time,pickle,resource
from collections import Counter,defaultdict
from datetime import date
from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.audit.paired import options_with
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.new_openings import is_new_opening
from jambo_ml.simulate.world.catalog_habits import catalog_habits
from jambo_ml.simulate.world.settled_stock import SOLD_OF_ASKED,settled_weeks
from jambo_ml.simulate import assembly
from types import SimpleNamespace
seed,i,days=map(int,sys.argv[1:4]); t=time.time(); F=date(2026,1,5)
opt=options_with(sys.argv[5:],REBUILT)
sc=world_store(seed,i,F,days,opt); s=sc.store.store_id; r0=sc.source["resolved"]
plan=sc.back_office.planned_goods_cents
d=assembly._demand_habits(seed,SimpleNamespace(store_id=s),options_with([],REBUILT))
h0=catalog_habits(seed,s,appeal_spread=d.appeal_spread,many_suppliers=True)
((o,h),)=run_stores(run_id="x",scenarios=[sc]); Y=days//364
n=lambda x:(x-F).days; y=lambda x:n(x)//364
cost={r.variant_id:r.cost_cents for r in o.catalog}
taken,sold,units,came=Counter(),Counter(),Counter(),Counter()
for r in o.postings:
    if r.kind=="sale": taken[y(r.day)]+=r.cents
for r in o.sales: sold[y(r.day)]+=r.units*cost[r.variant_id]; units[y(r.day)]+=r.units
stock,pairs=Counter(),Counter(); there=defaultdict(Counter); gone=defaultdict(Counter)
for r in h.balances:
    k=n(r.day); there[k//364][r.variant_id]+=1; gone[k//364][r.variant_id]+=r.physical_units<=0
    if k%14==0 or k%364==363: stock[k]+=max(0,r.physical_units)*cost[r.variant_id]; pairs[k]+=max(0,r.physical_units)
asked=defaultdict(Counter); met=defaultdict(Counter)
import itertools
for r in h.outcomes:
    if not r.first_ask: continue
    k=(r.at.date()-F).days//364; asked[k][r.first_choice]+=1; met[k][r.first_choice]+=r.fulfilled_variant==r.first_choice
shut=[n(r.day) for r in h.closings]
pickle.dump(dict(seed=seed,i=i,store=s,new=is_new_opening(seed,s),arm=sys.argv[5:],requests=r0["weekly_requests"],styles=r0["styles"],
 meant=settled_weeks(h0.cover_weeks,of_sales=True)/SOLD_OF_ASKED,plan=plan,shut=shut[0] if shut else None,
 taken=dict(taken),sold=dict(sold),units=dict(units),stock=dict(stock),pairs=dict(pairs),there={k:dict(v) for k,v in there.items()},gone={k:dict(v) for k,v in gone.items()},
 asked={k:dict(v) for k,v in asked.items()},met={k:dict(v) for k,v in met.items()},secs=time.time()-t,gb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6),open(sys.argv[4],"wb"))
