"""Targeted sense check: for each word labelled basic whose lemma has special senses in the table, build one question."""
import json,re,collections
merge={"cagado/pissed off, upset":"cagado/pissed off","guindar/hang on":"guindar/hang on, cling to (a vehicle)","mano/bro, dude":"mano/bro"}
seed={e["key"]:e["meaning"] for e in json.load(open("work/sense-tests/blind-seed.json"))}
out={}
for f in "AB":
    fm=json.load(open(f"work/sense-tests/menu-fold{f}.json")); menu=fm["menu"]
    by=collections.defaultdict(list)
    for sid,k in menu.items(): by[k.split("/")[0].lower()].append((sid,k))
    qs=[]
    for b in fm["test"]:
        md=open(f"work/ingest-gold/batches/{b}.md").read().split("## Lines to annotate")[1].split("## Context after")[0]
        lines={}
        for ln in md.strip().splitlines():
            toks=re.findall(r"(\d+):(\S+)",ln)
            for n,_ in toks: lines[int(n)]=toks
        g={w[0]:w for w in json.load(open(f"work/ingest-gold-v3/gold/{b}.json"))["words"]}
        for w in json.load(open(f"work/sense-tests/fair-run/{b}.json"))["words"]:
            if w[3] or w[1].lower() not in by or w[0] not in lines: continue
            sent=" ".join(f"**{t}**" if int(n)==w[0] else t for n,t in lines[w[0]])
            gs=g.get(w[0],[None]*5)[3]; gs=merge.get(gs,gs) if gs else None
            qs.append({"id":f"{b}:{w[0]}","word":dict(lines[w[0]])[str(w[0])],"lemma":w[1],"sentence":sent,
                       "options":[[sid,k.split('/',1)[1]] for sid,k in by[w[1].lower()]],"gold":gs})
    out[f]=qs
    print(f,len(qs),"questions;",sum(1 for q in qs if q["gold"]),"where gold has a special sense")
json.dump(out,open("work/sense-tests/targeted-questions.json","w"),ensure_ascii=False,indent=1)
