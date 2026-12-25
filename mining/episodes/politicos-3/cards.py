"""Proyecto Escolar, "Incomodando Políticos 3" (YouTube, 33.5 minutes), 2026-12-24. Five cards picked by hand, each with a screenshot from its line.
The rest of the episode has not been read. WORKDIR=... VIDEO=video.mp4 python3 cards.py   (without VIDEO it reuses the saved screenshots) writes site/audio, site/ctx, site/img and politicos-3.json; then merge_shows.py politicos-3."""
import json,os,re,shutil,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); R=H+'/../../../work/67eXEOdhwBk/'; S=os.environ['WORKDIR'].rstrip('/')+'/'; V=os.environ.get('VIDEO'); A=R+'full.mp3'
IT=[x for x in json.load(open(R+'scribe.json'))['words'] if x['type']!='spacing']; SHOW,EP='pe','pe-politicos3'
# start and end were measured in the sound; pic is the second of the screenshot, picked by eye from several
C=[
dict(id='c171',a=1639.28,b=1642.04,pic=1641.95,mk='brincos diera',item='brincos diera',mean='I wish! If only!',en='"The same as our friend?" "Hopefully. I wish!"',note='Mexican, informal. Literally "I would jump (for joy)". Said to someone else, ¡brincos dieras! = you wish!',scene='In the Green party\'s offices, the host asks someone on the staff about this year\'s Christmas bonus.',lv=3,sure=False,why='Well known in Mexico, but only for wishing out loud.',kind='e',v=0,topic='money',have='',uses=['lo mismo que','amigo','ojalá'],assume=[['lo mismo que','the same as'],['amigo','friend']]),
dict(id='c172',a=979.55,b=981.66,pic=981.15,mk='parejo',item='parejo',mean='even, the same for everyone',en='Well, I think it\'s wrong, it should be the same for everyone.',note='',scene='The host says deputies get 40 days of Christmas bonus pay and everyone else gets 15.',lv=2,sure=False,why='The everyday word for "fair, equal" in Mexico.',kind='w',v=0,topic='money',have='pareja = couple',uses=['pues','creer que','creer','estar mal','deber'],assume=[['pues','well, so; your card: because'],['creer que','to think that'],['estar mal','to be wrong, unfair']]),
dict(id='c173',a=989.04,b=990.75,pic=990.30,mk='y feria',item='y feria',mean='and something, and a bit more',en='Well, I think it\'s a hundred and something.',note='Mexican, informal. Feria is loose change. Here: a hundred and something thousand pesos. Same idea as y cacho.',scene='The host asks how big the Christmas bonus will be, and guesses 150,000 pesos.',lv=3,sure=False,why='Useful whenever a number isn\'t exact.',kind='e',v=0,topic='money',have='feria = money, cash; y cacho = and a bit',uses=['pues','creer que','creer','ciento'],assume=[['pues','well, so; your card: because'],['creer que','to think that'],['ciento','a hundred (and...)']]),
dict(id='c174',a=530.47,b=534.46,pic=533.00,mk='mamando del erario público',item='mamar del erario (público)',mean='to live off public money, to milk the taxpayer',en='We interviewed him last year: thirty years milking the public purse.',note='Crude and insulting. El erario = the public treasury.',scene='The host introduces a senator before walking up to him.',lv=4,sure=True,why='Only when people complain about politicians.',kind='e',v=1,topic='politics',have='mamar = to suck',uses=['año','el año pasado','entrevistar'],assume=[['el año pasado','last year'],['entrevistar','to interview']]),
dict(id='c175',a=1885.20,b=1892.05,pic=1888.90,mk='nada del otro mundo',item='nada del otro mundo',mean='nothing special, nothing fancy',en='The usual, dinner with the family. I do buy little presents for friends and my parents, but nothing special.',note='Literally "nothing from the other world".',scene='A follower wants to know how politicians spend Christmas.',lv=3,sure=True,why='Known everywhere, said now and then.',kind='e',v=0,topic='family',have='',uses=['normal','cena','familia','sí','comprar','regalo','regalito','este','amigo','papás'],assume=[['normal','the usual'],['regalito','little present'],['este','um, er'],['amigo','friend'],['papás','parents']]),
]
# what the card says in Spanish, before you tap for the English (D60): the way a Mexican friend would say it, not simplified; it explains and doesn't translate. Every English part needs its Spanish.
ES={
'c171':{'mean': '¡ya quisiera yo! Lo dices cuando algo te encantaría, pero lo ves difícil.', 'scene': 'Andan en las oficinas del Partido Verde, y el conductor le pregunta a alguien que trabaja ahí cuánto le va a tocar de aguinaldo, el dinero extra que te dan en Navidad.', 'note': 'Muy mexicano, informal. O sea: si pasara, hasta brincos daría del gusto. A otra persona le dices «¡brincos dieras!»: ya quisieras.'},
'c172':{'mean': 'igual para todos', 'scene': 'El conductor saca el tema de que a los diputados les dan 40 días de aguinaldo, el dinero extra de Navidad, cuando a todos los demás les tocan 15.', 'have': 'pareja = tu novio o novia, o dos personas que andan juntas'},
'c173':{'mean': 'y un poco más. Lo dices cuando no das la cantidad exacta.', 'scene': 'El conductor quiere saber de cuánto le va a llegar el aguinaldo, el dinero extra de Navidad, y le calcula unos 150 mil pesos.', 'note': 'Muy mexicano, informal. La feria es el cambio, las monedas. Aquí hablan de miles: cien mil y tantos pesos. También se dice «y cacho».', 'have': 'feria = dinero, lana; y cacho = y un poco más'},
'c174':{'mean': 'vivir a costa de los impuestos de todos', 'scene': 'El conductor nos cuenta quién es este senador antes de ir a hablar con él.', 'note': 'Vulgar, y es para insultar. El erario es el dinero público.', 'have': 'mamar = chupar'},
'c175':{'mean': 'nada especial, algo normalito', 'scene': 'Un seguidor del programa quiere saber cómo se la pasan los políticos en Navidad.', 'note': 'Como decir: tampoco es algo de otro planeta.'},
}
for c in C:
    c['es']=ES[c['id']]; assert all(bool(c[k])==bool(c['es'].get(k)) for k in('mean','scene','note','have')),c['id']
