from pick import *
used={canon(k) for _,R in GROUPS for r in R for k in r['keys']}
W=json.load(open('../chunks.json')); W=W['chunks'] if isinstance(W,dict) else W
S=[x for x in json.load(open('../scribe.json'))['words'] if x['type']!='spacing']
def tm(l): t=int(S[W[l]['i0']]['start']); return f'{t//60}:{t%60:02d}'
tok=lambda t:re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+|\d+",t)
data=[]
for n,R in GROUPS:
    o=[]
    for r in R:
        ks=[canon(k) for k in r['keys']]; words=set()
        for e in E:
            if e['t']!='skip' and canon(e['item'])==ks[0]:
                for l,w in e['places']:
                    if l==r['line']: words|={x.lower() for x in tok(w)}
        l=r['line']; txt=LN[l][1]
        before=LN[l-1][1] if LN[l-1][0]==LN[l][0] else ''; after=LN[l+1][1] if LN[l+1][0]==LN[l][0] else ''
        o.append(dict(id=re.sub(r'\W+','-',r['show'].lower()).strip('-')+f'-{l}',s=r['show'],m=r['mean'],n=r['note'],t=tm(l),b=before,x=txt,a=after,w=sorted(words)))
    data.append(dict(g=n,r=o))
rest=[]
for i,g in sorted(G.items()):
    if i in used: continue
    if known(i) and i not in ('papel','facultad','red','medio'): continue
    if i in ('catita','marquesa','unos','mhm','no'): continue
    m=max(g['m'].items(),key=lambda kv:len(kv[1]))[0]; m=re.sub(r'\s*\(.*?\)','',m).split(';')[0].strip() or m
    rest.append([i,m[:60]])
ids=[x['id'] for d in data for x in d['r']]; assert len(ids)==len(set(ids)),[i for i in ids if ids.count(i)>1]
print([ (d['g'],len(d['r'])) for d in data],'total',len(ids),'rest',len(rest),'no highlight:',[x['s'] for d in data for x in d['r'] if not x['w']])
T=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'list_page.html')).read().replace('/*DATA*/',json.dumps(data,ensure_ascii=False).replace('<','\\u003c')).replace('/*REST*/',json.dumps(rest,ensure_ascii=False).replace('<','\\u003c'))
os.makedirs('page',exist_ok=True); open('page/index.html','w').write(T); json.dump(dict(data=data,rest=rest),open('list.json','w'),ensure_ascii=False)
