import json,sys,os
from statistics import median as m, mean
R=[json.loads(l) for l in open(os.environ['N']+'/why.jsonl')]
q=lambda v,p: sorted(v)[int(p*(len(v)-1))] if v else float('nan')
for r in sorted(R,key=lambda r:(r['seed'],r['i'])):
    if 'error' in r: print(r); continue
    I=r['items']; D=[x for x in I if x['drop'] is not None]
    print(r['seed'],r['i'],'days',r['days'],'range every 13 weeks',r['live'],'| came later',sum(x['came']>0 for x in I),'let go',len(D),'per arrival',r['rule']['per_arrival'])
D=[x for r in R if 'error' not in r for x in r['items'] if x['drop'] is not None]
print('\nall let go',len(D))
for k in ('all_year','cold','warm','all'):
    d=[x for x in D if k in(x['kind'],'all')]
    if not d: continue
    w=[x for x in d if x['rank']>=.5]
    print('%-9s n %3d | wanted rank middle %.2f, in upper half of wished %2.0f%% | sold rank middle %.2f | sizes there over 13 weeks middle %.2f, on the last day %.2f | no size at all, share of days, mean %.2f | under half the sizes there %2.0f%%'%(k,len(d),m(x['rank'] for x in d),100*len(w)/len(d),m(x['rank_sold'] for x in d),m(x['sizes'] for x in d),m(x['sizes_now'] for x in d),mean(x['gone_days'] for x in d),100*mean(x['sizes']<.5 for x in d)))
    if w: print('          the wished-for ones: sizes %.2f, no size %.2f of days, sold rank %.2f'%(m(x['sizes'] for x in w),mean(x['gone_days'] for x in w),m(x['rank_sold'] for x in w)))
    tot=sum(x['wish'] for x in d); print('          of the wishes lost with them, share from shoes with under half the sizes %.0f%%'%(100*sum(x['wish'] for x in d if x['sizes']<.5)/max(1e-9,tot)))