# the conversation around the line: first and last word in the transcript, English, 1 = the card's own line. 0 = something left out here.
# As much as it takes to follow the line, so the length differs. The Spanish is copied from the transcript, never typed.
TALK={
'c171':[(4947,4952,'Why do they want you to introduce yourself?'),(4953,4965,'Why? Oh, well, because I support the deputies in the parliamentary group.'),(4966,4974,'So how much are you going to get as a Christmas bonus?'),(4975,4979,'The same as our friend?',1),(4980,4982,'Hopefully. I wish!',1),(4983,4983,'[they laugh]')],
'c172':[(2948,2965,'What do you think about you getting forty days of Christmas bonus, while everyone else gets fifteen?'),(2966,2974,'Well, I think it\'s wrong, it should be the same for everyone.',1)],
'c173':[(2975,2977,'Do you need the bonus?'),(2978,2986,'Oh, of course, everybody needs it.'),(2987,2994,'But how can you not know how much you\'re going to get?'),(2995,2999,'No, well, maybe.'),(3000,3005,'It\'s about a hundred and fifty thousand, right?'),(3006,3013,'Well, I think it\'s a hundred and something.',1),(3014,3019,'I think so. Uh-huh, yes.')],
'c174':[(1589,1594,'OK, we\'re here with "profe" Anaya.'),(1595,1607,'If you remember, we interviewed him last year: thirty years milking the public purse.',1),(1608,1619,'Now it\'s thirty-one. Let\'s see what he thinks about that.'),0,(1623,1636,'Hello, profe Anaya, congratulations, thirty-one years milking the public purse. How does it feel?'),(1637,1638,'Great.')],
'c175':[(5640,5664,'Question: I\'d like to know how those sons of bitches celebrate Christmas. And it\'s not envy, it\'s to know what they spend the money they steal on.'),0,(5721,5741,'The usual, dinner with the family. I do buy little presents for friends and my parents, but nothing special.',1),(5742,5744,'Oh, how lovely.')],
}
def around(i,hl):
    o=[]; last=None
    for t in TALK[i]:
        if not t: o.append(dict(gap=1)); last=None; continue
        a,b,en=t[:3]; who={IT[k]['speaker_id'] for k in range(a,b+1)}; assert len(who)==1,(i,a,who)
        r=dict(es=' '.join(IT[k]['text'].strip() for k in range(a,b+1)),en=en)
        if who!=last: r['new']=1          # someone else talks: a dash
        if len(t)>3:
            r['me']=1; h=' '.join(IT[k]['text'].strip() for k in sorted(hl) if a<=k<=b)
            if h: assert r['es'].count(h)==1; r['hl']=h
        last=who; o.append(r)
    assert sum('hl' in r for r in o)==1,i
    return o
