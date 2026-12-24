"""Joins the readers' answers into the known list. Run in the working folder (out/*.jsonl joined as all.jsonl).
The fixes below are the ones made for the first list (2026-12-24); add to them, don't start over."""
import json,csv,collections,re
S={};order=[]
for l in open('cards.jsonl'):
    r=json.loads(l); S[r['card_id']]=r; order.append(r['card_id'])
A={}
for l in open('all.jsonl'):
    r=json.loads(l); assert r['card_id'] not in A; A[r['card_id']]=r
log=collections.Counter(); changed=collections.defaultdict(list)
# 1. one spelling per expression
REN={'acordarse':'acordarse de','alejarse de':'alejarse','ah perro':'ah, perro','el año pasado':'año pasado','jabón en barra':'jabón de barra',
'llevarse bien con':'llevarse bien','pasársela bien':'pasarla bien','un buen de':'un buen','cogerse':'cogerse a alguien','contestar a una pregunta':'contestar una pregunta',
'con tal que':'con tal de que','darse vuelta':'darse la vuelta','enamorarse':'enamorarse de','enterarse de':'enterarse','hacer esfuerzo':'hacer un esfuerzo',
'hacerle falta':'hacer falta','hace + tiempo':'hacer + tiempo','irse de vacaciones':'ir de vacaciones','menos mal que':'menos mal','parecerse':'parecerse a',
'poco después de':'poco después','preocuparse por':'preocuparse','la primera vez':'primera vez','salirle mal':'salir mal','salirle bien':'salir bien','sonarle raro':'sonar raro',
'a sí mismo':'sí mismo','tan... que':'tan ... que','tanto... como':'tanto ... como','tanto... que':'tanto ... que','cuanto más... más':'cuanto más','tener derecho':'tener derecho a',
'tener miedo de':'tener miedo','tenerle miedo a':'tenerle miedo','tener oportunidad':'tener la oportunidad','tener tiempo de':'tener tiempo','tirar de':'tirar a alguien de',
'ya sea que':'ya sea','en el medio de':'en medio de','jugar al fútbol':'jugar fútbol','es hora de':'ser hora de + infinitivo','un poquito':'un poco',
'quedarle de otra':'no quedarle de otra','atreverse a + infinitivo':'atreverse','dárselo':'darse a alguien',
'darle miedo':'dar miedo','darle pena':'dar pena','darle temor':'dar temor','darle coraje':'dar coraje','darle flojera':'dar flojera','darle risa':'dar risa',
'darle sueño':'dar sueño','darle escozor':'dar escozor','darle cosa':'dar cosa','darle pesadillas':'dar pesadillas','darle pica pica':'dar pica pica',
'celo':None,'cosquilla':'cosquillas',
# 2. masculine and feminine are one form (RULES.md)
'compañera':'compañero','viuda':'viudo','enfermera':'enfermero','bisabuela':'bisabuelo','jefa':'jefe',
# 3. diminutives/augmentatives go to the base word when only size or tone changes
'abrazote':'abrazo','complicadito':'complicado','campanita':'campana','grandote':'grande','respirillo':'respiro','morrillo':'morro','manota':'mano'}
MEAN={'compañera':'companion, mate','viuda':'widow (viudo = widower)','enfermera':'nurse','bisabuela':'great-grandmother (bisabuelo = great-grandfather)','jefa':'boss',
'abrazote':'hug (abrazote = big hug)','complicadito':'complicated (complicadito = a bit complicated)','campanita':'bell (campanita = little bell)','grandote':'big (grandote = really big)',
'respirillo':'breather, breath of fresh air','morrillo':'kid (slang; morrillo = little kid)','manota':'hand (manota = big hand)',
'quedarle de otra':'to have no other choice'}
for i,r in A.items():
    for x in r['items']:
        o=x['item']
        if o=='celo' and 'jealous' in x['meaning']: x['item']='celos'; x['meaning']='jealousy'; changed['spelling'].append(i); continue
        n=REN.get(o)
        if n:
            if o in MEAN: x['meaning']=MEAN[o]
            x['item']=n; log[f'{o} -> {n}']+=1; changed['spelling'].append(i)
def it(i,name): 
    m=[x for x in A[i]['items'] if x['item']==name]; assert m,(i,name,A[i]['items']); return m
def st(i,name,s,why):
    for x in it(i,name): x['status']=s
    changed[why].append(i)
# 4. the card never shows the right meaning, or gives none that can be checked: can't tell -> seen
for i,n in [('1689592081953','plebe'),('1689863857092','dejarle la pista a alguien'),('1689713805834','meterle el pie a alguien'),('1741841467037','trompetilla'),('1749741263208','mamón')]: st(i,n,'seen','wrong or missing meaning on the card')
# 5. a word that only the dictionary field explains, not the marked target -> seen (batch 8 already did this)
for i,n in [('1742182477431','mayonesa'),('1742415996292','invisible'),('1720403924285','esperanza'),('1743027390297','desilusionarse'),('1743027390297','retador'),('1743027538264','decepcionarse'),('1742323006212','odiar'),('1742322811031','fondo')]: st(i,n,'seen','explained but not the marked word')
# 6. verbs like gustar: the card's own sentence uses the -le form in the meaning it teaches -> both forms are targets
for i,n in [('1627489485962','parecerle'),('1627489486355','faltarle'),('1627489486512','molestarle'),('1627489486531','encantarle'),('1627489486840','picarle'),('1757864851716','atinarle')]: st(i,n,'target','gustar-type verbs')
A['1627489485940']['items'].insert(0,{'item':'gustar','type':'word','meaning':'to be pleasing, to like','status':'target'}); changed['gustar-type verbs'].append('1627489485940')
# 7. single corrections from the 20-card checks
for x in it('1743027260379','obra'): x['meaning']='play (theater)'
# dedupe inside a card
dd=0
for i,r in A.items():
    out=[]; seen={}
    for x in r['items']:
        k=(x['item'],x['status'],x['meaning']); 
        if k in seen: dd+=1; continue
        same=[y for y in out if y['item']==x['item']]
        if same and x['status']=='seen' and any(y['status']=='target' and (y['meaning']==x['meaning']) for y in same): dd+=1; continue
        seen[k]=1; out.append(x)
    r['items']=out
json.dump(A,open('merged.json','w'),ensure_ascii=False)
if __name__=='__main__':
    print('dropped duplicates',dd); print({k:len(set(v)) for k,v in changed.items()}); print(sum(log.values()),'renames'); print([k for k in REN if REN[k] and not any(l.startswith(k+' ->') for l in log)],'<- never used')
    print('same item+status twice in a card:')
    for i,r in A.items():
        c=collections.Counter((x['item'],x['status']) for x in r['items'])
        for k,v in c.items():
            if v>1: print(' ',i,k,[x['meaning'] for x in r['items'] if x['item']==k[0]])
    print('same item target AND seen in a card:',[(i,x['item'],x['meaning']) for i,r in A.items() for x in r['items'] if x['status']=='seen' and any(y['item']==x['item'] and y['status']=='target' for y in r['items'])])
