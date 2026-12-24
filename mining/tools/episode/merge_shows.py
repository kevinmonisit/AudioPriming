"""WORKDIR=... python3 merge_shows.py loco mextalki-192: base/ (the site data so far) plus these episodes -> site/data. Useful words first, shows take turns."""
import json,re,os,sys
S=os.environ['WORKDIR'].rstrip('/')+'/'; B=json.load(open(S+'base/cards.json')); W=json.load(open(S+'base/words.json')); N=[json.load(open(S+f'{d}.json')) for d in sys.argv[1:]]; OTHER=set(json.load(open(S+'othernew.json')))
nz=lambda s:re.sub(r'^\(?(el|la|los|las|un|una)\)? ','',re.sub(r'\s*\([^)]*\)','',re.sub(r'[¿?¡!.,…"]','',s.lower()))).strip()
cards=B+[c for n in N for c in n['cards']]; assert len({c['id'] for c in cards})==len(cards); have={nz(c['item']) for c in cards}
for c in cards: c.setdefault('ask',0)
left=sorted(cards,key=lambda c:(not c['ask'],c['lv'],c['kind']!='e',c['easy'])); order=[]
while left:            # useful first; never three in a row on one topic or from one show, nor three vulgar ones, if the level has another
    def bad(c): o=order[-2:]; return len(o)==2 and (3*(c['v'] and o[0]['v'] and o[1]['v'])+2*(o[0]['topic']==o[1]['topic']==c['topic'])+2*(o[0]['show']==o[1]['show']==c['show']))
    same=[c for c in left if (c['ask'],c['lv'])==(left[0]['ask'],left[0]['lv'])]; c=min(same,key=lambda c:(bad(c) or 0)); order.append(c); left.remove(c)
for n,c in enumerate(order,1): c['rank']=n
out={}
for k in('unmade','waiting','skipped','probably'):
    o=[];seen={}
    for x in [dict(x,ep=x.get('ep','nht-cashless')) for x in W[k]]+[x for n in N for x in n[k]]:
        q=nz(x['i'])
        if k in('unmade','waiting','probably') and q in have: continue
        if k=='probably' and x['ep']!='nht-cashless' and (q in OTHER or x['i'] in OTHER or q in {nz(y['i']) for y in out['unmade']+out['waiting']}): continue
        if q in seen: seen[q]['eps']=sorted({*seen[q].get('eps',[seen[q]['ep']]),x['ep']}); continue
        x=dict(x); seen[q]=x; o.append(x)
    out[k]=o
out['waiting']=[x for x in out['waiting'] if nz(x['i']) not in {nz(y['i']) for y in out['unmade']}]
json.dump(order,open(S+'site/data/cards.json','w'),ensure_ascii=False,separators=(',',':')); json.dump(out,open(S+'site/data/words.json','w'),ensure_ascii=False,separators=(',',':'))
import shutil; shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../episodes/shows.json'),S+'site/data/shows.json')
r=[c for c in order if not c['hold'] and not c['after'] and c['id'] not in('c01','c03','c35') and not c['ear']]; print(len(order),'cards',len(r),'ready',{k:len(v) for k,v in out.items()}); print([(c['item'],c['lv'],c['show']) for c in r[:20]]); print({s:sum(c['show']==s for c in r) for s in {c['show'] for c in r}})
print('same item twice:',[i for i in {nz(c['item']) for c in cards} if sum(nz(c['item'])==i for c in cards)>1])
