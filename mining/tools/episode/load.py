"""Loads what the readers wrote (out/*.jsonl) and the learner's known list."""
import json,re,collections,os,glob
KNOWN=os.environ.get('KNOWN','../../known-list.json')
LN={k:(s,t) for k,s,t in json.load(open('lines.json'))}
def norm(i): return re.sub(r'\s+',' ',re.sub(r'[¿?¡!.,…"“”]','',i.lower())).strip()
E=[]
for f in sorted(glob.glob('out/[A-Z]*.jsonl')):
        p=os.path.basename(f)[0]
        for l in open(f):
            if l.strip():
                r=json.loads(l); r['p']=p; r['places']=[(int(a.split(':',1)[0]),a.split(':',1)[1]) for a in r['at']]; E.append(r)
K=collections.defaultdict(list)
for r in json.load(open(KNOWN,encoding='utf-8')): K[norm(r['term'])].append(r)     # everything on the list is known (D62)
