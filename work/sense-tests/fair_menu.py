"""Build the two fair menus: blind seed + gold senses from the OTHER show only."""
import json,collections
merge={"cagado/pissed off, upset":"cagado/pissed off","guindar/hang on":"guindar/hang on, cling to (a vehicle)","mano/bro, dude":"mano/bro"}
seed=json.load(open("work/sense-tests/blind-seed.json"))
def gold_senses(batches):
    s={}
    for b in batches:
        for w in json.load(open(f"work/ingest-gold-v3/gold/{b}.json"))["words"]:
            if w[3]:
                k=merge.get(w[3],w[3]); s[k]=k.split("/",1)[1]
    return s
LEC=[f"b{i:02d}" for i in range(1,6)]; RA=[f"b{i:02d}" for i in range(6,11)]
base=ingest=open("mining/prompts/ingest.md").read()
for fold,test,other in [("A",LEC,RA),("B",RA,LEC)]:
    senses=collections.OrderedDict()
    for e in seed: senses[e["key"]]=e["meaning"]
    for k,m in gold_senses(other).items(): senses.setdefault(k,m)
    by=collections.defaultdict(list); menu={}
    for i,(k,m) in enumerate(senses.items(),1):
        menu[f"S{i}"]=k; by[k.split("/",1)[0].lower()].append(f"S{i} = {m}")
    lines=[f"- {l}: null = basic meaning; "+"; ".join(v) for l,v in sorted(by.items())]
    add=open("work/sense-tests/prompt-menu.md").read().split("## Senses already in the database")[1].split("\n- ")[0]
    open(f"work/sense-tests/prompt-fold{fold}.md","w").write(base+"\n\n## Senses already in the database"+add.rstrip()+"\n\n"+"\n".join(lines)+"\n")
    json.dump({"menu":menu,"test":test},open(f"work/sense-tests/menu-fold{fold}.json","w"),ensure_ascii=False,indent=1)
    print(fold,len(menu),"senses,",len(by),"lemmas")
