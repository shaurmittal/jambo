import json,os
from statistics import median as m, mean
R=[json.loads(l) for l in open(os.environ['N']+'/tw.jsonl')]; X=[]
for r in sorted(R,key=lambda r:r.get('seed',0)):
    if 'error' in r: print(r); continue
    q=r['q']; yr=[q[a:a+4] for a in(0,4,8)]
    base=mean(sum(c.get(k,0) for k in('there','sold out or not yet','let go')) for c in yr[0])
    print(r['seed'],r['i'],'pull %.2f'%r['pull'])
    for k in('there','sold out or not yet','let go'): v=[100*mean(c.get(k,0) for c in y)/base for y in yr if y]; X.append((k,v)); print('   %-20s'%k,' '.join('%4.0f'%x for x in v))
    print('   all of it by quarter ',' '.join('%.0f'%(100*sum(v for k,v in c.items() if k!='n')/base) for c in q))
for k in('there','sold out or not yet','let go'): print('middle %-20s'%k,' '.join('%4.0f'%m(v[y] for kk,v in X if kk==k and len(v)>y) for y in range(3)))
