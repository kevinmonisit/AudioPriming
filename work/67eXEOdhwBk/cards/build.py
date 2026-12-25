"""One-off: 5 hand-made test cards -> .apkg + preview page. Run: ../../../.venv/bin/python build.py"""
import base64,hashlib,html,json,sqlite3,subprocess,time,zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
D=Path(__file__).resolve().parent; M=D/'media'
AUD=D.parent/'full.mp3'; VID=Path('/private/tmp/claude-501/s/777750750017/scratchpad/yt-67eX/video.mp4')
YT='https://youtu.be/67eXEOdhwBk'
C=[ # id, start, end, frame, sentence, item, meaning, register, explanation, gloss, scene
('brincos',1639.28,1642.04,1641.95,'—¿Lo mismo que nuestro amigo?<br>—Ojalá, <mark>brincos diera</mark>.','brincos diera','I wish! / If only!','Informal, Mexican',
 'Literally “I would jump (for joy)”: said when something would be great but isn’t going to happen. Said to someone else, <i>¡brincos dieras!</i> means “you wish!”','“The same as our friend?” “Hopefully. I wish!”','The host asks a staff member whether her Christmas bonus will be as big as the deputy’s.'),
('parejo',979.55,981.66,981.15,'Pues yo creo que está mal, debería ser <mark>parejo</mark>.','parejo','even, the same for everyone','Everyday, common in Mexico',
 'From “level, even” (a surface) to “fair, equal”: nobody gets more than anybody else.','Well, I think it’s wrong, it should be the same for everyone.','Asked why deputies get 40 days of bonus pay when everyone else gets 15.'),
('feria',989.04,990.75,990.30,'Pues yo creo que son ciento <mark>y feria</mark>.','(número) y feria','…and something, …and change','Informal, Mexican',
 '<i>Feria</i> is loose change, so a number + <i>y feria</i> is that number “and a bit”. Here: a hundred and something thousand pesos. Like <i>y pico</i>.','Well, I think it’s a hundred and something.','The host suggests her bonus is about 150,000 pesos, and she estimates.'),
('erario',530.47,534.46,533.00,'El año pasado lo entrevistamos, treinta años <mark>mamando del erario</mark> público.','mamar del erario','to live off public money, to milk the public purse','Crude, insulting',
 '<i>Mamar</i> is to suckle and <i>el erario</i> is the public treasury. Used to attack politicians who have lived off taxpayers for years.','We interviewed him last year: thirty years milking the public purse.','The host introduces a veteran politician before going up to him.'),
('mundo',1885.22,1892.05,1888.90,'Normal, la cena con la familia. Sí compro regalitos, este, a amigos y a mis papás, pero <mark>nada del otro mundo</mark>.','nada del otro mundo','nothing special, nothing fancy','Neutral',
 'Literally “nothing from the other world”: ordinary, no big deal.','Just the usual, dinner with the family. I do buy little gifts for friends and my parents, but nothing special.','Asked how he spends Christmas.'),
]
def media(c):
    k,a,b,f=c[:4]; d=b-a
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',f'{d:.3f}','-i',str(AUD),'-ac','1','-af',f'afade=t=in:d=0.02,afade=t=out:st={d-.04:.3f}:d=0.04','-c:a','libmp3lame','-b:a','96k',str(M/f'ap_67eXEOdhwBk_{k}.mp3')],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(f),'-i',str(VID),'-frames:v','1','-vf','scale=800:-1','-q:v','4',str(M/f'ap_67eXEOdhwBk_{k}.jpg')],check=True)
list(ThreadPoolExecutor(5).map(media,C))
def src(c): s=int(c[1]); return f'<a href="{YT}?t={s}">Proyecto Escolar · Incomodando Políticos 3 · {s//60}:{s%60:02d}</a>'
FN=['Sentence','Item','Audio','Image','Meaning','Register','Explanation','Gloss','Scene','Source','AI instructions']
def fields(c):
    k=c[0]; return [c[4],c[5],f'[sound:ap_67eXEOdhwBk_{k}.mp3]',f'<img src="ap_67eXEOdhwBk_{k}.jpg">',c[6],c[7],c[8],c[9],c[10],src(c),'']
