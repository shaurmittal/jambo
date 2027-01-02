"""no shop run: each part of the world that moves visitors, and who asks, by year against year one; fresh older shops"""
import sys
from collections import defaultdict
from dataclasses import replace
from datetime import timedelta as T
from statistics import mean,median as m
from concurrent.futures import ProcessPoolExecutor as P
from jambo_ml.simulate.audit.paired import FIRST_DAY as F, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.world.new_openings import is_new_opening
from jambo_ml.simulate.world.business import business
PARTS={'street (lasting_loss)':{'loss':None},'economy':{'times':None},'neighbours':{'around':None}}
def one(k):
    if is_new_opening(k[0],business(k[0],k[1]).store_id): return None
    s=world_store(k[0],k[1],F,1456,replace(REBUILT,moves_on=True))
    d=s.demand
    if len(s.variants)>5000: return None
    off={n:replace(d,**w) for n,w in PARTS.items()}; none=replace(d,loss=None,times=None,around=None); t=defaultdict(lambda:[0.]*4); a=[0]*4; v=[0]*4
    for n,day in enumerate(business_days(s.store,F,1456)):
        if day.day in s.closed_days or n%3: continue
        y=min(3,(day.day-F).days//364); t['all'][y]+=sum(d._traffic(day)); t['the rest (calendar, drift)'][y]+=sum(none._traffic(day))
        for p,o in off.items(): t[p][y]+=sum(o._traffic(day))
        if n%12==0: q=d.requests_for(day,{}); v[y]+=q.visits; a[y]+=len(q.requests)
    g=lambda c:[x/c[0] for x in c]; A=g(t['all']); out={'visitors, all':A,'the rest (calendar, drift)':g(t['the rest (calendar, drift)'])}
    for p in off: out[p]=[x/y for x,y in zip(A,g(t[p]))]
    out['who asks']=g([x/y for x,y in zip(a,v)]); return out
if __name__=='__main__':
    K=[(a,i) for a in range(9801,9801+int(sys.argv[1])) for i in range(2)]
    with P(7) as p: R=[x for x in p.map(one,K) if x]
    print('older shops',len(R))
    for k in R[0]: print('%-28s'%k,'mean',' '.join('%.3f'%mean(r[k][y] for r in R) for y in(1,2,3)),'| middle',' '.join('%.3f'%m(r[k][y] for r in R) for y in(1,2,3)))
