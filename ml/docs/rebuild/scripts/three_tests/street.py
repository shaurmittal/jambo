# ruff: noqa
"""python street.py streets : how many people would come in each of six years, by the rules of the street alone. No shop is run."""
import sys
from datetime import timedelta as T
from statistics import mean,median as m
from jambo_ml.simulate.audit.paired import FIRST_DAY as F
from jambo_ml.simulate.world.lasting_loss import lasting_loss,share_that_comes
from jambo_ml.simulate.world.neighbours import neighbours,share_that_comes_by
from jambo_ml.simulate.world.economy import economy,of_the_town,share_that_comes_out
n=int(sys.argv[1]); Y=6; D=[[F+T(days=364*y+7+14*k) for k in range(26)] for y in range(Y)]
A={k:[] for k in('lasting loss','neighbours','town news','country','all')}
for s in range(n):
    sd,sh=100000+s,'store-0'; l=lasting_loss(sd,sh,F); nb=neighbours(sd,sh,F); e=economy(sd,sh,F); R={k:[] for k in A}
    for ds in D:
        a=[share_that_comes(l,d) for d in ds]; b=[share_that_comes_by(sd,sh,nb,d) for d in ds]; c=[of_the_town(e,d) for d in ds]; x=[share_that_comes_out(e,sd,'USD',d)/t for d,t in zip(ds,c)]
        for k,v in zip(A,(a,b,c,x,[p*q*r*z for p,q,r,z in zip(a,b,c,x)])): R[k].append(mean(v))
    for k in A: A[k].append([v/R[k][0] for v in R[k]])
print('against year 1, years 2..6   (mean of streets | middle street)')
for k,v in A.items(): print('%-13s'%k,' '.join('%.3f'%mean(r[y] for r in v) for y in range(1,Y)),'|',' '.join('%.3f'%m(r[y] for r in v) for y in range(1,Y)))
v=A['all']; print('streets that lost over 10%% by year 4: %.0f%%, that won over 10%%: %.0f%%'%(100*mean(r[3]<.9 for r in v),100*mean(r[3]>1.1 for r in v)))
