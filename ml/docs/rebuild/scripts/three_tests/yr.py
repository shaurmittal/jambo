# ruff: noqa
"""python yr.py years.jsonl : the founder's tests 1 and 3, as tables."""
import json,sys
from collections import Counter,defaultdict
from statistics import median as m
R=[json.loads(l) for l in open(sys.argv[1])]; print('errors',[r['error'] for r in R if 'error' in r]); R=[r for r in R if 'error' not in r]
for name,G in(('older',[r for r in R if not r['new']]),('new',[r for r in R if r['new']])):
    shut=[r for r in G if r['shut'] is not None]
    print('\n##',name,len(G),'| closed on day',sorted(r['shut'] for r in shut)); by=[sum(a<=r['shut']<a+364 for r in shut) for a in(0,364,728)]; print('   by year',by)
    print('   day  shops | units old broken whole | weeks of stock at cost | old % broken % | cash/open | owes/open')
    for d in(0,91,182,364,546,728,910,1091):
        X=[(r,a) for r in G for a in r['at'] if a['day']==d]
        if not X: continue
        g=lambda a,k:a.get(k,0) or 0
        tot=lambda a:sum(g(a,k+'_c') for k in('old','broken','whole'))
        w=[13*tot(a)/a['sold_13w_c'] for r,a in X if a['sold_13w_c'] and d>=91]
        print('   %4d %3d | %5.0f %5.0f %5.0f | %5.1f | %4.0f %4.0f | %5.2f | %5.2f'%(d,len(X),*(m(g(a,k) for r,a in X) for k in('old','broken','whole')),m(w) if w else 0,100*m(g(a,'old_c')/max(1,tot(a)) for r,a in X),100*m(g(a,'broken_c')/max(1,tot(a)) for r,a in X),m(g(a,'cash')/max(1,r['open_c']) for r,a in X),m(g(a,'owes')/max(1,r['open_c']) for r,a in X)))
    same=[r for r in G if any(a['day']==1091 for a in r['at'])]
    if same:
        print('   the same',len(same),'shops that lived: stock at cost against day 0'); 
        for d in(182,364,728,1091): print('     day',d,*('%s %.2f'%(k,m(next(a for a in r['at'] if a['day']==d).get(k+'_c',0)/max(1,r['open_c']) for r in same)) for k in('old','broken','whole')))
def money(r,a,b):
    f=Counter()
    for k,v in r['flow'].items():
        if a<=int(k)<b: f.update(v)
    return f
print('\n## where the money went, per 100 of sales: shops that closed, and the last mark before')
keys=defaultdict(float)
for r in R:
    f=money(r,0,99); s=max(1,f['sale:sale'])
    x={'gross':s-f['cogs']+f.get('refund:sale',0)*0}
    for k,v in f.items():
        if k.startswith('invoice:') and k!='invoice:goods' and 'loan' not in k: x[k[8:]]=-v
        if k.startswith('owner:'): x[k[6:]]=-v
    x={k:100*v/s for k,v in x.items()}
    a,b=r['at'][0],r['at'][-1]; eq=lambda a:(a['cash'] or 0)-(a['owes'] or 0)+sum(a.get(k+'_c',0) for k in('old','broken','whole'))
    st=lambda a:sum(a.get(k+'_c',0) for k in('old','broken','whole'))
    r['x']=x; r['e']=(100*(eq(b)-eq(a))/s,100*((b['cash'] or 0)-(a['cash'] or 0))/s,100*(st(b)-st(a))/s,100*((b['owes'] or 0)-(a['owes'] or 0))/s); r['s']=s/100/(max(1,(b['day']))/364)
for nm,G in(('closed',[r for r in R if r['shut'] is not None]),('open',[r for r in R if r['shut'] is None])):
    if not G: continue
    print('\n',nm,len(G),'| sales a year',sorted(round(r['s']/1000) for r in G),'k'); ks=Counter(k for r in G for k in r['x'])
    print('   per 100 of sales, middle:',', '.join('%s %.1f'%(k,m(r['x'].get(k,0) for r in G)) for k in sorted(ks,key=lambda k:-abs(m(r['x'].get(k,0) for r in G))) if abs(m(r['x'].get(k,0) for r in G))>.05))
    for r in G[:14]: print('   %d/%d %s day %s sales %dk | gross %.0f owner %.0f other %.0f | equity %+.0f = cash %+.0f stock %+.0f owes %+.0f'%(r['seed'],r['i'],'new' if r['new'] else 'old',r['shut'],r['s']/1000,r['x']['gross'],sum(v for k,v in r['x'].items() if k.startswith('owner')),sum(v for k,v in r['x'].items() if k!='gross' and not k.startswith('owner')),*r['e']), (r['why'][0][-170:] if r['why'] else ''))