CSS='.card{font:20px/1.5 system-ui,sans-serif;text-align:center;max-width:640px;margin:auto;padding:12px}img{max-width:100%;border-radius:6px}mark{background:#ffe48a;color:#16202e;padding:0 2px}.s{font-size:25px;margin:14px 0 8px}.r{opacity:.7;font-size:17px}details{font-size:17px;text-align:left;margin-top:14px}'
BACK='{{Audio}}<div>{{Image}}</div><div class="s">{{Sentence}}</div><div><b>{{Meaning}}</b></div><div class="r">{{Register}}</div><details><summary>More</summary><p>{{Explanation}}</p><p>{{Gloss}}</p><p>{{Scene}}</p><p>{{Source}}</p></details>{{#AI instructions}}<div class="r">AI instructions: {{AI instructions}}</div>{{/AI instructions}}'
now=int(time.time()); MID,DID=1798152001001,1798152001002
model={str(MID):{'id':MID,'name':'audioPrime Listening (test)','type':0,'mod':now,'usn':-1,'sortf':0,'did':DID,'css':CSS,'latexPre':'','latexPost':'','tags':[],'vers':[],'req':[[0,'any',[2]]],
 'flds':[{'name':n,'ord':i,'sticky':False,'rtl':False,'font':'Arial','size':20,'media':[]} for i,n in enumerate(FN)],
 'tmpls':[{'name':'Listening','ord':0,'qfmt':'{{Audio}}','afmt':BACK,'did':None,'bqfmt':'','bafmt':''}]}}
def deck(i,n): return {'id':i,'name':n,'mod':now,'usn':-1,'lrnToday':[0,0],'revToday':[0,0],'newToday':[0,0],'timeToday':[0,0],'collapsed':False,'browserCollapsed':False,'desc':'','dyn':0,'conf':1,'extendNew':0,'extendRev':0}
dconf={'1':{'id':1,'name':'Default','mod':0,'usn':0,'maxTaken':60,'autoplay':True,'timer':0,'replayq':True,'dyn':False,'new':{'bury':False,'delays':[1,10],'initialFactor':2500,'ints':[1,4,0],'order':1,'perDay':20},'rev':{'bury':False,'ease4':1.3,'ivlFct':1,'maxIvl':36500,'perDay':200,'hardFactor':1.2},'lapse':{'delays':[10],'leechAction':1,'leechFails':8,'minInt':1,'mult':0}}}
conf={'nextPos':6,'estTimes':True,'activeDecks':[1],'sortType':'noteFld','timeLim':0,'sortBackwards':False,'addToCur':True,'curDeck':1,'newBury':True,'newSpread':0,'dueCounts':True,'curModel':str(MID),'collapseTime':1200}
db=D/'collection.anki2'; db.unlink(missing_ok=True); q=sqlite3.connect(db)
q.executescript('''CREATE TABLE col(id integer primary key,crt integer not null,mod integer not null,scm integer not null,ver integer not null,dty integer not null,usn integer not null,ls integer not null,conf text not null,models text not null,decks text not null,dconf text not null,tags text not null);
CREATE TABLE notes(id integer primary key,guid text not null,mid integer not null,mod integer not null,usn integer not null,tags text not null,flds text not null,sfld integer not null,csum integer not null,flags integer not null,data text not null);
CREATE TABLE cards(id integer primary key,nid integer not null,did integer not null,ord integer not null,mod integer not null,usn integer not null,type integer not null,queue integer not null,due integer not null,ivl integer not null,factor integer not null,reps integer not null,lapses integer not null,left integer not null,odue integer not null,odid integer not null,flags integer not null,data text not null);
CREATE TABLE revlog(id integer primary key,cid integer not null,usn integer not null,ease integer not null,ivl integer not null,lastIvl integer not null,factor integer not null,time integer not null,type integer not null);
CREATE TABLE graves(usn integer not null,oid integer not null,type integer not null);
CREATE INDEX ix_notes_usn on notes(usn);CREATE INDEX ix_cards_usn on cards(usn);CREATE INDEX ix_revlog_usn on revlog(usn);CREATE INDEX ix_cards_nid on cards(nid);CREATE INDEX ix_cards_sched on cards(did,queue,due);CREATE INDEX ix_revlog_cid on revlog(cid);CREATE INDEX ix_notes_csum on notes(csum);''')
J=json.dumps
q.execute('INSERT INTO col VALUES(1,?,?,?,11,0,0,0,?,?,?,?,?)',(now,now*1000,now*1000,J(conf),J(model),J({'1':deck(1,'Default'),str(DID):deck(DID,'audioPrime test cards')}),J(dconf),'{}'))
for i,c in enumerate(C):
    f=fields(c); n=1798152100000+i
    q.execute('INSERT INTO notes VALUES(?,?,?,?,-1,?,?,?,?,0,?)',(n,f'ap67eX{c[0]}',MID,now,' audioprime test1 ','\x1f'.join(f),c[4],int(hashlib.sha1(c[4].encode()).hexdigest()[:8],16),''))
    q.execute("INSERT INTO cards VALUES(?,?,?,0,?,-1,0,0,?,0,0,0,0,0,0,0,0,'')",(n+100,n,DID,now,i+1))
