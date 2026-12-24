"""Score a run against gold senses: found rate (menu-covered vs not), drift, extras, false-knowns."""
import json,sys,collections,re
run=sys.argv[1]; menus={}
if len(sys.argv)>2:
    for f in "AB":
        m=json.load(open(f"work/sense-tests/menu-fold{f}.json"))
        for b in m["test"]: menus[b]=m["menu"]
anki=set(json.load(open("/private/tmp/claude-501/-Users-kevinmonisit-Projects-audioPrime-natural/9641e3de-4519-4cbf-8767-915c846ffaba/scratchpad/anki_mature_forms.json")))
foldmenu={f:json.load(open(f"work/sense-tests/menu-fold{f}.json")) for f in "AB"}
covered={b:{k.split('/')[0].lower() for k in foldmenu[f]["menu"].values()} for f in "AB" for b in foldmenu[f]["test"]}
B={b["batch"]:b for b in json.load(open("work/ingest-gold/batches.json"))}
st=collections.Counter(); keys=collections.defaultdict(set); fk=[]; words=0; missed=[]
for b in B:
    menu=menus.get(b,{})
    g={w[0]:w for w in json.load(open(f"work/ingest-gold-v3/gold/{b}.json"))["words"]}
    r={w[0]:w for w in json.load(open(f"{run}/{b}.json"))["words"]}
    for n,gw in g.items():
        words+=1; rw=r.get(n)
        if not rw: continue
        rs=rw[3]
        if isinstance(rs,str):
            m_=re.search(r'S\d+',rs); rs=menu.get(m_.group(0),rs) if m_ and menu else rs; rs=rs[4:].strip() if rs.startswith("new:") else rs
            keys[rw[1].lower()].add(rs.lower())
        cov="menu" if gw[1].lower() in covered[b] else "not in menu"
        if gw[3]:
            st[f"gold sense ({cov})"]+=1
            if rs: st[f"found ({cov})"]+=1
            else:
                missed.append(B[b]['text'][str(n)]+f" ({gw[3]})")
                if gw[1] in anki: fk.append("sense:"+B[b]['text'][str(n)])
        elif rs: st["basic given a sense"]+=1
        if "cognate" in (rw[4] or []) and "cognate" not in gw[4] and gw[1] not in anki: fk.append("cognate:"+B[b]['text'][str(n)])
drift={k:v for k,v in keys.items() if len(v)>1}
print(run)
for c in ["menu","not in menu"]:
    print(f"  found ({c}): {st['found ('+c+')']}/{st['gold sense ('+c+')']}")
print(f"  basic given a sense: {st['basic given a sense']}")
print(f"  lemmas with >1 key: {len(drift)} {drift}")
print(f"  silent false-knowns: {len(fk)} = {1000*len(fk)/words:.1f}/1000  {fk}")
print(f"  missed: {missed}")
