"""Coverage and format check. Usage: python3 check.py A1"""
import json,re,sys,os
H=os.getcwd(); n=sys.argv[1]
STOP=set('''el la los las un una unos unas lo al del a ante bajo con contra de desde en entre hacia hasta para por según sin sobre tras y e o u ni que si pero porque pues como cuando donde mientras aunque sino
yo tú él ella ello nosotros nosotras ustedes ellos ellas usted me te se nos le les mí ti sí conmigo contigo consigo mi mis tu tus su sus nuestro nuestra nuestros nuestras mío mía tuyo tuya suyo suya
este esta esto estos estas ese esa eso esos esas aquel aquella aquello aquellos aquellas quien quienes cual cuales cuyo qué quién cuál cuáles cómo cuándo dónde cuánto cuánta cuántos cuántas
no sí muy más menos ya también tampoco he has ha hemos han había habías habíamos habían haya hayan hayas hubiera hubieran hubieras habría habrían'''.split())
tok=lambda t:re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+|\d+",t)
lines={}; on=False
for l in open(f'{H}/in/{n}.txt'):
    if l.startswith('LINES TO LIST'): on=True; continue
    if l.startswith('CONTEXT AFTER'): on=False
    m=re.match(r'(\d+) [^:]+: (.*)',l)
    if on and m: lines[int(m[1])]=m[2]
bad=[]; cov=set(); N={'word':0,'expr':0,'skip':0}
for k,l in enumerate(open(f'{H}/out/{n}.jsonl'),1):
    if not l.strip(): continue
    try: r=json.loads(l)
    except Exception as e: bad.append(f'row {k}: not JSON: {e}'); continue
    if r.get('t') not in N: bad.append(f'row {k}: bad t'); continue
    N[r['t']]+=1
    if r['t']!='skip' and not(str(r.get('item','')).strip() and str(r.get('meaning','')).strip()): bad.append(f'row {k}: item or meaning missing')
    if not isinstance(r.get('at'),list) or not r['at']: bad.append(f'row {k}: at missing'); continue
    for a in r['at']:
        m=re.match(r'(\d+):(.+)',str(a))
        if not m or int(m[1]) not in lines: bad.append(f'row {k}: bad place {a!r}'); continue
        i=int(m[1]); have=[t.lower() for t in tok(lines[i])]
        for t in tok(m[2]):
            if t.lower() not in have: bad.append(f'row {k}: "{t}" is not in line {i}')
            else: cov.add((i,t.lower()))
miss=[f'{i}:{t}' for i,x in lines.items() for t in dict.fromkeys(tok(x)) if t.lower() not in STOP and (i,t.lower()) not in cov]
print(f'{n}: {len(lines)} lines; {N}; {len(bad)} format problems; {len(miss)} words not covered')
print('\n'.join(bad[:30])); print('NOT COVERED:',' '.join(miss[:250]))
