"""How fast is a clip? Syllables per second, leaving out pauses of 0.15 s or more. Less exact under 2 seconds.
Every card gets it as "spd"; it isn't used for the order yet (docs/decisions.md, D48). Run alone: the episode's range, then its cards from slow to fast."""
import json,re,statistics as st
IT=[x for x in json.load(open('../scribe.json'))['words'] if x['type']!='spacing']; PZ=json.load(open('pauses.json'))
DIG={'32':4,'25':4,'2026':8}
def syl(w):
    d=re.sub(r'\D','',w)
    if d: return DIG.get(d,3*len(d)//2+1)
    w=re.sub(r'[^a-záéíóúüñ]','',w.lower()); w=re.sub(r'qu(?=[eiéí])','q',w); w=re.sub(r'gu(?=[eiéí])','g',w); w=re.sub(r'y$','i',w)
    n=0;prev=''
    for g in re.findall(r'[aeiouáéíóúü]+',w):
        k=1
        for a,b in zip(g,g[1:]):
            if a in 'íú' or b in 'íú' or (a in 'aeoáéó' and b in 'aeoáéó'): k+=1
        n+=k
    return max(1,n) if w else 0
NUM={'ado.com.mx,':8}
def rate(s,e):
    w=[k for k in range(s,e+1) if IT[k]['type']=='word']; a,b=IT[w[0]]['start'],IT[w[-1]]['end']
    gap=sum(max(0,min(b,p['to'])-max(a,p['from'])) for p in PZ if p['to']-p['from']>=.15)
    return sum(NUM.get(IT[k]['text'],syl(IT[k]['text'])) for k in w)/max(.3,b-a-gap)
if __name__=='__main__':
    # the whole episode, in stretches of about 12 words by one speaker
    W=[k for k in range(len(IT)) if IT[k]['type']=='word' and True]; al=[]; by={}
    for i in range(0,len(W)-12,12):
        g=W[i:i+12]
        if len({IT[k]['speaker_id'] for k in g})==1: r=rate(g[0],g[-1]); al.append(r); by.setdefault(IT[g[0]]['speaker_id'],[]).append(r)
    q=lambda a,p:sorted(a)[int(len(a)*p)]
    print('episode syll/s: slow 10%',round(q(al,.1),1),'middle',round(q(al,.5),1),'fast 10%',round(q(al,.9),1),{k:(len(v),round(st.median(v),1)) for k,v in by.items()})
    for c in sorted(json.load(open('site/data/cards.json')),key=lambda c:c['spd']): print(f"{c['spd']:4.1f}  L{c['lv']} place {c['rank']:2}  {c['id']} {c['item']:<28}{'HOLD ' if c['hold'] else ''}| {' '.join(w for w,_ in c['text'])[:80]}")
