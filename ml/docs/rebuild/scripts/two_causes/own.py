"""the world's part and the shop's own part of every fall, older open shops, moves_on. Rules alone against what happened"""
import json,os
from dataclasses import replace
from datetime import timedelta as T
from math import log,exp
from statistics import mean,median as m
from concurrent.futures import ProcessPoolExecutor as P
from jambo_ml.simulate.audit.paired import FIRST_DAY as F, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.clock import business_days
def one(r):
    s=world_store(r['seed'],r['i'],F,1456,replace(REBUILT,moves_on=True)); d=s.demand; e=[0.]*4; v=[0]*4; a=[0]*4; od=[0]*4
    for n,day in enumerate(business_days(s.store,F,1456)):
        if day.day in s.closed_days: continue
        y=min(3,(day.day-F).days//364); e[y]+=sum(d._traffic(day)); od[y]+=1
        if n%7==int(n/7)%7: q=d.requests_for(day,{}); v[y]+=q.visits; a[y]+=len(q.requests)
    return r['seed'],r['i'],e,[x/z for x,z in zip(a,v)],r['y']
if __name__=='__main__':
    N=os.environ['N']+'/'; R=[x for f in('mo-same','mo-on') for l in open(N+f+'.jsonl') for x in [json.loads(l)] if 'y' in x and not x['new'] and x['shut'] is None and x['y']['0']['visits']<60000]
    with P(4) as p: O=list(p.map(one,R))
    Z=[]
    for sd,i,e,a,y in O:
        c=[y[str(k)] for k in range(4)]; row=[]
        for k in(1,2,3):
            L=lambda f:log(f(c[k])/f(c[0])); w=log(e[k]/e[0]); ask=log(a[k]/a[0]); vis=L(lambda q:q['visits'])
            row.append({'street':w,'visits, own':vis-w,'ask, rules':ask,'ask, own':L(lambda q:q['asked']/q['visits'])-ask,'got/ask':L(lambda q:q['pairs']/q['asked']),'price':L(lambda q:q['paid']/q['pairs']),'sales':L(lambda q:q['paid'])})
        Z.append(row); print(sd,i,' || '.join(' '.join('%+.2f'%v for v in x.values()) for x in row))
    print('open shops',len(Z))
    for k in Z[0][0]: print('%-12s'%k,' | '.join('year %d: mean %+.3f middle %+.3f'%(y+2,mean(z[y][k] for z in Z),m(z[y][k] for z in Z)) for y in range(3)))
