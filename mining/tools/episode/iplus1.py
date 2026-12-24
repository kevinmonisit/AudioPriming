"""i+1 check: lists every word AND expression in a clip, next to what the learner's cards teach.
Run it before writing cards: python3 iplus1.py [card ids]. site_data.py refuses a card whose clip has a second new thing."""
import json,re,io,contextlib,os,unicodedata,sys
os.environ.setdefault('KNOWN','../../known_items.csv')
with contextlib.redirect_stdout(io.StringIO()): from group import *
B='../'
W=json.load(open(B+'chunks.json')); W=W['chunks'] if isinstance(W,dict) else W
IT=[x for x in json.load(open(B+'scribe.json'))['words'] if x['type']!='spacing']
nz=lambda t:re.sub(r"[^a-z0-9ñ]",'',''.join(c for c in unicodedata.normalize('NFD',t.lower().replace('ñ','\1')) if unicodedata.category(c)!='Mn').replace('\1','ñ'))
def locate(line,words):
    """token numbers of these words in this line (every place they could be)"""
    c=W[line]; tk=[(k,nz(IT[k]['text'])) for k in range(c['i0'],c['i1']+1) if IT[k]['type']=='word']
    w=[nz(x) for x in words.split() if nz(x)]; out=[]
    for a in range(len(tk)):
        if not w or tk[a][1]!=w[0]: continue
        pos=[tk[a][0]]; j=a
        for x in w[1:]:
            n=next((m for m in range(j+1,min(len(tk),j+9)) if tk[m][1]==x),None)
            if n is None: break
            pos.append(tk[n][0]); j=n
        else: out.append(pos)
    return out
L={}
for e in E:
    for l,w in e['places']:
        for pos in locate(l,w): L.setdefault((canon(e['item']) if e['t']!='skip' else 'SKIP '+w,e['t']),[]).append((pos,e.get('meaning',''),e['p']))
def inside(s,e):
    """everything listed whose words all fall in tokens s..e"""
    o={}
    for (i,t),ps in L.items():
        for pos,m,p in ps:
            if s<=min(pos) and max(pos)<=e: o.setdefault((i,t),{}).setdefault(tuple(pos),m)
    return o
def mine(i): return '; '.join(dict.fromkeys(x['meaning'] for x in T(i)))[:80]
def seen(i): return any(x['status']!='target' for x in K.get(i,[]))
if __name__=='__main__':
    C=json.load(open('site/data/cards.json')); P={p['after']:p for p in json.load(open('pauses.json'))}
    src={c['id']:c for c in json.load(open('cards.json'))}
    fix={'c39':(5144,5161),'c14':(2596,2610),'c41':(1279,1285),'c43':(1361,1366)}
    only=sys.argv[1:]
    for c in C:
        if only and c['id'] not in only: continue
        s,e=fix.get(c['id'],(src.get(c['id'],{}).get('s'),src.get(c['id'],{}).get('e')))
        print(f"\n## {c['rank']} {c['id']} {c['item']} = {c['mean']}{'  [HOLD]' if c['hold'] else ''}{'  [AFTER '+c['after']+']' if c['after'] else ''}\n   {' '.join(w for w,_ in c['text'])}")
        kn=[];no=[]
        for (i,t),v in inside(s,e).items():
            if t=='skip': continue
            m=next(iter(v.values()))
            (kn if known(i) else no).append(f"{i} = {m[:46]}"+(f"  <card: {mine(i)}>" if known(i) else ('  (seen)' if seen(i) else ''))+(' [expr]' if t=='expr' else ''))
        cov={k for (i,t),v in inside(s,e).items() for p in v for k in p}; un=[IT[k]['text'] for k in range(s,e+1) if IT[k]['type']=='word' and k not in cov]
        print('   NOT ON A CARD:',' | '.join(no)); print('   on a card:',' | '.join(kn)); print('   not listed:',un)
