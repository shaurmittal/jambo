"""fresh2.py FILE: the same with shops that closed later on, and the books of those that closed and those that stayed"""
import json,sys
from math import log,exp
from statistics import mean,median as m
from concurrent.futures import ProcessPoolExecutor as P
from fresh import w
if __name__=='__main__':
    R=[r for l in open(sys.argv[1]) for r in [json.loads(l)] if 'y' in r]; old=[r for r in R if not r['new']]
    with P(7) as p: W=dict(zip([(r['seed'],r['i']) for r in old],p.map(w,[(r['seed'],r['i']) for r in old])))
    life=lambda r:1456 if r['shut'] is None else r['shut']
    for y in(1,2,3):
        a=[r for r in old if life(r)>=364*y]; c=[r for r in a if life(r)<364*(y+1)]; print('older, year',y+1,'began',len(a),'closed in it',len(c),'of year one',len([r for r in old if life(r)<364]) if y==1 else '')
        q=[r for r in old if life(r)>=364*(y+1)]
        for n,z in(('all open all that year',q),('of them closed later',[r for r in q if r['shut'] is not None])):
            if z:
                x=[log(r['y'][str(y)]['paid']/r['y']['0']['paid'])-W[r['seed'],r['i']][y] for r in z]; print('   sales, world divided out,',n,len(z),'mean %.2f mid %.2f'%(exp(mean(x)),exp(m(x))))
    C=('cogs','p_invoice','p_payment','p_owner','p_credit','p_clearing','p_refund','stock_cost')
    print('first year, for each 100 dollars sold (middle); dollars sold in thousands')
    for n,z in(('closed in year 2 to 4',[r for r in old if r['shut'] is not None and r['shut']>=364]),('open to the end',[r for r in old if r['shut'] is None])):
        f=[r['y']['0'] for r in z]; print('  %-22s'%n,len(z),'sold %.0f'%m(q['paid']/1e5 for q in f),' '.join('%s %.0f'%(k,m(100*abs(q.get(k,0))/q['paid'] for q in f)) for k in C),'asks/visit %.2f'%m(q['asked']/q['visits'] for q in f),'visits/day %.0f'%m(q['visits']/q['days'] for q in f))
