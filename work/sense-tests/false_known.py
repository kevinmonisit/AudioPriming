"""Test 3: silent false-knowns per 1,000 words. Usage: python3 false_known.py <run dir> [menu.json]"""
import json,sys
S="/private/tmp/claude-501/-Users-kevinmonisit-Projects-audioPrime-natural/9641e3de-4519-4cbf-8767-915c846ffaba/scratchpad/anki_mature_forms.json"
anki=set(json.load(open(S)))
run=sys.argv[1]; menu=json.load(open(sys.argv[2]))["menu"] if len(sys.argv)>2 else {}
B={b["batch"]:b for b in json.load(open("work/ingest-gold/batches.json"))}
words=0; miss=[]; cog=[]
for b in B:
    g={w[0]:w for w in json.load(open(f"work/ingest-gold-v3/gold/{b}.json"))["words"]}
    r={w[0]:w for w in json.load(open(f"{run}/{b}.json"))["words"]}
    for n,gw in g.items():
        words+=1; rw=r.get(n)
        if not rw: continue
        rs=rw[3]; rs=menu.get(rs,rs) if isinstance(rs,str) else rs
        # missed sense: gold marks a special sense, the run gives none, and the plain lemma looks known (seen in a mature Anki card)
        if gw[3] and not rs and gw[1] in anki:
            miss.append(f"{B[b]['text'][str(n)]} ({gw[3]})")
        # extra cognate: the run calls it a cognate (= known in this sentence), gold doesn't, and it's not otherwise known
        if "cognate" in (rw[4] or []) and "cognate" not in gw[4] and gw[1] not in anki:
            cog.append(B[b]['text'][str(n)])
k=1000/words
print(f"{run}: words {words}")
print(f"  missed special sense, plain lemma known from Anki: {len(miss)} ({len(miss)*k:.1f}/1000): {', '.join(miss)}")
print(f"  extra cognate flag, lemma not in Anki: {len(cog)} ({len(cog)*k:.1f}/1000): {', '.join(cog)}")
print(f"  total silent false-knowns: {(len(miss)+len(cog))*k:.1f} per 1,000 words")
