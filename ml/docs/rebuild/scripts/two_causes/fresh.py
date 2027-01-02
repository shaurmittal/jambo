"""fresh.py FILE: sales, visits, asks, pairs, price by year against year one, each shop's own world divided out"""
import json,sys,random
from math import log,exp
from statistics import mean,median as m
from concurrent.futures import ProcessPoolExecutor as P
from dataclasses import replace
from jambo_ml.simulate.audit.paired import FIRST_DAY as F, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.clock import business_days
def w(k):
    s=world_store(k[0],k[1],F,1456,replace(REBUILT,moves_on=True,old_street=True)); t=[0.]*4
    for n,d in enumerate(business_days(s.store,F,1456)):
        if d.day not in s.closed_days and n%3==0: t[min(3,(d.day-F).days//364)]+=sum(s.demand._traffic(d))
    return [log(x/t[0]) for x in t]
if __name__=='__main__':
    R=[json.loads(l) for l in open(sys.argv[1])]; E=[r for r in R if 'y' not in r]; R=[r for r in R if 'y' in r]
    print('shops',len(R),'without result',len(E),'new',sum(r['new'] for r in R),'closed by year',[sum(r['shut'] is not None and r['shut']//364==y for r in R) for y in range(4)])
    O=[r for r in R if not r['new'] and r['shut'] is None]; print('open to the end',len(O),'keys',sorted(O[0]['y']['0']))
    with P(7) as p: W=list(p.map(w,[(r['seed'],r['i']) for r in O]))
    g=lambda r,c,y:r['y'][str(y)].get(c,0)
    def L(f): return [[log(f(r,y)/f(r,0)) for y in range(4)] for r in O]
    S=L(lambda r,y:g(r,'paid',y)); V=L(lambda r,y:g(r,'visits',y)); A=L(lambda r,y:g(r,'asked',y)/g(r,'visits',y)); B=L(lambda r,y:g(r,'paid',y)/g(r,'asked',y))
    def show(n,X):
        o=[]
        for y in(1,2,3):
            x=[q[y] for q in X]; b=sorted(mean(random.Random(i).choices(x,k=len(x))) for i in range(2000)); o.append('%.2f [%.2f %.2f] mid %.2f'%(exp(mean(x)),exp(b[50]),exp(b[1949]),exp(m(x))))
        print('%-26s'%n,' | '.join(o))
    sub=lambda X,Y:[[a-b for a,b in zip(x,y)] for x,y in zip(X,Y)]
    show('sales',S); show('its world (visitors)',W); show('sales, world divided out',sub(S,W)); show('visits, world divided out',sub(V,W)); show('who asks',A); show('dollars per ask',B)
