"""Joins the readers' entries by item. An episode may bring variants.py (V: other spelling -> the one to use)."""
from load import *
try: from variants import V
except ImportError: V={}
def canon(i): i=norm(i); return norm(V.get(i,i))
G=collections.OrderedDict()
for r in E:
    if r['t']=='skip': continue
    g=G.setdefault(canon(r['item']),{'t':set(),'m':collections.OrderedDict(),'p':set(),'mis':set(),'uns':set()})
    g['t'].add(r['t']); g['p'].add(r['p'])
    for l,w in r['places']: g['m'].setdefault(r['meaning'],set()).add(l)
    if r.get('misheard'): g['mis'].add(r['misheard'])
    if r.get('unsure'): g['uns'].add(r['unsure'])
def T(i): return [x for x in K.get(i,[]) if x['status']=='target']
def known(i): return bool(T(i))
