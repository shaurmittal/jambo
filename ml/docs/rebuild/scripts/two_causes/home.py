import json,os
from statistics import median as m
N=os.environ['N']+'/'
R=[r for f in('mo-same','mo-on') for l in open(N+f+'.jsonl') for r in [json.loads(l)] if 'y' in r and not r['new'] and r['shut'] is None]
g=lambda t,y:m(100*r['y'][str(y)].get(t,0)/(r['y'][str(y)]['visits']+r['y'][str(y)]['stayed_home']) for r in R)
print('of 100 who would come',len(R))
for t in('stayed_home','visits','not_served','walked_out','unspoken_wishes','asked','got_first','nothing','pairs'): print('%-16s'%t,' '.join('%5.1f'%g(t,y) for y in range(4)))
w=lambda r,y:r['y'][str(y)]['visits']+r['y'][str(y)]['stayed_home']
print('would come, against year 1',['%.2f'%m(w(r,y)/w(r,0) for r in R) for y in range(4)])
print('markdown, share on offer',['%.2f'%m(r['y'][str(y)]['on_offer']/max(1,r['y'][str(y)]['lines']) for r in R) for y in range(4)])