nz=lambda t:re.sub(r'[^a-záéíóúüñ0-9]','',t.lower())
def syl(w):                                        # as in tools/episode/speed.py
    w=re.sub(r'gu(?=[eiéí])','g',re.sub(r'qu(?=[eiéí])','q',nz(w))); w=re.sub(r'y$','i',w); n=0
    for g in re.findall(r'[aeiouáéíóúü]+',w): n+=1+sum(a in 'íú' or b in 'íú' or (a in 'aeoáéó' and b in 'aeoáéó') for a,b in zip(g,g[1:]))
    return max(1,n)
ff=lambda *a:subprocess.run(['ffmpeg','-v','error','-y',*a],check=True)
def make(c):
    i,a,b=c['id'],c.pop('a'),c.pop('b'); D=b-a; pic=c.pop('pic'); mk=[nz(x) for x in c.pop('mk').split()]
    ks=[k for k,x in enumerate(IT) if x['type']=='word' and x['start']>=a-.02 and x['end']<=b+.3 and x['start']<b]; ts=[nz(IT[k]['text']) for k in ks]
    at=next(q for q in range(len(ts)) if ts[q:q+len(mk)]==mk); hl=set(ks[at:at+len(mk)]); sp=[IT[k]['speaker_id'] for k in ks]
    ff('-ss',f'{a:.3f}','-t',f'{D:.3f}','-i',A,'-ac','1','-af',f'loudnorm=I=-17:TP=-1.5,afade=t=in:d=0.02,afade=t=out:st={D-.05:.3f}:d=0.05','-ar','44100','-b:a','96k',S+f'site/audio/{i}.mp3')
    ff('-ss',f'{a-10:.3f}','-t',f'{D+20:.3f}','-i',A,'-ac','1','-af','loudnorm=I=-17:TP=-1.5','-ar','44100','-b:a','64k',S+f'site/ctx/{i}.mp3')
    old=R+'cards/media/ap_67eXEOdhwBk_'+{'c171':'brincos','c172':'parejo','c173':'feria','c174':'erario','c175':'mundo'}[i]+'.jpg'
    if not V: shutil.copy(old,S+f'site/img/{i}.jpg')
    else: ff('-ss',str(pic),'-i',V,'-frames:v','1','-vf','scale=800:450','-q:v','4','-map_metadata','-1',S+f'site/img/{i}.jpg')
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',S+f'site/audio/{i}.mp3','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16)/32768; k=len(x)//96
    pk=np.array([np.sqrt((x[q*k:(q+1)*k]**2).mean()) for q in range(96)]); pk=(pk/pk.max())**.7; ns=len(set(sp))
    gap=sum(max(0,IT[q]['start']-IT[p]['end']) for p,q in zip(ks,ks[1:]) if IT[q]['start']-IT[p]['end']>=.15); talk=IT[ks[-1]]['end']-IT[ks[0]]['start']-gap
    text=[[IT[q]['text'].strip(),int(q in hl)] for q in ks]; text[0][0]=re.sub(r'[a-záéíóúñ]',lambda m:m[0].upper(),text[0][0],count=1,flags=re.I)
    return dict(c,ear=[],text=text,turns=[q for q in range(1,len(sp)) if sp[q]!=sp[q-1]],t=f'{int(a)//60}:{int(a)%60:02d}',d=round(D,1),also='',alone='',easy=round((ns>1)*4+(D>6)*2+D/10,2),sp=ns,spd=round(sum(syl(t) for t in ts)/max(.3,talk),1),
        wave=[int(round(float(p)*100)) for p in pk],mark=[[round(max(0,(IT[q]['start']-a)/D),3),round(min(1,(IT[q]['end']-a)/D),3)] for q in ks if q in hl],hold='',after='',more=[],second=[],show=SHOW,ep=EP,from_=round(a,3),to=round(b,3),ask=0,img=1,talk=around(i,hl))
with ThreadPoolExecutor(3) as ex: out=list(ex.map(make,C))
json.dump(dict(cards=out,unmade=[],waiting=[],skipped=[],probably=[]),open(S+'politicos-3.json','w'),ensure_ascii=False)
for c in out: print(c['id'],c['item'],c['t'],c['d'],'s',c['spd'],'syll/s |',' '.join(('*'+w+'*' if h else w) for w,h in c['text']),c['turns'])
