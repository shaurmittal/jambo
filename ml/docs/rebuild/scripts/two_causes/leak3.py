"""python leak.py OUT years procs most_pairs seed:shops,... : a shop's sales a year, split into visits, wishes, buying, pairs and price."""
import sys,json
from dataclasses import replace
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor,as_completed
from jambo_ml.simulate.audit.paired import FIRST_DAY, run_stores, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.world.new_openings import is_new_opening
def one(j):
    sd,i,years,most,opts=j; s=world_store(sd,i,FIRST_DAY,364*years,replace(REBUILT,**{k:v for k,v in opts.items() if k[0]!='_'}))
    if opts.get('_cash'): s=replace(s,back_office=replace(s.back_office,opening_cash=s.back_office.opening_cash+opts['_cash']*100))
    if (sum(s.opening_units.values()) if hasattr(s.opening_units,'values') else sum(s.opening_units))>most: return None
    ((o,h),)=run_stores(run_id='p',scenarios=[s]); Y=lambda d:(d-FIRST_DAY).days//364
    y=defaultdict(Counter); cat={r.variant_id:r for r in o.catalog}; style={v:(r.style_id,r.color) for v,r in cat.items()}
    for r in h.traffic: y[Y(r.day)]['visits']+=r.visits; y[Y(r.day)]['days']+=1
    for t in('not_served','walked_out','stayed_home','unspoken_wishes','lasting_losses','won_back','not_on_the_wall'):
        for r in getattr(h,t):
            d=getattr(r,'day',None) or (r.at.date() if hasattr(r,'at') else None)
            if d: y[Y(d)][t]+=1
    for r in h.outcomes:
        if not r.first_ask: continue
        c=y[Y(r.day if hasattr(r,'day') else r.at.date())]; c['asked']+=1
        c['got_first']+=r.fulfilled_variant==r.first_choice; c['nothing']+=r.fulfilled_variant is None
    # the founder's two tags. retired_sku: the owner had dropped it. gone: no size of it there, not dropped. missing_size: asked for, and the size was not there
    drop={}
    for r in h.range_drops: drop.setdefault((r.style_id,r.color),r.day)
    for r in h.not_on_the_wall:
        d=r.at.date(); c=y[Y(d)]; k=drop.get(style[r.wanted]); t='retired_sku' if k and k<=d else 'gone_sku'; c[t]+=1; c[t+'_silent']+=r.asked_for is None
    for r in h.outcomes:
        if r.first_ask and r.fulfilled_variant!=r.first_choice:
            d=r.at.date(); k=drop.get(style[r.first_choice]); c=y[Y(d)]; c['asked_retired' if k and k<=d else 'missing_size']+=1
    for r in o.sales:
        c=y[Y(r.day)]; c['pairs']+=r.units; c['paid']+=r.paid_cents; c['cogs']+=r.units*cat[r.variant_id].cost_cents
        c['on_offer']+=r.units*(r.discount_bps>0); c['lines']+=1; c['receipts_']+=0
    y0=defaultdict(set)
    for r in o.sales: y0[Y(r.day)].add((r.at))
    for k,v in y0.items(): y[k]['receipts']=len(v)
    there=defaultdict(set); runs=defaultdict(Counter)
    for b in h.balances:
        k=Y(b.day); u=max(0,b.physical_units); c=y[k]; c['stock_pairs']+=u; c['stock_cost']+=u*cat[b.variant_id].cost_cents
        if (b.day-FIRST_DAY).days%28==0:
            c['sizes_listed']+=1; c['sizes_there']+=u>0
            if u>0: there[b.day].add(style[b.variant_id])
    for d,x in there.items(): y[Y(d)]['styles_there']+=len(x); y[Y(d)]['looks']+=1
    for p in o.postings:
        if p.day>=FIRST_DAY: y[Y(p.day)]['p_'+p.kind]+=p.cents
    return {'seed':sd,'i':i,'new':is_new_opening(sd,s.store.store_id),'shut':min([(c.day-FIRST_DAY).days for c in h.closings],default=None),'y':{k:dict(v) for k,v in y.items()}}
if __name__=='__main__':
    out,years,pr,most=sys.argv[1],*map(int,sys.argv[2:5]); O=json.loads(sys.argv[6]) if len(sys.argv)>6 else {}; J=[(int(a),i,years,most,O) for a,b in (x.split(':') for x in sys.argv[5].split(',')) for i in range(int(b))]
    with ProcessPoolExecutor(pr,max_tasks_per_child=1) as p, open(out,'w') as f:
        for x in as_completed([p.submit(one,j) for j in J]):
            try: r=x.result()
            except Exception as e: f.write(json.dumps({'error':repr(e)})+'\n'); f.flush(); continue
            if r: f.write(json.dumps(r)+'\n'); f.flush()
