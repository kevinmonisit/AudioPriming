import os,json,subprocess,re,numpy as np,concurrent.futures as cf
from cards import C
W='../'
IT=[x for x in json.load(open(W+'scribe.json'))['words'] if x['type']!='spacing']; P={p['after']:p for p in json.load(open('pauses.json'))}
CH=json.load(open(W+'chunks.json')); CH=CH['chunks'] if isinstance(CH,dict) else CH
SCENE={'meter en pedos a alguien':'One host asks what happens if he makes a meme about a politician.','la banda':'About scammers using official logos.','aprovecharse':'About scammers using official logos.','pendejez':'About how easy it is to fall for a scam.','caer (en algo)':'About online scams.','cobrar':'Why welfare scams work so well.','el castre':'About the new law against memes.','meter al bote':'About the new law against memes.','echarle huevos':'About this year\'s Day of the Dead events.','de morro':'About Day of the Dead bread and sweets.','estar mal visto':'About keeping things that belonged to dead relatives.','írsele (algo a alguien)':'About traditions that are disappearing.','un fajo (de billetes)':'A friend kept all his money under his bed.','¿qué pedo?':'A friend kept all his money under his bed.','ya se chingó':'The friend who only has cash, if cash disappears.','y ya':'Shops add 2% if you pay by card.','quitarse':'His toll tag failed at the toll booth.','el poli':'A joke about what to do when the tag fails.','tener saldo':'At the toll booth.','de pura cagada':'At the toll booth, with no money on the tag.','ser un pedo':'','el vato':'Buying beer at a concert. Another seller has the card machine.','caerse con (dinero)':'About a man with a G-Wagon who earns only cash.','clavarse (dinero)':'About people who are paid only in cash.','estar en la pendeja / estar apendejado':'He bought a bus ticket on a fake website.','darle en la madre':'What a cashless Mexico could do to listeners who live there.','loco':'Saying goodbye at the end.','el viene viene':'How would he get paid without cash?','efectivo':'Going to the tortilla shop.','pasarse de lanza':'A joke: a dead relative asks to be remembered more often.'}
FIX={'Viene':'viene','Viene,':'viene,','Parquímovil.':'Parkimóvil.'}
tok=lambda t:re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+",t.lower()); out=[]; jobs=[]; os.makedirs('grade/audio',exist_ok=True)
for n,l in enumerate(C.split('\n'),1):
    p=l.split('|'); s,e=int(p[1]),int(p[2]); a,b=P[s-1],P[e]
    t0=max(a['from'],a['to']-0.12); t1=min(b['to'],b['from']+0.18)
    w=[t for t in IT[s:e+1]]; tg=set(tok(p[4])); text=[]
    for t in w:
        x=t['text'].strip()
        if t['type']!='word': continue
        x=FIX.get(x,x) if p[3] in('el viene viene','una madre') else x
        text.append([x,int(bool(set(tok(x))&tg))])
    # keep only the run of target words nearest each other when a small word (se, de, la, con, y) repeats
    small={'se','de','la','con','y','en','a','no','ya','si','te','qué','al','nos','está'}
    core=[i for i,(x,h) in enumerate(text) if h and not set(tok(x))&small] or [i for i,(x,h) in enumerate(text) if h]
    for i,(x,h) in enumerate(text):
        if h and set(tok(x))&small and min(abs(i-c) for c in core)>4: text[i][1]=0
    i0=max(0,s-14); before=' '.join(t['text'].strip() for t in IT[i0:s] if t['type']=='word')
    after=' '.join(t['text'].strip() for t in IT[e+1:e+11] if t['type']=='word')
    f=f'c{n:02d}'; m=int(t0)
    out.append(dict(id=f,item=p[3],mean=p[5],en=p[6],note=p[7],scene=SCENE.get(p[3],''),ear=p[8].split(';') if len(p)>8 else [],text=text,before=before,after=after,t=f'{m//60}:{m%60:02d}',d=round(t1-t0,1),s=s,e=e,sp=len({t['speaker_id'] for t in w if t['type']=='word'})))
    jobs.append(['ffmpeg','-v','error','-y','-ss',f'{t0:.3f}','-t',f'{t1-t0:.3f}','-i',W+'full.mp3','-ac','1','-af',f'loudnorm=I=-17:TP=-1.5,afade=t=in:d=0.02,afade=t=out:st={max(0,t1-t0-0.05):.3f}:d=0.05','-ar','44100','-b:a','96k',f'grade/audio/{f}.mp3'])
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(lambda j:subprocess.run(j,check=True),jobs))
json.dump(out,open('cards.json','w'),ensure_ascii=False,indent=0)
# check the finished files: quiet at both ends, right length
for c in out:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f"grade/audio/{c['id']}.mp3",'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16)/32768
    r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-7); c['ends']=(round(r(a[320:1120])),round(r(a[-2000:-900]))); 
    print(c['id'],c['item'][:28].ljust(28),c['d'],'s sp',c['sp'],'edge dB',c['ends'],'|',' '.join(('*'+x+'*') if h else x for x,h in c['text']))
