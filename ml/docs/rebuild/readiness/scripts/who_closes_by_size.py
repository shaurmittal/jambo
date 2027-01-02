# ruff: noqa
# S is the folder with the runs it reads. It has to be set.
import json,pickle,glob,math
S=__import__('os').environ['S']
def w(k,n,z=1.645):
    if not n: return (0,0)
    p=k/n;d=1+z*z/n;c=p+z*z/2/n;h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n);return 100*(c-h)/d,100*(c+h)/d
sets={}
sets['47 shops, all sizes, 3 towns, 4 years']=[(r[3][0]/100,r[2],4) for r in map(json.loads,open(S+'rd2.json'))]
v=[pickle.load(open(f,'rb')) for f in glob.glob(S+'jd/*-none.pkl')]
sets['45 shops, 200+ wishes, 15 towns, 2 years']=[(r['taken'].get(0,0)/100,r['shut'],2) for r in v if not r['new']]
seen={}
for f in glob.glob(S+'tr6/*.json')+glob.glob(S+'cap/*-cap.json')+glob.glob(S+'cap/*-none.json'):
    r=json.load(open(f)); seen[r['seed'],r['i']]=r
sets['29 or so small shops, 24 towns, 4 years']=[(r['sales'].get('0',0)/100,(r['shut'] or [None])[0],4) for r in seen.values()]
tot={}
for n,R in sets.items():
    print(n,len(R),'closed in year one',sum(s is not None and s<364 for _,s,_ in R))
    for lo,hi in((0,150e3),(150e3,300e3),(300e3,600e3),(600e3,1.2e6),(1.2e6,1e12)):
        k=m=c=0
        for sales,shut,Y in R:
            if not lo<=sales<hi or (shut is not None and shut<364): continue
            c+=1
            for y in range(1,Y):
                if shut is not None and shut<364*y: break
                m+=1; k+=shut is not None and shut<364*(y+1)
        if c: print('   sold %4.0f to %5.0f thousand: %2d shops, closed %2d of %3d shop-years = %3.0f (%.0f to %.0f)'%(lo/1e3,min(hi,9e6)/1e3,c,k,m,100*k/m,*w(k,m)))
        a=tot.setdefault((lo,hi),[0,0,0]); a[0]+=c;a[1]+=k;a[2]+=m
print('together')
for (lo,hi),(c,k,m) in tot.items(): print('   sold %4.0f to %5.0f: %3d shops, %2d of %3d = %3.0f (%.0f to %.0f)'%(lo/1e3,min(hi,9e6)/1e3,c,k,m,100*k/m,*w(k,m)))
