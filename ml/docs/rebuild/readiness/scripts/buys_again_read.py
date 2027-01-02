# ruff: noqa
# S is the folder with the runs of last_gate_run.py, in bur/SEED-INDEX-none.json and -with.json.
import json,glob
from math import log,exp
from statistics import mean,stdev,median
S=__import__('os').environ['S']
g={}
for f in glob.glob(S+'bur/*.json'):
    r=json.load(open(f)); g.setdefault((r['seed'],r['index']),{})[f.split('-')[-1][:-5]]=r
st=lambda r,a,b:log(r['street'][str(b)]['visits']/r['street'][str(a)]['visits'])
ask=lambda r,a,b:log((r['street'][str(b)]['wishes']/r['street'][str(b)]['visits'])/(r['street'][str(a)]['wishes']/r['street'][str(a)]['visits']))
sale=lambda r,y:r['years'].get(str(y),{}).get('sales',0)
def sh(r): return r['shut']
for k,v in sorted(g.items()):
    print(k,{a:(v[a]['shut'],[round(sale(v[a],y)/1e5) for y in range(4)]) for a in('none','with')})
for a in('none','with'):
    print(a,'closed by year',[sum(v[a]['shut'] is not None and v[a]['shut']//364==y for v in g.values()) for y in range(4)],sum(v[a]['owner_left'] for v in g.values()))
    for x,y in((0,1),(1,3),(0,3)):
        for n,sub in(('open all',[v[a] for v in g.values() if v[a]['shut'] is None]),('open in both',[v[a] for v in g.values() if v['none']['shut'] is None and v['with']['shut'] is None])):
            d=[log(sale(r,y)/sale(r,x))-st(r,x,y) for r in sub]; h=1.645*stdev(d)/len(d)**.5
            print('  ',n,len(d),f'y{y+1}/y{x+1} mean {exp(mean(d)):.2f} ({exp(mean(d)-h):.2f}-{exp(mean(d)+h):.2f}) middle {exp(median(d)):.2f} fell {sum(q<0 for q in d)} | raw {exp(mean(log(sale(r,y)/sale(r,x)) for r in sub)):.2f} asks by rules {exp(mean(ask(r,x,y) for r in sub)):.2f}')
b=[v for v in g.values() if v['none']['shut'] is None and v['with']['shut'] is None]
for y in range(4):
    d=[log(sale(v['with'],y)/sale(v['none'],y)) for v in b]; print('with/none year',y+1,round(exp(mean(d)),2),'more in',sum(q>0 for q in d),'of',len(d))
