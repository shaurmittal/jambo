# ruff: noqa
"""python years.py OUT days procs seeds shops : stock by age, and where the money of a shop went (the founder's tests 1 and 3)."""
import sys,json
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor,as_completed
from datetime import timedelta
from jambo_ml.simulate.audit.paired import FIRST_DAY, run_stores, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.world.new_openings import is_new_opening
def what(p):
    a=p.reference.split('/'); h=a[0]
    return p.kind+':'+('sale' if p.kind in('sale','refund') else 'goods' if h.startswith(('supplier','wholesaler')) else '/'.join(a[:2]))
def one(j):
    sd,i,days=j; s=world_store(sd,i,FIRST_DAY,days,REBUILT)
    pairs=sum(s.opening_units.values()) if hasattr(s.opening_units,'values') else sum(s.opening_units)
    if pairs>2500: return None
    ((o,h),)=run_stores(run_id='p',scenarios=[s])
    shut=min([c.day for c in h.closings],default=None); last=shut or FIRST_DAY+timedelta(days=days-1)
    cost={r.variant_id:r.cost_cents for r in o.catalog}; run=defaultdict(list)
    for r in o.catalog: run[r.style_id,r.color].append(r.variant_id)
    sold=defaultdict(list); came=defaultdict(list); flow=defaultdict(Counter); q=lambda d:(d-FIRST_DAY).days//182
    for r in o.sales:
        sold[r.variant_id].append((r.day,r.units))
        if r.day<=last: flow[q(r.day)]['cogs']+=r.units*cost[r.variant_id]; flow[q(r.day)]['units']+=r.units
    for r in o.receipts:
        if r.received_units: came[r.variant_id].append(r.day)
        if r.day<=last: flow[q(r.day)]['came_cost']+=r.received_units*cost[r.variant_id]
    for p in o.postings:
        if p.day<=last: flow[q(p.day)][what(p)]+=p.cents
    cash={c.day:c for c in o.cash}; marks=[x for x in(0,91,182,364,546,728,910,1091) if FIRST_DAY+timedelta(days=x)<=last]+[(last-FIRST_DAY).days]
    want={FIRST_DAY+timedelta(days=x):x for x in marks}; have=defaultdict(dict)
    for b in h.balances:
        if b.day in want: have[want[b.day]][b.variant_id]=max(0,b.physical_units)
    at=[]
    for x in sorted(set(marks)):
        d=FIRST_DAY+timedelta(days=x); u=have[x]; g=Counter(); since=d-timedelta(days=180)
        for item,vs in run.items():
            there=sum(1 for v in vs if u.get(v,0)>0)
            for v in vs:
                n=u.get(v,0)
                if not n: continue
                old=x>=180 and not any(since<t<=d for t,_ in sold[v]) and not any(since<t<=d for t in came[v])
                kind='old' if old else 'broken' if there<len(vs)/2 else 'whole'
                g[kind]+=n; g[kind+'_c']+=n*cost[v]
        r90=sum(n*cost[v] for v,l in sold.items() for t,n in l if d-timedelta(days=91)<t<=d)
        c=cash.get(d); at.append({'day':x,**g,'sold_13w_c':r90,'cash':c and c.cash_cents,'owes':c and c.payable_cents})
    return {'seed':sd,'i':i,'new':is_new_opening(sd,s.store.store_id),'shut':shut and (shut-FIRST_DAY).days,'why':[str(c)[:400] for c in h.closings],'open_c':sum(b.physical_units*cost[b.variant_id] for b in h.opening_balances),'at':at,'flow':{k:dict(v) for k,v in flow.items()}}
if __name__=='__main__':
    out,days,pr=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); J=[(s,i,days) for s in map(int,sys.argv[4].split(',')) for i in range(int(sys.argv[5]))]
    with ProcessPoolExecutor(pr,max_tasks_per_child=1) as p, open(out,'w') as f:
        for x in as_completed([p.submit(one,j) for j in J]):
            try: r=x.result()
            except Exception as e: f.write(json.dumps({'error':repr(e)})+'\n'); f.flush(); continue
            if r: f.write(json.dumps(r)+'\n'); f.flush()
