"""For every item in pick.py: its clips between two real pauses, with everything else in the clip that isn't on a card. Writes items.json"""
import sys,io,contextlib
from pick import *
import iplus1 as I
IT=I.IT; PZ={p['after']:p for p in json.load(open('pauses.json'))}; W=I.W
from speed import rate
ALLNEW={canon(r['keys'][0]) for _,R in GROUPS for r in R}|set(json.load(open('../../othernew.json')))
SMALL={'no','sí','si','ah','eh','este','ajá','okey','ok','no (tag)','o sea','pues sí'}
items=[]
for g,R in GROUPS:
    for r in R:
        k=canon(r['keys'][0]); es=[e for e in E if e['t']!='skip' and canon(e['item'])==k]; hit=[e for e in es if any(l==r['line'] for l,_ in e['places'])]
        if not es: print('NO SUCH ITEM',r['show']); continue
        if not hit: hit=es; print('line differs',r['show'],[l for e in es for l,_ in e['places']][:5])
        occ=[]
        for e in hit:
            for l,w in e['places']:
                ps=I.locate(l,w); occ+=[(l,p) for p in ps]
        items.append(dict(r,g=g,occ=occ))
OCC={}   # places of every new thing, by meaning
for n,x in enumerate(items):
    for l,p in x['occ']: OCC.setdefault(tuple(p),set()).add(n)
def look(s,e,n):
    tg=[set(p) for l,p in items[n]['occ'] if s<=min(p) and max(p)<=e]; tgs=set().union(*tg); new=[items[o]['show'] for p,os in OCC.items() if s<=min(p) and max(p)<=e and not set(p)<=tgs for o in os if o!=n]; ass=[]
    for (i,t),v in I.inside(s,e).items():
        if t=='skip' or all(set(p)<=tgs for p in v) or i in SMALL: continue
        ps=next(p for p in v if not set(p)<=tgs); 
        if I.known(i): continue
        if i in ALLNEW and not any(ps==p for p in OCC): new.append(i)
        elif i not in ALLNEW: ass.append([i,v[ps].split(' (')[0][:46]])
    ass=[a for a in ass if not any(a[0]!=b[0] and re.search(r'(^| )'+re.escape(a[0])+r'( |$)',b[0]) for b in ass)]
    return sorted(set(new)),ass
for n,x in enumerate(items):
    o=[]
    for l,ps in x['occ']:
        for s in range(min(ps),max(0,min(ps)-24),-1):
            if s-1 not in PZ: continue
            for e in range(max(ps),min(len(IT)-1,s+24)):
                if e not in PZ: continue
                w=[t for t in IT[s:e+1] if t['type']=='word']; ev=len([t for t in IT[s:e+1] if t['type']!='word']); d=PZ[e]['from']-PZ[s-1]['to']
                if not .9<=d<=9 or len(w)<2: continue
                txt=' '.join(t['text'].strip() for t in IT[s:e+1]); new,ass=look(s,e,n); sp=len({t['speaker_id'] for t in w}); f=w[0]['text'].lower().strip('¿¡",.'); z=w[-1]['text'].lower().strip('¿¡",.')
                sc=3*(w[0]['text'][:1].isupper() or w[0]['text'][:1] in '¿¡"')+3*bool(re.search(r'[.?!]"?$',w[-1]['text']))+(w[-1]['text'][-1]==',')-3*(sp-1)-2*ev-8*len(new)-2*('--' in txt)+2*(4<=len(w)<=16)-1.5*(f in('que','y','pero','de','a','o'))-3*(z in('que','y','de','la','el','a','en','un','una','o','como','los','con','por','su','mi','pero','sea','no','se','me'))-.5*max(0,len(ass)-2)-(d>7)
                o.append([round(sc,1),s,e,round(d,1),round(rate(s,e),1),sp,txt,new,ass,l])
    o.sort(key=lambda q:-q[0]); x['spans']=o[:12]
json.dump(items,open('items.json','w'),ensure_ascii=False)
if __name__=='__main__':
    for n,x in enumerate(items):
        print(f"[{n}] {x['show']} = {x['mean'][:40]}")
        if not x['spans']: print('    NO CLIP'); continue
        for q in x['spans'][:2]: print(f"   {q[0]} {q[1]}-{q[2]} {q[3]}s {q[4]}/s{' 2sp' if q[5]>1 else ''}: {q[6][:150]}"+(f"  +NEW {q[7]}" if q[7] else '')+(f"  ~{[a[0] for a in q[8]]}" if q[8] else ''))
