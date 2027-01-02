import json,os,sys
from statistics import median as m,mean
N=os.environ['N']+'/'
def rd(f): return {(r['seed'],r['i']):r for l in open(N+f+'.jsonl') for r in [json.loads(l)] if 'y' in r}
def tab(names):
    S={n:rd(n) for n in names}; K=sorted(set.intersection(*(set(s) for s in S.values())))
    for n,s in S.items(): print('%-10s places %d | new %d, closed of them %d | older %d, closed %d'%(n,len(s),sum(r['new'] for r in s.values()),sum(r['new'] and r['shut'] is not None for r in s.values()),sum(not r['new'] for r in s.values()),sum(not r['new'] and r['shut'] is not None for r in s.values())))
    op=[k for k in K if all(s[k]['shut'] is None and not s[k]['new'] for s in S.values())]; print('same older shops open in all:',len(op))
    for n,s in S.items():
        R=[s[k]['y'] for k in op]; g=lambda f,y:[f(r[str(y)])/f(r['0']) for r in R]
        for t,f in(('sales',lambda c:c['paid']),('visits',lambda c:c['visits']),('pairs',lambda c:c['pairs'])):
            print('  %-10s %-7s'%(n,t),' '.join('%.2f (mean %.2f)'%(m(v),mean(v)) for v in (g(f,y) for y in(1,2,3))))
        for tag in('not_on_the_wall','retired_sku','gone_sku','missing_size','asked','got_first','stock_cost','styles_there','sizes_listed','sizes_there','on_offer'):
            print('  %-10s %-12s per 100 visits'%(n,tag),' '.join('%.1f'%m(100*r[str(y)].get(tag,0)/r[str(y)]['visits'] for r in R) for y in range(4)))
    a=names[0]
    for n in names[1:]:
        print('  first-year sales, %s against %s: middle %.3f'%(n,a,m(S[n][k]['y']['0']['paid']/S[a][k]['y']['0']['paid'] for k in op)))
    for k in op: print('   ',k,' | '.join('%.2f'%(s[k]['y']['3']['paid']/s[k]['y']['0']['paid']) for s in S.values()))
for a in sys.argv[1:]: tab(a.split(',')); print()
