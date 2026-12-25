"""Adds cards to episodes that were already read, without the readers' files or the known list.
WORKDIR=... python3 more_cards.py <episode>=<work folder> [...]   Reads episodes/<episode>/more.txt and WORKDIR/base (the live site's data); writes WORKDIR/site.
Every other word in a clip must be named in more.txt and is looked up in the site's word lists: known -> fine, basic without a card -> an assumption on the card, new -> it stops, unless that card comes first or the card is on hold.
A word number can carry a cut time in seconds (2018@974.82), for a quiet spot the pause finder missed, measured by hand. WORKDIR/<episode>/cards/pauses.json comes from silence.py. Afterwards run talk.py and es.py, as for any card."""
import json,os,re,sys,subprocess,unicodedata,numpy as np,concurrent.futures as cf
S=os.environ['WORKDIR'].rstrip('/')+'/'; O=S+'site/'; H=os.path.dirname(os.path.abspath(__file__))+'/'; R=H+'../../../'
sys.path.insert(0,H)
B=json.load(open(S+'base/cards.json')); W=json.load(open(S+'base/words.json')); ids={c['id'] for c in B}
nz=lambda t:re.sub(r'[^a-z0-9ñ]','',''.join(c for c in unicodedata.normalize('NFD',t.lower().replace('ñ','\1')) if unicodedata.category(c)!='Mn').replace('\1','ñ'))
name=lambda s:re.sub(r'\s+',' ',re.sub(r'^\(?(el|la|los|las|un|una)\)? ','',re.sub(r'\s*\([^)]*\)','',re.sub(r'[¿?¡!.,…"]','',s.lower())))).strip()
KN={name(x['i']) for x in W['skipped']}; PR={}; NEW={name(x['i']) for k in('unmade','waiting') for x in W[k]}
for x in W['probably']: PR.setdefault(name(x['i']),x['m'].split(' (')[0][:50])
CARD={name(c['item']):c['id'] for c in B}; SMALL={'no','sí','así','como','la verdad','aquí'}
def pcm(f,*a): return np.frombuffer(subprocess.run(['ffmpeg','-v','error',*a,'-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True,check=True).stdout,np.int16)/32768
os.makedirs(O+'audio',exist_ok=True); os.makedirs(O+'ctx',exist_ok=True); os.makedirs(O+'data',exist_ok=True); out=[];jobs=[]; EPS={'cashless':('nht','nht-cashless'),'loco':('nht','nht-loco'),'mextalki-192':('mex','mex-192')}
for arg in sys.argv[1:]:
    ep,work=arg.split('='); full=R+f'work/{work}/full.mp3'; os.chdir(S+ep+'/cards'); sys.modules.pop('speed',None); from speed import rate
    IT=[x for x in json.load(open(R+f'work/{work}/scribe.json'))['words'] if x['type']!='spacing']; P={p['after']:p for p in json.load(open('pauses.json'))}
    for l in open(H+f'../../episodes/{ep}/more.txt'):
        if l[0]=='#' or not l.strip(): continue
        f=l.rstrip('\n').split('|'); assert len(f)==18,(f[0],len(f)); i,s,e,mk,item,mean,en,note,scene,lv,why,kind,v,topic,have,after,hold,rest=f; (s,_,ct0),(e,_,ct1)=s.partition('@'),e.partition('@'); s,e=int(s),int(e); assert i not in ids,i; ids.add(i)
        ws=[k for k in range(s,e+1) if IT[k]['type']=='word']; hl=[]; j=0; w=[nz(x) for x in mk.split()]
        for k in ws:
            if j<len(w) and nz(IT[k]['text'])==w[j]: hl.append(k); j+=1
        assert j==len(w),(i,'marked words not found',mk)
        uses=[];assume=[]
        for u in filter(None,rest.split(';')):
            q=name(u); uses.append(u); ok=q in KN or u in SMALL
            if not ok and q in PR: assume.append([u,PR[q]])
            elif not ok: assert (hold or after),(i,u,'is new' if q in NEW else 'is on a card of its own' if q in CARD else 'not in the word lists')
        a=P.get(s-1) or dict(zip(('from','to'),(IT[s-1]['end'],IT[s]['start']))); b=P.get(e) or dict(zip(('from','to'),(IT[e]['end'],IT[e+1]['start'])))
        t0=max(a['from'],a['to']-.12); t1=min(b['to'],b['from']+.18); t0=float(ct0 or t0); t1=float(ct1 or t1); D=t1-t0; fl=O+f'audio/{i}.mp3'
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t0:.3f}','-t',f'{D:.3f}','-i',full,'-ac','1','-af',f'loudnorm=I=-17:TP=-1.5,afade=t=in:d=0.02,afade=t=out:st={D-.05:.3f}:d=0.05','-ar','44100','-b:a','96k',fl],check=True)
        jobs.append(['ffmpeg','-v','error','-y','-ss',f'{max(0,t0-10):.3f}','-t',f'{t1-max(0,t0-10)+10:.3f}','-i',full,'-ac','1','-af','loudnorm=I=-17:TP=-1.5','-ar','44100','-b:a','64k',O+f'ctx/{i}.mp3'])
        x=pcm(fl); n=96; k=len(x)//n; pk=np.array([np.sqrt((x[q*k:(q+1)*k]**2).mean()) for q in range(n)]); pk=(pk/pk.max())**.7
        lev=lambda t:20*np.log10(np.sqrt((x[max(0,int(t*16000)):int(t*16000)+480]**2).mean())+1e-6)      # 30 ms at each edge
        text=[[IT[q]['text'].strip(),int(q in hl)] for q in ws]; sp=[IT[q]['speaker_id'] for q in ws]; ns=len(set(sp)); broken=any('--' in q or q.endswith('-') for q,_ in text)
        out.append(dict(id=i,item=item,mean=mean,en=en,note=note,scene=scene,ear=[],text=text,turns=[q for q in range(1,len(sp)) if sp[q]!=sp[q-1]],t=f'{int(t0)//60}:{int(t0)%60:02d}',d=round(D,1),lv=int(lv),sure=True,why=why,kind=kind,v=int(bool(v)),topic=topic,have=have,also='',alone='',easy=round((ns>1)*4+(D>6)*2+broken+D/10,2),sp=ns,spd=round(rate(s,e),1),wave=[int(round(float(p)*100)) for p in pk],mark=[[round(max(0,(IT[q]['start']-t0)/D),3),round(min(1,(IT[q]['end']-t0)/D),3)] for q in ws if q in hl],hold=hold,after=after,more=[],uses=uses,assume=assume,second=[],show=EPS[ep][0],ep=EPS[ep][1],from_=round(t0,3),to=round(t1,3),ask=0))
        print(f"{i} {item} | {' '.join(t for t,_ in text)} | {D:.1f}s, edges {lev(.03):.0f}/{lev(len(x)/16000-.08):.0f} dB, middle {20*np.log10(np.sqrt((x**2).mean())):.0f} | {'real pause' if s-1 in P else 'set by hand' if ct0 else 'NO PAUSE BEFORE'}, {'real pause' if e in P else 'set by hand' if ct1 else 'NO PAUSE AFTER'} | assumes {[a for a,_ in assume]}{' | after '+after if after else ''}{' | HOLD '+hold if hold else ''}")
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(lambda j:subprocess.run(j,check=True),jobs))
json.dump(out,open(S+'more.json','w'),ensure_ascii=False); print(len(out),'cards')
