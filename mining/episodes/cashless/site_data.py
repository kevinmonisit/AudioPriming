import json,re,subprocess,shutil,numpy as np,os,concurrent.futures as cf
os.environ.setdefault('KNOWN','../../known_items.csv')
from rated import R
O='site/'; W='../'
IT=[x for x in json.load(open(W+'scribe.json'))['words'] if x['type']!='spacing']; P={p['after']:p for p in json.load(open('pauses.json'))}
C={c['id']:c for c in json.load(open('cards.json'))}; BL={}
for l in open('blind_out.jsonl'):
    if l.strip(): r=json.loads(l); BL[r['id']]=r
FIX={'Viene':'viene','Viene,':'viene,','Parquímovil.':'Parkimóvil.'}
# ---- Dec 24, after "makes this more than i+1" (feedback F2)
def recut(i,s0,e0,en,hl):
    c=C[i]; c['s'],c['e'],c['en']=s0,e0,en; c['text']=[[FIX.get(x,x),int(k in hl)] for k in range(s0,e0+1) if IT[k]['type']=='word' for x in [IT[k]['text'].strip()]]
    c['before']=' '.join(IT[k]['text'].strip() for k in range(s0-14,s0) if IT[k]['type']=='word')
recut('c14',2596,2610,"Exactly, really colorful. And so, I mean, that's cool, because it also...",{2606,2607})
recut('c41',1279,1285,"...I was spaced out, I didn't even notice.",{1279,1280,1281})
C['c43']=dict(C['c35'],id='c43'); recut('c43',1361,1366,"...that it said... not ado.com.mx, it said some other thing.",{1365,1366})
C['c43'].update(mean='a thing, whatever thing',note='Vulgar, but heard all the time. Otra madre = some other thing.',scene='He bought a bus ticket on a fake website and didn\'t notice the address. ADO is a real bus company.',ear=[])
from cards2 import C2
R2=[]; ITEM2={}
def places(s0,e0,words):
    w=[I0.nz(x) for x in words.split()]; tk=[(k,I0.nz(IT[k]['text'])) for k in range(s0,e0+1) if IT[k]['type']=='word']; hl=set(); a=0
    while a<len(tk):
        if tk[a][1]!=w[0]: a+=1; continue
        pos=[tk[a][0]]; j=a
        for x in w[1:]:
            n=next((m for m in range(j+1,min(len(tk),j+5)) if tk[m][1]==x),None)
            if n is None: break
            pos.append(tk[n][0]); j=n
        else: hl|=set(pos); a=j
        a+=1
    assert hl,(words,[x for _,x in tk]); return hl
import iplus1 as I0
for l in C2.split('\n'):
    i,s0,e0,ix,mk,item,mean,en,note,scene,lv,why,kind,v,topic,have=l.split('|'); s0,e0=int(s0),int(e0)
    C[i]=dict(id=i,item=item,mean=mean,note=note,scene=scene,ear=[],s=s0,e=e0); recut(i,s0,e0,en,places(s0,e0,mk)); ITEM2[i]=int(ix)
    R2.append('|'.join([i,lv,why,kind,v,topic,have,'']))
