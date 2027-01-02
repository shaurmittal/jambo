"""python shelf2.py OUT days procs opts seed:i,... : each quarter, every shoe of the range: is it there, in how many sizes, how old, how wanted, what money lies in it, and why it is not refilled"""
import sys,json
from collections import defaultdict,Counter
from dataclasses import replace
from datetime import timedelta as T
from concurrent.futures import ProcessPoolExecutor as P, as_completed
from jambo_ml.simulate.audit.paired import FIRST_DAY as F, run_stores, world_store
from jambo_ml.simulate.audit.dice import REBUILT
def one(j):
    sd,i,days,opts=j; s=world_store(sd,i,F,days,replace(REBUILT,**opts)); b=s.back_office; kinds=s.demand.goods.kinds; d=s.demand
    shoe={v.variant_id:(v.style_id,v.color) for v in s.variants}; launch={shoe[v.variant_id]:v.launch_day for v in s.variants}; cost={v.variant_id:v.cost_cents for v in s.variants}
    ((o,h),)=run_stores(run_id='p',scenarios=[s]); last=max(r.day for r in h.traffic); drop={}
    for r in h.range_drops: drop.setdefault((r.style_id,r.color),r.day)
    marks=[F+T(91*q+45) for q in range(days//91) if F+T(91*q+45)<=last]; M=set(marks); inv=defaultdict(dict); qi=lambda x:(x-F).days//91
    for r in h.balances:
        if r.day in M and r.physical_units>0: inv[r.day][r.variant_id]=r.physical_units
    sold=defaultdict(Counter); got=defaultdict(Counter); n=Counter(shoe[v] for v in {r.variant_id for r in o.catalog})
    for r in o.sales: sold[qi(r.day)][shoe[r.variant_id]]+=r.units
    for r in o.receipts:
        got[qi(r.day)][shoe[r.variant_id]]+=r.received_units
    out=[]
    for m in marks:
        q=qi(m); U=Counter(); C=Counter(); Z=Counter()
        for v,u in inv[m].items(): U[shoe[v]]+=u; C[shoe[v]]+=u*cost[v]; Z[shoe[v]]+=1
        left=d._left(m); g=defaultdict(lambda:[0,0,0.,0,0,0]) # shoes, units, cost, sold, got, sizes share
        for k in launch:
            if launch[k]>m: continue
            fresh=left.get(k,1.0); kind='year' if kinds[k[0]]=='all_year' else 'season'
            st='let go' if k in drop and drop[k]<=m else 'in range'; w='worn' if fresh<.6 else 'fresh'; x=g[f"{kind} {w} {st} {'there' if U[k] else 'empty'}"]
            x[0]+=1;x[1]+=U[k];x[2]+=C[k]/100;x[3]+=sold[q][k];x[4]+=got[q][k];x[5]+=Z[k]/max(1,n[k])
        out.append({a:[round(z,1) for z in b] for a,b in g.items()})
    return {'seed':sd,'i':i,'q':out}
if __name__=='__main__':
    out,days,pr,opts=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),json.loads(sys.argv[4]); J=[(int(a),int(b),days,opts) for a,b in (x.split(':') for x in sys.argv[5].split(','))]
    with P(pr,max_tasks_per_child=1) as p, open(out,'w') as f:
        for x in as_completed([p.submit(one,j) for j in J]):
            try: r=x.result()
            except Exception as e: r={'error':repr(e)}
            f.write(json.dumps(r)+'\n'); f.flush()
