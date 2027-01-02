"""books.py FILE HOW_MANY DAYS: what the first days' money went to, for each 100 dollars sold, by what the reference of each posting begins with"""
import json,re,sys
from collections import Counter
from dataclasses import replace
from concurrent.futures import ProcessPoolExecutor as P,as_completed
from jambo_ml.simulate.audit.paired import FIRST_DAY as F, run_stores, world_store
from jambo_ml.simulate.audit.dice import REBUILT
D=int(sys.argv[3])
def one(r):
    s=world_store(r['seed'],r['i'],F,D,replace(REBUILT,moves_on=True,old_street=True)); ((o,h),)=run_stores(run_id='p',scenarios=[s]); c=Counter()
    for p in o.postings:
        if p.day>=F: c[p.kind+':'+re.sub(r'[\d].*','',p.reference)[:22]]+=p.cents
    sold=sum(v for k,v in c.items() if k.startswith('sale'))
    return r['seed'],r['shut'],sold,{k:round(100*v/sold) for k,v in c.most_common(14)}
if __name__=='__main__':
    R=[r for l in open(sys.argv[1]) for r in [json.loads(l)] if 'y' in r and not r['new']]
    a=[r for r in R if r['shut'] and r['shut']>=364][:int(sys.argv[2])]; b=[r for r in R if r['shut'] is None][:int(sys.argv[2])]
    with P(7) as p:
        for f in as_completed([p.submit(one,r) for r in a+b]): s,sh,t,c=f.result(); print(s,'shut',sh,'sold %.0fk'%(t/1e5),c,flush=True)
