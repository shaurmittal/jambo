"""what people wish for over four years by the rules alone, nothing dropped, nothing sold out"""
import sys,json
from collections import defaultdict
from dataclasses import replace
from datetime import timedelta as T
from statistics import mean,median as m
from concurrent.futures import ProcessPoolExecutor as P
from jambo_ml.simulate.audit.paired import FIRST_DAY as F, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.world.new_openings import is_new_opening
def one(k):
    s=world_store(k[0],k[1],F,1456,replace(REBUILT,moves_on=True,lasting_loss=True)); st=s.store
    if is_new_opening(k[0],st.store_id) or len(s.variants)>9000: return None
    o=[[0,0,0,0] for _ in range(4)]; L={}
    for v in s.variants: L[v.style_id,v.color]=max(v.launch_day,F)
    of={v.variant_id:(v.style_id,v.color) for v in s.variants}
    for d in business_days(st,F,1456)[3::13]:
        y=min(3,(d.day-F).days//364); q=s.demand.requests_for(d,{}); o[y][0]+=q.visits; o[y][1]+=len(q.requests); o[y][2]+=sum(L[of[r.first_choice]]<=F+T(1) for r in q.requests); o[y][3]+=1
    return k,o,[sum(a<=F+T(364*y+182) for a in L.values()) for y in range(4)]
if __name__=='__main__':
    K=[(a,i) for a in (8303,8311,8317,6101,6202,6303,6404,6505) for i in range(3)]
    with P(3) as p: R=[r for r in p.map(one,K) if r]
    for k,o,n in R: print(k,'visits',['%.2f'%(o[y][0]/o[y][3]/(o[0][0]/o[0][3])) for y in range(4)],'wish/visit',['%.3f'%(o[y][1]/o[y][0]) for y in range(4)],'old shoes share',['%.2f'%(o[y][2]/max(1,o[y][1])) for y in range(4)],'listed',n)
    for t,i in(('visits',0),): print('visits mid',['%.2f'%m(o[y][0]/o[y][3]/(o[0][0]/o[0][3]) for _,o,_ in R) for y in range(4)],'wish/visit mid against year 1',['%.2f'%m(o[y][1]/o[y][0]/(o[0][1]/o[0][0]) for _,o,_ in R) for y in range(4)],len(R))
