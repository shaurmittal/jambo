"""python why.py OUT days procs opts seed:index,... : what leaves the range, who let it go, and how wanted it was"""
import sys,json
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor,as_completed
from dataclasses import replace
from datetime import timedelta as T
from jambo_ml.simulate.audit.paired import FIRST_DAY as F, run_stores, world_store
from jambo_ml.simulate.audit.dice import REBUILT
def one(j):
    sd,i,days,opts=j; s=world_store(sd,i,F,days,replace(REBUILT,**opts)); kinds=s.demand.goods.kinds
    ((o,h),)=run_stores(run_id='p',scenarios=[s]); cat={r.variant_id:r for r in o.catalog}; it={v:(r.style_id,r.color) for v,r in cat.items()}
    n=Counter(it.values()); last=max(r.day for r in h.traffic); launch={}
    for v in s.variants: launch[v.style_id,v.color]=max(v.launch_day,F)
    want=defaultdict(Counter); wish={r.event_id:r.wanted for r in h.not_on_the_wall}
    for r in h.outcomes:
        if r.first_ask: wish.setdefault(r.event_id,r.first_choice)
    at={r.event_id:r.at.date() for r in h.not_on_the_wall}|{r.event_id:r.at.date() for r in h.outcomes}
    for e,v in wish.items(): want[it[v]][at[e]]+=1
    there=defaultdict(Counter)
    for b in h.balances:
        if b.physical_units>0: there[it[b.variant_id]][b.day]+=1
    sold=defaultdict(Counter)
    for r in o.sales: sold[it[r.variant_id]][r.day]+=r.units
    drop={}
    for r in h.range_drops: drop.setdefault((r.style_id,r.color),r.day)
    W=lambda c,a,b:sum(x for d,x in c.items() if a<=d<b)
    rows=[]
    for k,d in launch.items():
        if d>last: continue
        g=drop.get(k); r={'kind':kinds[k[0]],'came':(d-F).days,'drop':g and (g-F).days}
        if g:
            a=max(d,g-T(91)); m=max(1,(g-a).days); live=[x for x in launch if launch[x]<=a and not (drop.get(x) and drop[x]<g)]
            w=W(want[k],a,g)/m; r|={'wish':w,'rank':sum(W(want[x],a,g)/m<w for x in live)/max(1,len(live)),'rank_sold':sum(W(sold[x],a,g)<W(sold[k],a,g) for x in live)/max(1,len(live)),'sizes':sum(there[k][a+T(q)] for q in range(m))/m/n[k],'gone_days':sum(not there[k][a+T(q)] for q in range(m))/m,'sizes_now':there[k][g]/n[k]}
        rows.append(r)
    return {'seed':sd,'i':i,'days':(last-F).days,'items':rows,'rule':s.source['resolved']['range_drops'],'live':[sum(launch[x]<=F+T(q) and not (drop.get(x) and drop[x]<=F+T(q)) for x in launch) for q in range(0,(last-F).days,91)]}
if __name__=='__main__':
    out,days,pr,opts=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),json.loads(sys.argv[4]); J=[(int(a),int(b),days,opts) for a,b in (x.split(':') for x in sys.argv[5].split(','))]
    with ProcessPoolExecutor(pr,max_tasks_per_child=1) as p, open(out,'w') as f:
        for x in as_completed([p.submit(one,j) for j in J]):
            try: r=x.result()
            except Exception as e: r={'error':repr(e)}
            f.write(json.dumps(r)+'\n'); f.flush()
