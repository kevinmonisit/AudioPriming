"""Adds the conversation around each card's line (D56). python3 talk.py cards.json <episode folder> <work folder> [...more pairs]
Reads mining/episodes/<episode>/talk.txt: a card id, then lines "first-last | English". * = the card's own line, ... = something left out.
The numbers count the words in scribe.json (without spaces). The Spanish is copied from there, never typed. It stops if anything doesn't fit."""
import json,os,re,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../'); nz=lambda t:re.sub(r'[^a-záéíóúüñ0-9]','',t.lower())
def read(f):
    o={};cur=None
    for n,l in enumerate(open(f),1):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        if re.fullmatch(r'c\d+',l): assert l not in o,l; cur=o[l]=[]; continue
        if l=='...': cur.append(None); continue
        m=re.fullmatch(r'(\d+)-(\d+)(\*?) \| (.+)',l); assert m,(f,n,l); cur.append((int(m[1]),int(m[2]),bool(m[3]),m[4]))
    return o
def spots(c,IT):                                   # where the card's own words are in the transcript
    want=[nz(w) for w,_ in c['text']]; ks=[k for k,x in enumerate(IT) if x['type']=='word' and x['start']>=c['from_']-1 and x['end']<=c['to']+1.5]; got=[nz(IT[k]['text']) for k in ks]
    fit=[q for q in range(len(got)-len(want)+1) if sum(a==b for a,b in zip(got[q:],want))>=len(want)-1]; assert fit,(c['id'],want,got)
    q=min(fit,key=lambda q:abs(IT[ks[q]]['start']-c['from_'])); return ks[q:q+len(want)]
def build(c,rows,IT):
    own=spots(c,IT); hl=[k for k,(_,h) in zip(own,c['text']) if h]; o=[];last=None;end=-1
    for r in rows:
        if r is None: o.append(dict(gap=1)); last=None; continue
        a,b,me,en=r; who={IT[k]['speaker_id'] for k in range(a,b+1)}; assert len(who)==1 and a<=b and a>end,(c['id'],r,who,end)
        assert o==[] or o[-1].get('gap') or a==end+1,(c['id'],'words skipped without ...',end,a); assert me==any(a<=k<=b for k in own),(c['id'],'own line marked wrong',r)
        end=b; t=dict(es=' '.join(IT[k]['text'].strip() for k in range(a,b+1)),en=en)
        if who!=last: t['new']=1
        last=who
        if me:
            t['me']=1; mark=[(IT[k]['text'].strip(),int(k in hl)) for k in range(a,b+1)]; runs=[]
            for w,h in mark:                       # the new words can stand apart: "agarré un poco de hate"
                if runs and runs[-1][1]==h: runs[-1][0]+=' '+w
                else: runs.append([w,h])
            if any(h for _,h in runs):
                if len(runs)<=3 and sum(h for _,h in runs)==1 and t['es'].count(next(w for w,h in runs if h))==1: t['hl']=next(w for w,h in runs if h)
                else: t['runs']=runs
        o.append(t)
    marked=sum(q[1]*len(q[0].split()) for t in o for q in t.get('runs',[[t.get('hl',''),1]])); assert marked==len(hl),(c['id'],'new words outside the line',marked,len(hl))
    return o
if __name__=='__main__':
    p=sys.argv[1]; C=json.load(open(p)); by={c['id']:c for c in C}; n=0
    for ep,work in zip(sys.argv[2::2],sys.argv[3::2]):
        IT=[x for x in json.load(open(R+f'work/{work}/scribe.json'))['words'] if x['type']!='spacing']
        for i,rows in read(R+f'mining/episodes/{ep}/talk.txt').items(): by[i]['talk']=build(by[i],rows,IT); n+=1
    json.dump(C,open(p,'w'),ensure_ascii=False,separators=(',',':')); print(n,'conversations; cards without one:',[c['id'] for c in C if not c.get('talk')])