END={'c43':531.845}            # no pause here, but the word fades out fully before the other host speaks
RE={'c14','c41','c43','c13','c12'}|set(ITEM2)
recut('c13',2310,2314,"As a kid I didn't like it.",{2310,2311})
recut('c12',1712,1723,"I mean, there are already some events that are, like, a given.",{1722,1723})
C['c12']['scene']='About Day of the Dead events that happen every year.'
C['c12']['note']='It always happens; nobody has to ask.'
# a second new thing that isn't a name, doesn't look like English and isn't on one of your cards
HOLD={'c35':"jugar al abogado del diablo = to play devil's advocate",'c08':'(pensión del) bienestar = welfare (pension)','c10':'aplicar una ley = to enforce a law','c17':'o bueno = or rather (correcting yourself)','c23':'un chingo de = a ton of (vulgar); billete = bill',
'c27':'chingado (before a noun) = damn; el tag = toll tag','c29':'el tag = toll tag; reflejar = to show up','c30':'así como que = sort of like','c31':'ve y pídele = go and ask him','c32':'terminal = card reader; asegurarse de que = to make sure','c34':'qué va a pasar con = what will become of','c36':'ser un pedo = to be a hassle; ¡puta! = damn!','c42':'ahora sí que = well, as they say'}
AFTER={'c37':'c22','c21':'c22','c11':'c16','c52':'c51'}   # the second new word has a card of its own, which comes first
C['c03']['scene']='One host asks what happens if he makes a meme making fun of a politician.'
C['c07']['scene']='About online scams. "Se cae" here means people fall for it.'
C['c21']['scene']='About Day of the Dead traditions, and one more that is disappearing: paying in cash.' if 'efectivo' in C['c21']['en'] else C['c21']['scene']
C['c25']['scene']='The friend who keeps all his money in cash, if cash disappears.'
C['c34']['scene']='About the men who help you park for a tip. How would he get paid without cash?'
C['c16']['scene']='About what the Day of the Dead altar is for.'
from speed import rate
CUT=json.load(open('cut.json')) if os.path.exists('cut.json') else {}
out=[]; jobs=[]
# ---- i+1: every other word AND expression in the clip, against your cards (feedback F3)
import iplus1 as I
NEW={I.canon(k) for _,rr in __import__('pick').GROUPS for x in rr for k in x['keys']}
SMALL={'no','sí','si','y pues','pues sí','muy','otro','para + infinitivo'}; HAVE={'neta'}     # neta: on your cards as "la neta" and "es neta"
# on a card of yours, but with another meaning than here: shown as assumed too
OTHER={'c06':[['agarrar','to catch someone; your card: to grab']],'c15':[['ahí','just (softens it); your card: there']],'c28':[['traer','to have on you; your card: to bring'],['pues','well, so; your card: because']],
'c12':[['pues','well, so; your card: because']],'c16':[['pues','well, so; your card: because']],'c19':[['pues','well, so; your card: because']]}
BAD=[]; DECIDED={'c01','c02','c03'}    # you decided on these before the check existed
AFTEROK={'c37':{'efectivo','en efectivo'},'c21':{'efectivo'},'c11':{'megaofrenda','ofrenda'},'c52':{'pareja'},'c54':{'efectivo','en efectivo','pago en efectivo'}}
def check(i,c):
    word=[k for k in range(c['s'],c['e']+1) if IT[k]['type']=='word']; tg={k for k,(w,h) in zip(word,c['text']) if h}; assume=[]; second=[]; uses=[]
    for (n,t),v in I.inside(c['s'],c['e']).items():
        if t=='skip' or all(set(p)&tg for p in v): continue
        uses.append(n)
        if I.known(n) or n in HAVE: continue
        m=next(m for p,m in v.items() if not set(p)&tg)
        if n in NEW: second.append(n)
        elif n not in SMALL: assume.append([n,m.split(' (')[0][:50]])
    # an expression made of listed words: show the expression, not both
    assume=[a for a in assume if not any(a[0]!=b[0] and re.search(r'(^| )'+re.escape(a[0])+r'( |$)',b[0]) for b in assume)]
    if second and i not in HOLD and i not in DECIDED: (BAD.append((i,c['item'],second)) if i not in AFTER or set(second)-AFTEROK[i] else None)
    return dict(uses=uses,assume=assume+OTHER.get(i,[]),second=[] if i not in DECIDED else sorted(set(second)))
ALL=json.load(open('items.json')); import cards as CC0
ITEM={f'c{n:02d}':int(l.split('|')[0]) for n,l in enumerate(CC0.C.split('\n'),1)}; ITEM['c43']=ITEM['c35']; ITEM.update(ITEM2)
def others(a,b,me): return list(dict.fromkeys((it['show'],it['mean']) for n,it in enumerate(ALL) if n!=me and it['show']!='otra madre' for w in it['occ'].values() if w and a<=min(w) and max(w)<=b))
def dec(f,sr=16000): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','s16le','-'],capture_output=True).stdout,np.int16)/32768
for l in R.split('\n')+R2:
    i,lv,why,kind,v,topic,have,also=(l.split('|')+['']*8)[:8]; c=C[i]; a=P[c['s']-1]; b=P.get(c['e']) or dict(to=END[i],**{'from':END[i]-.18})
    t0=max(a['from'],a['to']-0.12); t1=min(b['to'],b['from']+0.18)
    f=O+f'audio/{i}.mp3'
    key_=f'{t0:.3f}-{t1:.3f}'; fresh_=CUT.get(i)!=key_; CUT[i]=key_
    if i in RE and not fresh_ and os.path.exists(f): pass
    elif i in RE: subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t0:.3f}','-t',f'{t1-t0:.3f}','-i',W+'full.mp3','-ac','1','-af',f'loudnorm=I=-17:TP=-1.5,afade=t=in:d=0.02,afade=t=out:st={t1-t0-0.05:.3f}:d=0.05','-ar','44100','-b:a','96k',f],check=True)
    else: shutil.copy(f'grade/audio/{i}.mp3',f)
    if fresh_ or not os.path.exists(O+f'ctx/{i}.mp3'): jobs.append(['ffmpeg','-v','error','-y','-ss',f'{max(0,t0-10):.3f}','-t',f'{t1-max(0,t0-10)+10:.3f}','-i',W+'full.mp3','-ac','1','-af','loudnorm=I=-17:TP=-1.5','-ar','44100','-b:a','64k',O+f'ctx/{i}.mp3'])
    x=dec(f); n=96; k=len(x)//n; pk=np.array([np.sqrt((x[j*k:(j+1)*k]**2).mean()) for j in range(n)]); pk=(pk/pk.max())**.7
    # where the new words fall, from the transcript's word times
    words=[t for t in IT[c['s']:c['e']+1] if t['type']=='word']; assert len(words)==len(c['text']),(i,len(words),len(c['text']))
    D=t1-t0; m=[[round(max(0,(t['start']-t0)/D),3),round(min(1,(t['end']-t0)/D),3)] for t,(w,h) in zip(words,c['text']) if h]
    broken=any('--' in w or w.endswith('-') for w,_ in c['text']); sp=len({t['speaker_id'] for t in words})
    out.append(dict(id=i,item=c['item'],mean=c['mean'],en=c['en'],note=c['note'],scene=c['scene'],ear=c['ear'],text=c['text'],turns=[k for k in range(1,len(words)) if words[k]['speaker_id']!=words[k-1]['speaker_id']],t=c['t'] if i not in RE else f'{int(t0)//60}:{int(t0)%60:02d}',d=round(D,1),lv=int(lv[0]),sure='?' not in lv,why=why,kind=kind,v=int(bool(v)),topic=topic,have='' if 'may be' in have else have,also=also,alone=BL.get(i,{}).get('clip_alone',''),easy=round((sp>1)*4+(D>6)*2+broken*1+bool(also)*1.5+D/10,2),sp=sp,spd=round(rate(c['s'],c['e']),1),wave=[int(round(float(p)*100)) for p in pk],mark=m,hold=HOLD.get(i,''),after=AFTER.get(i,''),more=[[n,m] for n,m in others(c['s'],c['e'],ITEM[i])],**check(i,c),show='nht',ep='nht-cashless',from_=round(t0,3),to=round(t1,3)))
