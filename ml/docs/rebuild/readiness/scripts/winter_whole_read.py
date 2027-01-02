# ruff: noqa
# S is the folder with the runs it reads. It has to be set.
import pickle,sys,json
from datetime import date,timedelta
from statistics import median
S=sys.argv[1]; pairs=[tuple(x[:2]) for x in json.load(open(S+"/wpick.json"))] if len(sys.argv)<3 else [(9306,5)]
pre="" if len(sys.argv)<3 else "smoke-"
a=[]
for s,i in pairs:
    f,n=(pickle.load(open(f"{S}/wd/"+(f"smoke-{k}.pkl" if pre else f"{s}-{i}-{k}.pkl"),"rb")) for k in("full","none"))
    d=date(2026,1,5); first={}
    for t in f["fp"]:
        allday=set(f["fp"][t])|set(n["fp"][t]); first[t]=min((x for x in allday if f["fp"][t].get(x)!=n["fp"][t].get(x)),default=None)
    g=lambda x,k,ms:sum(x[k].get("cold",{}).get(m,0) for m in ms)
    dec=g(n,"sold",[12])/max(1,g(f,"sold",[12])); win=g(n,"sold",[11,12,13,14,15])/max(1,g(f,"sold",[11,12,13,14,15]))
    st=[x["stock"]["cold"].get(date(2027,2,1),0) for x in(f,n)]; od=[g(x,"ordered",range(19,24)) for x in(f,n)]; oh=[g(x,"ordered",range(14,25)) for x in(f,n)]
    till=[sum(v for (m,k),v in x["post"].items() if k=="sale" and 11<=m<=14)/100 for x in(f,n)]; y2=[sum(v for (m,k),v in x["post"].items() if k=="sale" and 13<=m<=24)/100 for x in(f,n)]
    a.append((s,i,dec,win,st,od,till,f["shut"],n["shut"]))
    print(s,i,"parts on",{k:str(v) for k,v in first.items()},f"Dec {g(f,'sold',[12])}->{g(n,'sold',[12])} ({dec:.2f}) Nov-Mar {win:.2f} cold left 1 Feb {st} ordered Jul-Nov next {od} Feb-Dec next {oh} till Nov-Feb {till[1]/max(1,till[0]):.3f} next year {y2[1]/max(1,y2[0]):.3f} shut {f['shut']} {n['shut']}")
if len(a)>1:
    print("middle Dec",median(x[2] for x in a),"winter",median(x[3] for x in a),"more left in",sum(x[4][1]>x[4][0] for x in a),"stock ratio",median(x[4][1]/max(1,x[4][0]) for x in a),"order next autumn ratio",median(x[5][1]/max(1,x[5][0]) for x in a),"till",median(x[6][1]/max(1,x[6][0]) for x in a))
