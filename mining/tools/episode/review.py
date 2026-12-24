import json,re,sys
from clips import look,items,IT,PZ,rate
import iplus1 as I
from mycards import C
bad=0
for l in C.split('\n'):
    f=l.rstrip("'").split('|'); i,s,e=f[0],int(f[1]),int(f[2]); assert len(f)==15,(i,len(f)); w=[I.nz(x) for x in f[3].split()]; tk=[(k,I.nz(IT[k]['text'])) for k in range(s,e+1) if IT[k]['type']=='word']
    hl=[]; j=0
    for k,t in tk:
        if j<len(w) and t==w[j]: hl.append(k); j+=1
    ok=j==len(w); tgs=set(hl); new=[];ass=[];kn=[]
    for (n,t),v in I.inside(s,e).items():
        if t=='skip' or all(set(p)&tgs for p in v): continue
        m=next(m for p,m in v.items() if not set(p)&tgs)
        (kn if I.known(n) else ass).append(f"{n}={m.split(' (')[0][:34]}")
    print(f"{i} {f[4]} {'' if ok else 'MARK?? '}{'' if s-1 in PZ or IT[s-1]['speaker_id']!=IT[s]['speaker_id'] else 'NO PAUSE BEFORE '}{'' if e in PZ else 'NO PAUSE AFTER '}| {' '.join(IT[k]['text'] for k in range(s,e+1))[:150]}\n     not on a card: {' ; '.join(ass)}")
