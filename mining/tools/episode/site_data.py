import json,re,subprocess,shutil,numpy as np,os,concurrent.futures as cf
os.environ.setdefault('KNOWN','../../known_items.csv')
from rated import R
O='site/'; W='../'
IT=[x for x in json.load(open(W+'scribe.json'))['words'] if x['type']!='spacing']; P={p['after']:p for p in json.load(open('pauses.json'))}
C={c['id']:c for c in json.load(open('cards.json'))}; BL={}
for l in open('blind_out.jsonl'):
    if l.strip(): r=json.loads(l); BL[r['id']]=r
FIX={'Viene':'viene','Viene,':'viene,','Parquímovil.':'Parkimóvil.'}
c=C['c39']; c['s']=5144; c['en']='...who are getting pure cash, and in the end they don\'t really know how much money they\'re pocketing.'
T=[[IT[k]['text'].strip(),int(IT[k]['text'].strip()=='clavando.' or (IT[k]['text'].strip()=='se' and k>5155))] for k in range(c['s'],c['e']+1) if IT[k]['type']=='word']; c['text']=T
c['before']=' '.join(IT[k]['text'].strip() for k in range(5130,5144) if IT[k]['type']=='word')
C['c03']['scene']='One host asks what happens if he makes a meme making fun of a politician.'
C['c07']['scene']='About online scams. "Se cae" here means people fall for it.'
C['c21']['scene']='About Day of the Dead traditions, and one more that is disappearing: paying in cash.' if 'efectivo' in C['c21']['en'] else C['c21']['scene']
C['c25']['scene']='The friend who keeps all his money in cash, if cash disappears.'
C['c34']['scene']='About the men who help you park for a tip. How would he get paid without cash?'
C['c16']['scene']='About what the Day of the Dead altar is for.'
out=[]; jobs=[]
def dec(f,sr=16000): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','s16le','-'],capture_output=True).stdout,np.int16)/32768
for l in R.split('\n'):
    i,lv,why,kind,v,topic,have,also=(l.split('|')+['']*8)[:8]; c=C[i]; a,b=P[c['s']-1],P[c['e']]
    t0=max(a['from'],a['to']-0.12); t1=min(b['to'],b['from']+0.18)
    f=O+f'audio/{i}.mp3'
    if i=='c39': subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t0:.3f}','-t',f'{t1-t0:.3f}','-i',W+'full.mp3','-ac','1','-af',f'loudnorm=I=-17:TP=-1.5,afade=t=in:d=0.02,afade=t=out:st={t1-t0-0.05:.3f}:d=0.05','-ar','44100','-b:a','96k',f],check=True)
    else: shutil.copy(f'grade/audio/{i}.mp3',f)
    jobs.append(['ffmpeg','-v','error','-y','-ss',f'{max(0,t0-10):.3f}','-t',f'{t1-max(0,t0-10)+10:.3f}','-i',W+'full.mp3','-ac','1','-af','loudnorm=I=-17:TP=-1.5','-ar','44100','-b:a','64k',O+f'ctx/{i}.mp3'])
    x=dec(f); n=96; k=len(x)//n; pk=np.array([np.sqrt((x[j*k:(j+1)*k]**2).mean()) for j in range(n)]); pk=(pk/pk.max())**.7
    # where the new words fall, from the transcript's word times
    words=[t for t in IT[c['s']:c['e']+1] if t['type']=='word']; assert len(words)==len(c['text']),(i,len(words),len(c['text']))
    D=t1-t0; m=[[round(max(0,(t['start']-t0)/D),3),round(min(1,(t['end']-t0)/D),3)] for t,(w,h) in zip(words,c['text']) if h]
    broken=any('--' in w or w.endswith('-') for w,_ in c['text']); sp=len({t['speaker_id'] for t in words})
    out.append(dict(id=i,item=c['item'],mean=c['mean'],en=c['en'],note=c['note'],scene=c['scene'],ear=c['ear'],text=c['text'],t=c['t'] if i!='c39' else f'{int(t0)//60}:{int(t0)%60:02d}',d=round(D,1),lv=int(lv[0]),sure='?' not in lv,why=why,kind=kind,v=int(bool(v)),topic=topic,have='' if 'may be' in have else have,also=also,alone=BL[i]['clip_alone'],easy=round((sp>1)*4+(D>6)*2+broken*1+bool(also)*1.5+D/10,2),sp=sp,wave=[int(round(float(p)*100)) for p in pk],mark=m,show='nht',ep='nht-cashless',from_=round(t0,3),to=round(t1,3)))
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(lambda j:subprocess.run(j,check=True),jobs))
# order: level, expression first, easier clip, then variety
left=sorted(out,key=lambda c:(c['lv'],c['kind']!='e',c['easy'])); order=[]
while left:
    def ok(c): return not (c['v'] and len(order)>1 and order[-1]['v'] and order[-2]['v']) and not (len(order)>1 and order[-1]['topic']==order[-2]['topic']==c['topic'])
    same=[c for c in left if c['lv']==left[0]['lv']]; c=next((c for c in same if ok(c)),same[0]); order.append(c); left.remove(c)
for n,c in enumerate(order,1): c['rank']=n
# ---- word lists
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from pick import GROUPS; from group import *
items=json.load(open('items.json')); import cards as CC
made={int(l.split('|')[0]) for l in CC.C.split('\n')}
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
json.dump(order,open(O+'data/cards.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(dict(unmade=unmade,waiting=wait,skipped=skipped,probably=prob),open(O+'data/words.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(order),'cards;',len(unmade),'unmade;',len(wait),'waiting;',len(skipped),'skipped;',len(prob),'probably')
for c in order: print(c['rank'],c['id'],c['item'],c['lv'],c['kind'],'V' if c['v'] else '',c['topic'],c['d'],c['easy'],c['mark'][:1])
