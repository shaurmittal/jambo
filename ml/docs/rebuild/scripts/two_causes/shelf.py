import json,os
from math import log
from statistics import mean,median as m
R=[json.loads(l) for l in open(os.environ['N']+'/mo-same.jsonl')]; R=[r for r in R if 'y' in r and r['shut'] is None and not r['new']]
def q(r,f): return f(r['y']['3'])/f(r['y']['0'])
C={'sales':lambda c:c['paid'],'visits':lambda c:c['visits'],'asked/visit':lambda c:c['asked']/c['visits'],'first/asked':lambda c:c['got_first']/c['asked'],'pairs/first':lambda c:c['pairs']/c['got_first'],'price':lambda c:c['paid']/c['pairs'],'styles':lambda c:c['styles_there']/c['looks'],'sizes there':lambda c:c['sizes_there']/c['looks'],'sizes/style':lambda c:c['sizes_there']/c['styles_there'],'stock pairs':lambda c:c['stock_pairs']/c['days'],'stock cost':lambda c:c['stock_cost']/c['days'],'pairs/size':lambda c:c['stock_pairs']/c['days']/(c['sizes_there']/c['looks']),'weeks':lambda c:c['stock_cost']/c['days']/c['cogs']*364}
print('%-9s'%'',' '.join('%11s'%k for k in C))
for r in sorted(R,key=lambda r:q(r,C['sales'])): print('%d,%d   '%(r['seed'],r['i']),' '.join('%11.2f'%q(r,f) for f in C.values()),' sales0 $k %d'%(r['y']['0']['paid']/1e5))
print('middle   ',' '.join('%11.2f'%m(q(r,f) for r in R) for f in C.values()))
def cor(a,b):
    A,B=[log(q(r,a)) for r in R],[log(q(r,b)) for r in R]; x,y=mean(A),mean(B); return sum((i-x)*(j-y) for i,j in zip(A,B))/(sum((i-x)**2 for i in A)*sum((j-y)**2 for j in B))**.5
print('goes with sales:',' '.join('%s %.2f'%(k,cor(C['sales'],f)) for k,f in C.items() if k!='sales'))
