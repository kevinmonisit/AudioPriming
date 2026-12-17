"""Check one output file covers exactly its batch's words: python3 check.py <bNN> <file>"""
import json, sys
idx = {b["batch"]: b for b in json.load(open(__file__.rsplit("/", 1)[0] + "/batches.json"))}
want = idx[sys.argv[1]]["words"]
out = json.load(open(sys.argv[2]))
got = [w[0] for w in out["words"]]
missing, extra = sorted(set(want) - set(got)), sorted(set(got) - set(want))
dup = len(got) - len(set(got))
bad_expr = [e for e in out.get("expressions", []) if set(e["words"]) - set(want)]
print(f"words {len(got)}/{len(want)}  missing {missing[:20]}  extra {extra[:20]}  dup {dup}  expressions {len(out.get('expressions', []))}  bad_expr {len(bad_expr)}")
