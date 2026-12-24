"""Adds Loco México Mágico and Mextalki to the website data: cuts clips, joins the cards into one ranked line, and adds both word lists."""
import json,re,os,sys,subprocess,numpy as np,concurrent.futures as cf,importlib,io,contextlib
S=os.environ['WORKDIR']+'/'   # holds new/<episode>/cards, base/ (the site data before) and site/
EPS=dict(loco=('nht','nht-loco'),mex=('mex','mex-192'))
HOLD={'c151':'operativo = police operation'}; AFTER={'c153':'c130','c164':'c130','c169':'c130'}; DROP=set(json.load(open(S+'new/drop.json'))) if os.path.exists(S+'new/drop.json') else set()
which=sys.argv[1]; os.chdir(S+f'new/{which}/cards'); sys.path.insert(0,'.')
with contextlib.redirect_stdout(io.StringIO()):
    import iplus1 as I; from speed import rate; from mycards import C; from pick import GROUPS; from group import *
IT=I.IT; P={p['after']:p for p in json.load(open('pauses.json'))}; show,ep=EPS[which]; out=[]; jobs=[]
def dec(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16)/32768
SMALL={'no','sí','si','ah','muy','otro','bueno','okey','ok','ajá','y','ser de chocolate','eh'}
LV=json.load(open(S+'new/x.json')) if 0 else {}
for l in C.split('\n'):
    i,s,e,mk,item,mean,en,note,scene,lv,why,kind,v,topic,have=l.split('|'); s,e=int(s),int(e)
    if i in DROP: continue
    ws=[k for k in range(s,e+1) if IT[k]['type']=='word']; w=[I.nz(x) for x in mk.split()]; hl=set(); j=0; best=None
    for a in range(len(ws)):                       # the closest run of the marked words
        if I.nz(IT[ws[a]]['text'])!=w[0]: continue
        pos=[a]
        for x in w[1:]:
            n=next((m for m in range(pos[-1]+1,min(len(ws),pos[-1]+5)) if I.nz(IT[ws[m]]['text'])==x),None)
            if n is None: break
            pos.append(n)
        else: hl|={ws[p] for p in pos}
    assert hl,i
    a=P.get(s-1) or dict(to=IT[s]['start']-.02,**{'from':IT[s]['start']-.12}); b=P[e]
    t0=max(a['from'],a['to']-.12); t1=min(b['to'],b['from']+.18); f=O+f'audio/{i}.mp3'; D=t1-t0
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t0:.3f}','-t',f'{D:.3f}','-i','../full.mp3','-ac','1','-af',f'loudnorm=I=-17:TP=-1.5,afade=t=in:d=0.02,afade=t=out:st={D-.05:.3f}:d=0.05','-ar','44100','-b:a','96k',f],check=True)
    jobs.append(['ffmpeg','-v','error','-y','-ss',f'{max(0,t0-10):.3f}','-t',f'{t1-max(0,t0-10)+10:.3f}','-i','../full.mp3','-ac','1','-af','loudnorm=I=-17:TP=-1.5','-ar','44100','-b:a','64k',O+f'ctx/{i}.mp3'])
    x=dec(f); n=96; k=len(x)//n; pk=np.array([np.sqrt((x[q*k:(q+1)*k]**2).mean()) for q in range(n)]); pk=(pk/pk.max())**.7
    text=[[IT[q]['text'].strip(),int(q in hl)] for q in ws]; sp=[IT[q]['speaker_id'] for q in ws]; uses=[];assume=[]
    for (nm,t),vv in I.inside(s,e).items():
        if t=='skip' or all(set(p)&hl for p in vv): continue
        uses.append(nm)
        if not I.known(nm) and nm not in SMALL: assume.append([nm,next(m for p,m in vv.items() if not set(p)&hl).split(' (')[0][:50]])
    assume=[q for q in assume if not any(q[0]!=r[0] and re.search(r'(^| )'+re.escape(q[0])+r'( |$)',r[0]) for r in assume)]
    if i in HOLD: assume=[q for q in assume if q[0] not in HOLD[i]]
    broken=any('--' in q or q.endswith('-') for q,_ in text); ns=len(set(sp))
    out.append(dict(id=i,item=item,mean=mean,en=en,note=note,scene=scene,ear=[],text=text,turns=[q for q in range(1,len(sp)) if sp[q]!=sp[q-1]],t=f'{int(t0)//60}:{int(t0)%60:02d}',d=round(D,1),lv=int(lv),sure=True,why=why,kind=kind,v=int(bool(v)),topic=topic,have=have,also='',alone='',easy=round((ns>1)*4+(D>6)*2+broken+D/10,2),sp=ns,spd=round(rate(s,e),1),wave=[int(round(float(p)*100)) for p in pk],mark=[[round(max(0,(IT[q]['start']-t0)/D),3),round(min(1,(IT[q]['end']-t0)/D),3)] for q in ws if q in hl],hold=HOLD.get(i,''),after=AFTER.get(i,''),more=[],uses=uses,assume=assume,second=[],show=show,ep=ep,from_=round(t0,3),to=round(t1,3),ask=0))
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(lambda j:subprocess.run(j,check=True),jobs))
# word lists
made={c['item'] for c in out}; its=json.load(open('items.json')); mk={canon(l.split('|')[4]) for l in C.split('\n')}; al={canon(x) for c in out for x in [re.sub(r'^\(?(el|la|los|las|un|una)\)? ','',c['item'])]}
def ln(n): t=LN[n][1]; return t if len(t)<230 else t[:228]+'…'
un=[];wait=[]
for x in its:
    if x['show'] in made or canon(re.sub(r'^\(?(el|la|los|las|un|una)\)? ','',x['show'])) in al: continue
    e=dict(i=x['show'],m=x['mean'],l=ln(x['line']),g=x['g'],h='; '.join(dict.fromkeys(q['meaning'] for q in T(canon(x['keys'][0]))))[:90],ep=ep); (un if x['spans'] else wait).append(e)
used={canon(k) for _,R in GROUPS for r in R for k in r['keys']}; sk=[];pr=[]
for i,g in sorted(G.items()):
    m,l=max(g['m'].items(),key=lambda kv:len(kv[1])); m=m.split(';')[0][:70]
    if i in used: continue
    if known(i): sk.append(dict(i=i,m=m,h='; '.join(dict.fromkeys(q['meaning'] for q in T(i)))[:90],l=ln(min(l)),n=sum(map(len,g['m'].values())),ep=ep))
    else: pr.append(dict(i=i,m=m,l=ln(min(l)),ep=ep))
json.dump(dict(cards=out,unmade=un,waiting=wait,skipped=sk,probably=pr),open(S+f'new/{which}.json','w'),ensure_ascii=False); print(which,len(out),'cards',len(un),'no card',len(wait),'waiting',len(sk),'skipped',len(pr),'probably')
