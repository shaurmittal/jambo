"""what there is to want, quarter by quarter: on the wall, sold out, and let go; against the first quarter"""
import sys,json
from collections import defaultdict
from dataclasses import replace
from datetime import timedelta as T
from concurrent.futures import ProcessPoolExecutor as P, as_completed
from jambo_ml.simulate import assembly as A
from jambo_ml.simulate.audit.paired import FIRST_DAY as F, run_stores, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.world.on_the_wall import shoe_of
def one(j):
    sd,i,days,opts=j; rec=defaultdict(lambda:defaultdict(float)); n=defaultdict(int); gone={}; day=[None]
    oi=A.in_mind; om=A.WorldWall._in_mind
    def im(seed,sid,rule,wants,gone_days,menu):
        q=(day[0]-F).days//91; n[q]+=1
        for one_,w in menu:
            s=shoe_of(one_); rec[q][s,s in gone_days]+=w
        return oi(seed,sid,rule,wants,gone_days,menu)
    def wm(self,rule,today,*a): day[0]=today; return om(self,rule,today,*a)
    A.in_mind=im; A.WorldWall._in_mind=wm
    s=world_store(sd,i,F,days,replace(REBUILT,**opts)); pull=s.source['resolved']['moves_on']['range_pull']
    ((o,h),)=run_stores(run_id='p',scenarios=[s]); cat={shoe_of(r.variant_id):(r.style_id,r.color) for r in o.catalog}; drop={}
    for r in h.range_drops: drop.setdefault((r.style_id,r.color),(r.day-F).days)
    out=[]
    for q in sorted(rec):
        c=defaultdict(float)
        for (sh,g),w in rec[q].items():
            k=cat.get(sh); d=drop.get(k); c['there' if not g else 'let go' if d is not None and d<=q*91+45 else 'sold out or not yet']+=w/n[q]
        out.append(dict(c)|{'n':n[q]})
    return {'seed':sd,'i':i,'pull':pull,'q':out,'keeps_up':s.source['resolved'].get('keeps_up')}
if __name__=='__main__':
    out,days,pr,opts=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),json.loads(sys.argv[4]); J=[(int(a),int(b),days,opts) for a,b in (x.split(':') for x in sys.argv[5].split(','))]
    with P(pr,max_tasks_per_child=1) as p, open(out,'w') as f:
        for x in as_completed([p.submit(one,j) for j in J]):
            try: r=x.result()
            except Exception as e: r={'error':repr(e)}
            f.write(json.dumps(r)+'\n'); f.flush()
