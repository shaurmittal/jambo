import json,os
from statistics import mean,median as m
from math import log,exp
import random
N=os.environ['N']+'/'
def rd(f): return [r for l in open(N+f+'.jsonl') for r in [json.loads(l)] if 'y' in r and not r['new']]
for name,R in (('leak',rd('leak')),('moves_on old+fresh',rd('mo-same')+rd('mo-on'))):
    O=[r for r in R if r['shut'] is None]; print(name,'open',len(O))
    for what,f in (('sales',lambda c:c['paid']),('visits',lambda c:c['visits']),('asked/visit',lambda c:c['asked']/c['visits']),('first/asked',lambda c:c['got_first']/c['asked']),('sizes there',lambda c:c['sizes_there']/c['looks']),('stock cost',lambda c:c['stock_cost']/c['days'])):
        out=[]
        for a in (0,1,2):
            v=[log(f(r['y'][str(a+1)])/f(r['y'][str(a)])) for r in O]; rng=random.Random(1); b=sorted(mean(rng.choices(v,k=len(v))) for _ in range(2000)); out.append('year %d/%d middle %.2f mean %.2f (%.2f-%.2f) fell in %d'%(a+2,a+1,exp(m(v)),exp(mean(v)),exp(b[50]),exp(b[1949]),sum(x<0 for x in v)))
        print('  %-12s'%what,' | '.join(out))
