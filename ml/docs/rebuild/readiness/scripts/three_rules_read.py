# ruff: noqa
"""Reads the folder of three_rules_run.py (S below) and prints what THREE-RULES.md is made of."""
import pickle,glob,random
from statistics import median
from collections import defaultdict
import sys; S=sys.argv[1]+"/"; R=defaultdict(dict)
for f in glob.glob(S+"*.pkl"):
    try: r=pickle.load(open(f,"rb"))
    except Exception: continue
    R[r["seed"],r["i"]][r["arm"][0].split("=")[0] if r["arm"] else "none"]=r
rng=random.Random(1)
def rank(v):
    o=sorted(range(len(v)),key=v.__getitem__);q=[0]*len(v);i=0
    while i<len(o):
        j=i
        while j+1<len(o) and v[o[j+1]]==v[o[i]]: j+=1
        for k in range(i,j+1): q[o[k]]=(i+j)/2
        i=j+1
    return q
def rho(p):
    a,b=rank([x for x,_ in p]),rank([y for _,y in p]);m=(len(p)-1)/2
    d=(sum((x-m)**2 for x in a)*sum((y-m)**2 for y in b))**.5
    return sum((x-m)*(y-m) for x,y in zip(a,b))/d if d else 0
def boot(f,x,n=2000):
    v=sorted(f([rng.choice(x) for _ in x]) for _ in range(n)); return f"{f(x):.3f} ({v[n//20]:.3f} to {v[-n//20-1]:.3f})"
mid=lambda x:boot(median,x) if x else "-"
def lived(r,y): return r["shut"] is None or r["shut"]>=364*(y+1)
def weeks(r,y): return 52*r["stock"][364*y+363]/r["sold"][y]
def wish(r,y,only=None):
    a=sum(v for k,v in r["asked"][y].items() if only is None or k in only); m=sum(v for k,v in r["met"][y].items() if only is None or k in only)
    return 100*m/a if a else None
def pair(arm,new=False): return [(d["none"],d[arm]) for k,d in sorted(R.items()) if "none" in d and arm in d and d["none"]["new"]==new]
def body(arm,ps,tag):
    print(f"\n== {arm} {tag}: {len(ps)} shops, closed in two years without/with", sum(a["shut"] is not None for a,_ in ps),sum(b["shut"] is not None for _,b in ps))
    for y in (0,1):
        q=[(a,b) for a,b in ps if lived(a,y) and lived(b,y)]
        if len(q)<3: continue
        e=364*y+363
        print(f" year {y+1}, {len(q)} open in both: stock",mid([b["stock"][e]/a["stock"][e] for a,b in q]),"pairs",mid([b["units"][y]/a["units"][y] for a,b in q]),"sales",mid([b["taken"][y]/a["taken"][y] for a,b in q]),"wishes met",mid([wish(b,y)-wish(a,y) for a,b in q]))
def meant(ps,tag):
    for y in (0,1):
        q=[(a,b) for a,b in ps if lived(a,y) and lived(b,y)]
        if len(q)<4: continue
        t=[(a["meant"],weeks(a,y),weeks(b,y)) for a,b in q]
        print(f" {tag} year {y+1}, {len(t)}: without",boot(lambda s:rho([(x[0],x[1]) for x in s]),t),"with",boot(lambda s:rho([(x[0],x[2]) for x in s]),t),"rise",boot(lambda s:rho([(x[0],x[2]) for x in s])-rho([(x[0],x[1]) for x in s]),t))
        t.sort(); k=len(t)//3
        for part in (t[:k],t[k:-k],t[-k:]): print("   thirds: means",*(round(median(c),1) for c in zip(*part)))
p=pair("stocks_as_meant"); body("stocks_as_meant",p,"older"); meant(p,"all")
meant([x for x in p if x[0]["taken"].get(0,0)>=400_000_00],"400k+"); body("stocks_as_meant",[x for x in p if x[0]["styles"]>=169],"widest ranges"); body("stocks_as_meant",[x for x in p if x[0]["requests"]>=200],"200+ wishes")
p=pair("year_memory"); body("year_memory",p,"older"); body("year_memory",[x for x in p if x[0]["taken"].get(0,0)>=800_000_00],"800k+")
q=[(a,b) for a,b in p if lived(a,1) and lived(b,1)]; d=[];A=M=B=0
for a,b in q:
    gone={v for v,n in a["there"][0].items() if n>=300 and a["gone"][0][v]>=n/2 and a["gone"][0][v]<n}
    x,z=wish(a,1,gone),wish(b,1,gone)
    if x is not None and z is not None and sum(a["asked"][1].get(v,0) for v in gone)>=50: d.append(z-x)
print(" sizes gone at least half of year one, wishes met in year two, points:",len(d),mid(d))
p=pair("hopes_in_sales",True); body("hopes_in_sales",p,"new")
for n,j in (("without",0),("with",1)):
    z=[x[j] for x in p if lived(x[j],0)]; s=[52*0+r["sold"][0]/(52*r["plan"]) for r in z]
    if s: print(n,"sold under the plan",sum(v<1 for v in s),"of",len(s),"sold of plan",mid(s)); print("  closed year1",sum(not lived(x[j],0) for x in p),"year2",sum(lived(x[j],0) and not lived(x[j],1) for x in p))
