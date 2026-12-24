"""python3 cmp.py : every item of the episode in this folder, next to the learner's cards. known / form on a card with possibly another meaning / not on a card"""
import os; os.environ.setdefault('KNOWN','../../known_items.csv')
from load import *
G=collections.OrderedDict()
for r in E:
    if r['t']=='skip': continue
    g=G.setdefault(norm(r['item']),{'t':r['t'],'m':collections.OrderedDict(),'mis':r.get('misheard',''),'uns':r.get('unsure','')})
    for l,w in r['places']: g['m'].setdefault(r['meaning'],[]).append(l)
T=lambda i:[x for x in K.get(i,[]) if x['status']=='target']
if __name__=='__main__':
    kn=[(i,g) for i,g in G.items() if T(i)]; no=[(i,g) for i,g in G.items() if not T(i)]
    print(len(G),'items;',len(kn),'on a card,',len(no),'not')
    with open('known.txt','w') as f:
        for i,g in sorted(kn): f.write(f"{i} || {' / '.join(f'{m} @{min(l)}' for m,l in g['m'].items())} || CARD: {'; '.join(dict.fromkeys(x['meaning'] for x in T(i)))[:110]}\n")
    with open('new.txt','w') as f:
        for i,g in sorted(no,key=lambda x:(x[1]['t'],x[0])): f.write(f"{'E' if g['t']=='expr' else 'w'} {i} || {' / '.join(f'{m} @{min(l)}'+(f'x{len(l)}' if len(l)>1 else '') for m,l in g['m'].items())}{' || seen: '+K[i][0]['meaning'][:40] if K.get(i) else ''}{' || MISHEARD' if g['mis'] else ''}\n")
