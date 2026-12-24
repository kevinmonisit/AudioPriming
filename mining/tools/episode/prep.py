"""Split an episode's lines into sections for the readers.
Usage, from work/<slug>/cards/:  python3 prep.py <last spoken line> ["one line on what the episode is about"] [passes]"""
import json,sys,os
c=json.load(open('../chunks.json')); c=c['chunks'] if isinstance(c,dict) else c
last=int(sys.argv[1]) if len(sys.argv)>1 else len(c)-1; about=sys.argv[2] if len(sys.argv)>2 else ''; passes=int(sys.argv[3]) if len(sys.argv)>3 else 1
src=json.load(open('../source.json')); os.makedirs('in',exist_ok=True); os.makedirs('out',exist_ok=True)
L=[(k,'Speaker '+x['speaker'][-1],x['text']) for k,x in enumerate(c)]; json.dump(L,open('lines.json','w'),ensure_ascii=False)
SIZE=95
def cut(first):   # the second pass is cut at other places, so nothing is lost at an edge
    o=[]; a=0; b=first-1
    while a<=last:
        b=min(b,last); b=last if last-b<30 else b; o.append((a,b)); a,b=b+1,b+SIZE
    return o
for p in range(passes):
    for n,(a,b) in enumerate(cut(SIZE if p==0 else SIZE*3//4),1):
        o=[f"Podcast: {src.get('channel','')}, \"{src.get('title','')}\". {about}",'']
        o+=['CONTEXT BEFORE (do not list)']+[f'  {s}: {t}' for k,s,t in L[max(0,a-5):a]]+['','LINES TO LIST']
        o+=[f'{k} {s}: {t}' for k,s,t in L[a:b+1]]+['','CONTEXT AFTER (do not list)']+[f'  {s}: {t}' for k,s,t in L[b+1:b+6]]
        name='AB'[p]+str(n); open(f'in/{name}.txt','w').write('\n'.join(o)+'\n'); print(name,a,b)
