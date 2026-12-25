"""Adds the Spanish explanations to the cards (D60). python3 es.py cards.json <episode folder> [...more]
Reads mining/episodes/<episode>/es.txt: a card id, then lines M (mean), S (scene), N (note), H (have), A (also here, only on the Anki back). It stops if a card has an English part without its Spanish, or the other way round."""
import json,os,re,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../episodes/'); K=dict(M='mean',S='scene',N='note',H='have',A='also')
def read(f):
    o={};cur=None
    for n,l in enumerate(open(f),1):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        if re.fullmatch(r'c\d+',l): assert l not in o,l; cur=o[l]={}; continue
        m=re.fullmatch(r'([MSNHA]) (\S.*)',l); assert m and K[m[1]] not in cur,(f,n,l); cur[K[m[1]]]=m[2]
    return o
if __name__=='__main__':
    p=sys.argv[1]; C=json.load(open(p)); by={c['id']:c for c in C}; n=0
    for ep in sys.argv[2:]:
        for i,es in read(R+ep+'/es.txt').items():
            c=by[i]; odd=[k for k in K.values() if bool(c.get(k))!=(k in es)]; assert not odd,(i,'English and Spanish parts differ',odd); c['es']=es; n+=1
    json.dump(C,open(p,'w'),ensure_ascii=False,separators=(',',':')); print(n,'explanations; cards without one:',[c['id'] for c in C if not c.get('es')])
