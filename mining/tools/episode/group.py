from load import *
# variants of one expression, one spelling (left -> right)
V={'verse la cara':'verle la cara a alguien','verle la cara (a alguien)':'verle la cara a alguien','calaverita de azúcar':'calavera de azúcar','finales de':'a finales de','la tercera edad':'tercera edad','verlo así':'así lo veo',
'gran persona':'una gran persona','como dijiste':'como tú dijiste','ser probable que':'es probable que','en las noticias':'ver en las noticias','partes del mundo':'parte del mundo','no importa si':'no importa','ver como':'ver algo como',
'valerse':'se vale','el pedo de':'el pedo','quitarle':'quitarle seriedad','ser de esas cosas':'de esas cosas que','hay para todos':'haber para todos','tomar selfies':'tomar una selfie','seguro sí':'seguro que sí','qué tan + adjetivo':'qué tan',
'hacerle la vida más fácil':'hacerle la vida más fácil a alguien','agarrar a alguien en sus dos minutos de pendejez':'minutos de pendejez','el + sustantivo + ese':'el/la + sustantivo + ese','en toda la vida':'en toda mi vida','hasta el final':'llegar hasta el final',
'haber + sustantivo + gerundio':'hay + sustantivo + gerundio','quedar en la madre':'darle en la madre','a pendeja':'estar en la pendeja','por medio':'promedio','creo que':'creer que','cómo se llama':'como se le llama','digamos':'digamos','lo que hacen es que':'lo que + verbo + es que','antes de':'antes de + infinitivo','no seas ojete':'ojete'}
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