for b in BAD: print('NOT i+1:',b)
if BAD: raise SystemExit(1)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(lambda j:subprocess.run(j,check=True),jobs))
# order: level, expression first, easier clip, then variety
# a word the learner asked for on the website comes first of all. Speed (spd) is measured but not used for the order yet: see docs/decisions.md, D48
ASKED={'c77'}
for c in out: c['ask']=int(c['id'] in ASKED)
left=sorted(out,key=lambda c:(not c['ask'],c['lv'],c['kind']!='e',c['easy'])); order=[]
while left:
    def ok(c): return not (c['v'] and len(order)>1 and order[-1]['v'] and order[-2]['v']) and not (len(order)>1 and order[-1]['topic']==order[-2]['topic']==c['topic'])
    same=[c for c in left if (c['ask'],c['lv'])==(left[0]['ask'],left[0]['lv'])]; c=next((c for c in same if ok(c)),same[0]); order.append(c); left.remove(c)
for n,c in enumerate(order,1): c['rank']=n
# ---- word lists
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from pick import GROUPS; from group import *
items=json.load(open('items.json')); import cards as CC
made={int(l.split('|')[0]) for l in CC.C.split('\n')}|set(ITEM2.values())
used={canon(k) for _,rr in GROUPS for r in rr for k in r['keys']}
rows=[(g,r) for g,rr in GROUPS for r in rr]; assert len(rows)==len(items)
show={r['show']:r for _,r in rows}
import csv
def yours(i): return '; '.join(dict.fromkeys(re.sub(r'\s+',' ',x['meaning']) for x in T(canon(i))))[:90]
unmade=[];wait=[]
idx=[it['show'] for it in items]
for n,it in enumerate(items):
    r=show[it['show']]; e=dict(i=it['show'],m=it['mean'],l=LN[r['line']][1],g=it['g'],h=yours(it['show']))
    if n in made: continue
    (unmade if it['spans'] else wait).append(e)
skipped=[]
for i,g in sorted(G.items()):
    if i in used or not known(i) or i in('papel','facultad','red','medio'): continue
    m,ln=max(g['m'].items(),key=lambda kv:len(kv[1])); skipped.append(dict(i=i,m=m.split(';')[0][:70],h=yours(i),l=LN[min(ln)][1],n=sum(len(v) for v in g['m'].values())))
rest=json.load(open('list.json'))['rest']; prob=[]
for i,m in rest:
    g=G[i]; ln=min(min(v) for v in g['m'].values()); prob.append(dict(i=i,m=m,l=LN[ln][1]))
clip=lambda s:s if len(s)<230 else s[:228]+'…'
for a in (unmade,wait,skipped,prob):
    for e in a: e['l']=clip(e['l'])
json.dump(CUT,open('cut.json','w'))
json.dump(order,open(O+'data/cards.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(dict(unmade=unmade,waiting=wait,skipped=skipped,probably=prob),open(O+'data/words.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(order),'cards;',len(unmade),'unmade;',len(wait),'waiting;',len(skipped),'skipped;',len(prob),'probably')
for c in order: print(c['rank'],c['id'],c['item'],c['lv'],c['kind'],'V' if c['v'] else '',c['topic'],c['d'],c['easy'],c['mark'][:1])