q.commit(); q.close()
files=sorted(M.iterdir())
with zipfile.ZipFile(D/'incomodando-politicos-5-cards.apkg','w',zipfile.ZIP_DEFLATED) as z:
    z.write(db,'collection.anki2'); z.writestr('media',J({str(i):p.name for i,p in enumerate(files)}))
    for i,p in enumerate(files): z.write(p,str(i))
db.unlink()
b=lambda k,e:base64.b64encode((M/f'ap_67eXEOdhwBk_{k}.{e}').read_bytes()).decode()
rows=''.join(f'''<article><input type="checkbox" checked aria-label="Send {html.escape(c[5])}"><img src="data:image/jpeg;base64,{b(c[0],'jpg')}" alt="Screenshot from the line"><div><p class="s">{c[4]}</p><p><b>{c[5]}</b>: {c[6]} <span class="r">{c[7]}</span></p><audio controls src="data:audio/mpeg;base64,{b(c[0],'mp3')}"></audio><details><summary>More, as on the Anki back</summary><p>{c[8]}</p><p>{c[9]}</p><p>{c[10]}</p><p>{src(c)}</p></details></div></article>''' for c in C)
(D/'preview.html').write_text(f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>5 test cards: Incomodando Políticos 3</title><style>body{{font:16px/1.5 system-ui,sans-serif;margin:0;padding:24px;background:#f4f5f7;color:#16202e}}main{{max-width:980px;margin:auto}}h1{{font-size:24px;margin:0}}article{{background:#fff;border:1px solid #d5dae3;border-radius:10px;padding:18px;margin-top:16px;display:grid;grid-template-columns:20px 340px 1fr;gap:18px;align-items:start}}img{{width:100%;border-radius:6px;display:block}}p{{margin:6px 0}}.s{{font-size:20px;margin-top:0}}mark{{background:#ffe48a;padding:0 2px}}.r{{color:#55607a}}audio{{width:100%;margin-top:6px}}@media(max-width:760px){{body{{padding:12px}}article{{grid-template-columns:1fr}}}}</style></head><body><main><h1>5 test cards from Incomodando Políticos 3</h1><p>In Anki the front is only the audio. Everything shown here is on the back. The checkboxes only show how the website would look; they don’t do anything yet.</p>{rows}</main></body></html>''')
print([ (p.name,p.stat().st_size) for p in sorted(D.iterdir()) if p.is_file()])
