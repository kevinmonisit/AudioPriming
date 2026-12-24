"""Format check. Usage: python3 check.py <batch number>   (reads in/bN.jsonl and out/bN.jsonl)"""
import json,sys,collections,os
H=os.getcwd(); b=sys.argv[1]
src=[json.loads(l)['card_id'] for l in open(f'{H}/in/b{b}.jsonl')]
bad=[];ids=[];rows=0
for n,l in enumerate(open(f'{H}/out/b{b}.jsonl'),1):
    if not l.strip(): continue
    try: r=json.loads(l)
    except Exception as e: bad.append(f'line {n}: not JSON ({e})'); continue
    i=r.get('card_id'); ids.append(i)
    if set(r)-{'card_id','items','unsure'}: bad.append(f'{i}: extra keys {set(r)}')
    if not isinstance(r.get('items'),list): bad.append(f'{i}: items missing'); continue
    if not r['items'] and not r.get('unsure'): bad.append(f'{i}: no items and no reason')
    if 'unsure' in r and not str(r['unsure']).strip(): bad.append(f'{i}: empty unsure')
    seen=set()
    for x in r['items']:
        rows+=1
        for k in('item','type','meaning','status'):
            if not isinstance(x.get(k),str) or not x[k].strip(): bad.append(f'{i}: item without {k}: {x}')
        if set(x)-{'item','type','meaning','status','example'}: bad.append(f'{i}: extra item keys {x}')
        if x.get('type') not in('word','expression'): bad.append(f"{i}: type {x.get('type')}")
        if x.get('status') not in('target','seen'): bad.append(f"{i}: status {x.get('status')}")
        it=str(x.get('item'))
        if it!=it.strip() or it!=it.lower() and it[:1].isupper(): bad.append(f'{i}: capital or stray space: {it!r} (fine only for a proper name)')
        if x.get('type')=='word' and ' ' in it: bad.append(f'{i}: "word" with a space: {it!r}')
        key=(it,x.get('meaning'),x.get('status'))
        if key in seen: bad.append(f'{i}: duplicate row {key}')
        seen.add(key)
        if (it,) in seen: pass
c=collections.Counter(ids)
miss=[i for i in src if i not in c]; dup=[i for i in c if c[i]>1]; extra=[i for i in c if i not in set(src)]
print(f'batch {b}: cards {len(src)}, answered {len(c)}, rows {rows}; missing {len(miss)} {miss[:8]}; repeated {dup[:8]}; unknown ids {extra[:8]}')
print(f'{len(bad)} problems'); print('\n'.join(bad[:40]))
