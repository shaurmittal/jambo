"""rules alone: how many ask, and what the range is worth, four years, older shops, with and without older_range"""
import sys
from dataclasses import replace
from datetime import timedelta as T
from statistics import mean,median as m
from concurrent.futures import ProcessPoolExecutor as P
from jambo_ml.simulate.audit.paired import FIRST_DAY as F, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.world.new_openings import is_new_opening
from jambo_ml.simulate.world.business import business
def one(k):
    if is_new_opening(k[0],business(k[0],k[1]).store_id): return None
    out=[]
    for on in(False,True):
        s=world_store(k[0],k[1],F,1456,replace(REBUILT,moves_on=True,older_range=on)); d=s.demand; w=s.store.size_weights
        if len(s.variants)>7000: return None
        rng=[mean(sum(a*b for a,b in zip(w,d.range_on(F+T(364*y+14+28*q))))/sum(a*b for a,b in zip(w,d.opening)) for q in range(13)) for y in range(4)]
        v=[0]*4;r=[0]*4
        for day in business_days(s.store,F,1456)[2::11]:
            y=min(3,(day.day-F).days//364); q=d.requests_for(day,{}); v[y]+=q.visits; r[y]+=len(q.requests)
        out.append((rng,[a/b for a,b in zip(r,v)],len(s.source['resolved'].get('older_range',{})),sum(1 for _ in {(x.style_id,x.color) for x in s.variants if x.launch_day<=F})))
    return k,out
if __name__=='__main__':
    K=[(a,i) for a in range(9701,9701+int(sys.argv[1])) for i in range(2)]
    with P(3) as p: R=[x for x in p.map(one,K) if x]
    print('older shops',len(R),'| old shoes of the first day, share',['%.2f'%q for q in (m(o[1][2]/o[1][3] for _,o in R),min(o[1][2]/o[1][3] for _,o in R),max(o[1][2]/o[1][3] for _,o in R))])
    for j,n in((0,'off'),(1,'on')):
        print(n,'range against first day: middle',['%.2f'%m(o[j][0][y] for _,o in R) for y in range(4)],'| ask against year 1: middle',['%.3f'%m(o[j][1][y]/o[j][1][0] for _,o in R) for y in range(4)],'mean',['%.3f'%mean(o[j][1][y]/o[j][1][0] for _,o in R) for y in range(4)],'| above 1.10 in year 4:',sum(o[j][1][3]/o[j][1][0]>1.1 for _,o in R),'below .9:',sum(o[j][1][3]/o[j][1][0]<.9 for _,o in R))
    print('year one, on against off: middle %.3f'%m(o[1][1][0]/o[0][1][0] for _,o in R))
