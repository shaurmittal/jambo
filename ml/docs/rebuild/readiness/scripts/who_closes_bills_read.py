# ruff: noqa
# S is the folder with the runs it reads. It has to be set.
import json
from statistics import median as m
S=__import__('os').environ['S']; X=[json.loads(l)+[H] for n,H in(('jd',728),('solo',728)) for l in open(S+f'bills-{n}.json')]
R=[]
for s,i,shut,t,c,b,H in X:
    if shut is not None and shut<364: continue
    T=t[0]; g=100*(T-c[0])/T; q=lambda k:100*b[k]/T; var=(b['card']+0)/100+b['freight']/100*c[0]/T
    R.append(dict(seed=s,i=i,T=T/1e8*1e3,gone=shut is not None and shut<H,gross=g,rent=q('rent'),wages=q('wages'),loan=q('loan'),over=q('over'),var=var,pay=q('pay'),bank=100*b['bank']/T,y2=t[1]/T if not(shut is not None and shut<H) else None))
for r in R: r['left']=r['gross']-r['rent']-r['wages']-r['loan']-r['over']-r['var']; r['after']=r['left']-r['pay']
K=('gross','rent','wages','over','loan','var','left','pay','after','bank')
def row(n,v): print('%-34s %3d'%(n,len(v)),' '.join('%s %5.1f'%(k,m(r[k] for r in v)) for k in K)) if v else None
print('of 100 dollars of year one (before refunds), middle shop; closes in year two or not')
for lo,hi in((0,300),(300,600),(600,1200),(1200,1e9)):
    for g in(False,True): row('sold %d-%d k, %s'%(lo,min(hi,9999),'closed in year 2' if g else 'open'),[r for r in R if lo<=r['T']<hi and r['gone']==g])
row('all open',[r for r in R if not r['gone']]); row('all closed',[r for r in R if r['gone']])
print('closes by what is left before the owner pay')
for lo,hi in((-999,0),(0,8),(8,16),(16,99)):
    v=[r for r in R if lo<=r['left']<hi]; print('  left %d to %d: %d shops, closed %d'%(lo,hi,len(v),sum(r['gone'] for r in v)))
print('after the owner pay')
for lo,hi in((-999,-10),(-10,0),(0,10),(10,99)):
    v=[r for r in R if lo<=r['after']<hi]; print('  %d to %d: %d shops, closed %d'%(lo,hi,len(v),sum(r['gone'] for r in v)))
