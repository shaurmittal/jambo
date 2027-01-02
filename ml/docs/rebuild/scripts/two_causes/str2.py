import json,os
from datetime import timedelta as T
from math import log,exp
from statistics import mean,median as m
from jambo_ml.simulate.audit.paired import FIRST_DAY as F, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.world.old_street import people_by,changes
from jambo_ml.simulate.world.lasting_loss import lasting_loss,share_that_comes
N=os.environ['N']+'/'; rd=lambda f:{(r['seed'],r['i']):r for l in open(N+f+'.jsonl') for r in [json.loads(l)] if 'y' in r}
a,b=rd('mo-same'),rd('four'); Z=[]
for k in sorted(a):
    if a[k]['new'] or a[k]['shut'] is not None or b[k]['shut'] is not None: continue
    s=world_store(k[0],k[1],F,7,REBUILT).store.store_id; l=lasting_loss(k[0],s,F); D=[[F+T(364*y+14*q) for q in range(26)] for y in range(4)]
    old=[mean(share_that_comes(l,d) for d in y) for y in D]; new=[mean(people_by(k[0],s,F,d) for d in y) for y in D]
    sa,sb=[[x[k]['y'][str(y)]['paid']/x[k]['y']['0']['paid'] for y in range(4)] for x in (a,b)]
    Z.append(([sa[y]/(old[y]/old[0]) for y in range(4)],[sb[y]/(new[y]/new[0]) for y in range(4)],new,old))
    print(k,'street as was',['%.2f'%x for x in old],'now',['%.2f'%x for x in new],'sales was',['%.2f'%x for x in sa[1:]],'now',['%.2f'%x for x in sb[1:]])
for n,i in(('was',0),('now',1)): print('sales with the street divided out',n,['middle %.2f mean %.2f'%(m(z[i][y] for z in Z),mean(z[i][y] for z in Z)) for y in(1,2,3)])
print('street now mean',['%.2f'%mean(z[2][y] for z in Z) for y in range(4)],'was',['%.2f'%mean(z[3][y] for z in Z) for y in range(4)])
