# ruff: noqa
# S is the folder with the runs it reads. It has to be set.
import json,pickle,glob,sys
from datetime import date
from concurrent.futures import ProcessPoolExecutor as P
from multiprocessing import get_context
from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import REBUILT
S=__import__('os').environ['S']; M=52/12
def one(a):
    s,i=a; r=world_store(s,i,date(2026,1,5),30,REBUILT).source['resolved']; f=r['fixed_costs']; o=r.get('other_costs') or {}
    return dict(rent=12*f['rent_cents'],wages=f['wages_cents']*365/f['pay_every'],loan=12*(o.get('loan_cents') or 0),over=12*((r.get('overheads') or {}).get('a_month_cents') or 0),pay=12*((r.get('owner_pay') or {}).get('pay_cents') or 0),card=(o.get('card_fee_bps') or 0),freight=(o.get('freight_bps') or 0),bank=r.get('opening_cash_cents'))
if __name__=='__main__':
    if sys.argv[1]=='jd':
        X=[(r['seed'],r['i'],r['shut'],[r['taken'].get(k,0) for k in(0,1)],[r['sold'].get(k,0) for k in(0,1)]) for f in sorted(glob.glob(S+'jd/*-none.pkl')) for r in [pickle.load(open(f,'rb'))] if not r['new']]
    else:
        X=[(r['seed'],r['i'],r['shut'],r['taken'][:2],r['sold'][:2]) for f in sorted(glob.glob(S+'solo-*.txt')) for l in open(f) if l[0]=='{' for r in [json.loads(l)] if not r['new']]
    with P(4,mp_context=get_context('spawn')) as p, open(S+f'bills-{sys.argv[1]}.json','w') as g:
        for x,b in zip(X,p.map(one,[x[:2] for x in X])): g.write(json.dumps([*x,b])+'\n')
