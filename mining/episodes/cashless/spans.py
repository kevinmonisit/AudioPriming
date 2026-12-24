"""For every item on the list, find clips that start and end at a measured pause."""
from pick import *
W0='../'
C=json.load(open(W0+'chunks.json')); C=C['chunks'] if isinstance(C,dict) else C
IT=[x for x in json.load(open(W0+'scribe.json'))['words'] if x['type']!='spacing']
P={p['after']:p for p in json.load(open('pauses.json'))}
tok=lambda t:re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+|\d+",t.lower())
line_of={}
for k,c in enumerate(C):
    for i in range(c['i0'],c['i1']+1): line_of[i]=k
def positions(e_places,l,words):
    ws=set(words); return [i for i in range(C[l]['i0'],C[l]['i1']+1) if set(tok(IT[i]['text']))&ws]
ITEMS=[]
for n,R in GROUPS:
    for r in R:
        k0=canon(r['keys'][0]); occ=collections.defaultdict(set)
        for e in E:
            if e['t']!='skip' and canon(e['item'])==k0:
                for l,w in e['places']: occ[l]|=set(tok(w))
        lines=[r['line']] if n=='Words you know, new meaning' or r['show'].startswith(('paseo','(hacer')) else sorted(occ)
        ITEMS.append(dict(g=n,show=r['show'],mean=r['mean'],note=r['note'],occ={l:positions(None,l,occ[l]) for l in lines if occ.get(l)}))
# token positions of every listed item, to count other new things in a clip
NEW=collections.defaultdict(set)
for a,x in enumerate(ITEMS):
    for l,ps in x['occ'].items():
        for p in ps: NEW[p].add(a)
def spans(x,a,maxw=24,maxs=10.0):
    out=[]
    for l,ps in x['occ'].items():
        if not ps: continue
        s0,e0=min(ps),max(ps)
        for s in range(s0,max(-1,s0-maxw),-1):
            if s-1 not in P: continue
            for e in range(e0,min(len(IT),s+maxw)):
                if e not in P: continue
                w=[t for t in IT[s:e+1] if t['type']=='word']; ev=[t for t in IT[s:e+1] if t['type']!='word']
                t0,t1=P[s-1]['to'],P[e]['from']; d=t1-t0
                if not(0.9<=d<=maxs) or len(w)<2: continue
                sp={t['speaker_id'] for t in w}
                txt=' '.join(t['text'].strip() for t in IT[s:e+1])
                oth={ITEMS[o]['show'] for i in range(s,e+1) for o in NEW.get(i,()) if o!=a and not set(ITEMS[o]['occ'].get(l,[]))&set(ps)}
                sc=0
                sc+=3*(w[0]['text'][:1].isupper() or w[0]['text'][:1] in '¿¡"“'); sc+=3*bool(re.search(r'[.?!]"?$',w[-1]['text'])); sc+=1*bool(re.search(r',$',w[-1]['text']))
                sc-=3*(len(sp)-1); sc-=2*len(ev); sc-=2*len(oth); sc-=2*('--' in txt or '...' in txt or '- ' in txt)
                sc+=2*(5<=len(w)<=16)-1*(len(w)<4); sc+=(min(P[s-1]['ms'],300)+min(P[e]['ms'],300))/300
                sc-=1.5*(tok(w[0]['text']) and tok(w[0]['text'])[0] in {'que','y','pero','de','a','o','pues'}); sc-=3*(tok(w[-1]['text'])[-1:] and tok(w[-1]['text'])[-1] in {'que','y','de','la','el','a','en','un','una','o','como','los','con','por','su','mi','las','pero','sea','no'} and not re.search(r'[.?!]',w[-1]['text']))
                out.append(dict(sc=round(sc,1),l=l,s=s,e=e,t0=round(t0,2),t1=round(t1,2),d=round(d,1),n=len(w),sp=len(sp),txt=txt,oth=sorted(oth),p=(P[s-1]['ms'],P[e]['ms'])))
    out.sort(key=lambda o:-o['sc']); return out
if __name__=='__main__':
    none=[]; 
    for a,x in enumerate(ITEMS):
        o=spans(x,a); x['spans']=o[:40]
        if not o: none.append(x['show']); continue
    json.dump(ITEMS,open('items.json','w'),ensure_ascii=False)
    print(len(ITEMS),'items;',len(none),'without a clean clip:',' | '.join(none))
    for a,x in enumerate(ITEMS):
        if x['spans']:
            print(f"\n[{a}] {x['show']} = {x['mean'][:50]}")
            seen=[]
            for o in x['spans']:
                if len(seen)>=3: break
                if any(abs(o['s']-q['s'])<2 and abs(o['e']-q['e'])<2 for q in seen): continue
                seen.append(o); print(f"   {o['sc']} {o['d']}s sp{o['sp']} {o['s']}-{o['e']}: {o['txt'][:170]}"+(f"  +{o['oth']}" if o['oth'] else ''))
