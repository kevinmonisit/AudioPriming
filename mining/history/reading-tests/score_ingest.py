"""Score ingest runs against a gold set.

Usage (from the repo root):
  python3 mining/history/reading-tests/score_ingest.py work/ingest-gold <run name> ...
Gold labels are in <dir>/gold/bNN.json, runs in <dir>/runs/<name>/bNN.json,
batch word lists in <dir>/batches.json (from gold_batches.py).

Expressions are matched one-to-one by word overlap (Jaccard >= 0.5).
Collocations (`colocacion`) are scored apart: they're recorded but marked,
so a miss there matters less. Disagreements go to <dir>/disagreements-<name>.md.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

FLAGS = ["false_friend", "cognate", "name", "hesitation", "vulgar", "informal", "regional", "mention"]


def norm_form(s):
    s = s.lower().strip()
    s = re.sub(r"[¡!¿?.,;:\"'«»()]", "", s)
    s = s.replace("infinitive", "infinitivo")
    s = re.sub(r"\s*\+\s*", " + ", s)
    return re.sub(r"\s+", " ", s)


def group(e):
    c = e.get("category", "")
    if c == "colocacion":
        return "collocation"
    return "mexican" if c == "mexicanismo" else "other"


def load(path):
    try:
        return json.loads(Path(path).read_text()), None
    except FileNotFoundError:
        return None, "missing"
    except json.JSONDecodeError as e:
        return None, f"bad json: {e}"


def match(gold, run):
    """Greedy one-to-one match by Jaccard of word sets."""
    pairs = []
    for gi, g in enumerate(gold):
        gs = set(g["words"])
        for ri, r in enumerate(run):
            rs = set(r["words"])
            j = len(gs & rs) / len(gs | rs) if gs | rs else 0
            if j >= 0.5:
                pairs.append((j, gi, ri))
    pairs.sort(reverse=True)
    used_g, used_r, out = set(), set(), []
    for j, gi, ri in pairs:
        if gi not in used_g and ri not in used_r:
            used_g.add(gi), used_r.add(ri)
            out.append((gi, ri))
    return out


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 1.0
    r = tp / (tp + fn) if tp + fn else 1.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


def score(base, name):
    batches = json.loads((base / "batches.json").read_text())
    c = Counter()
    ex = defaultdict(Counter)          # group -> tp/fp/fn
    flags = defaultdict(Counter)       # flag -> tp/fp/fn
    forms_by_gold = defaultdict(list)  # gold form -> run forms used for it
    notes, broken = [], []
    for b in batches:
        bn = b["batch"]
        gold, _ = load(base / "gold" / f"{bn}.json")
        run, err = load(base / "runs" / name / f"{bn}.json")
        if run is None or "words" not in run:
            broken.append(f"{bn}: {err or 'no words'}")
            run = {"words": [], "expressions": [], "grammar": []}
        want = set(b["words"])
        rw = {}
        for w in run["words"]:
            if isinstance(w, list) and len(w) >= 5 and w[0] in want:
                rw[w[0]] = w
        cover_missing = len(want - set(rw))
        if cover_missing:
            broken.append(f"{bn}: {cover_missing} words not annotated")
        c["words_missing"] += cover_missing
        for g in gold["words"]:
            n = g[0]
            c["words"] += 1
            r = rw.get(n)
            if r is None:
                continue
            gl, rl = g[1].lower(), str(r[1]).lower()
            content = not ({"name", "number", "hesitation"} & set(g[4]))
            c["lemma_ok"] += gl == rl
            c["content"] += content
            c["content_lemma_ok"] += content and gl == rl
            c["pos_ok"] += g[2] == r[2]
            gs, rs = g[3] is not None, r[3] is not None
            c["sense_tp"] += gs and rs
            c["sense_fp"] += rs and not gs
            c["sense_fn"] += gs and not rs
            if gl != rl and content:
                notes.append(f"- {bn} #{n} `{b['text'][str(n)]}`: lemma gold **{gl}**, run **{rl}**")
            if gs != rs:
                notes.append(f"- {bn} #{n} `{b['text'][str(n)]}`: sense gold {g[3]}, run {r[3]}")
            for f in FLAGS:
                gf, rf = f in g[4], f in (r[4] or [])
                flags[f]["tp"] += gf and rf
                flags[f]["fp"] += rf and not gf
                flags[f]["fn"] += gf and not rf
        # Mentions are matched too (whether it's a mention is a property, not a different
        # expression). Single-word "expressions" are a format slip: the prompt asks for
        # multiword ones, and a one-word slang item belongs in the word's sense.
        ge = [e for e in gold.get("expressions", []) if len(set(e["words"])) > 1]
        re_ = [e for e in run.get("expressions", []) if isinstance(e, dict)
               and len(set(e.get("words") or [])) > 1]
        c["single_word_expr"] += sum(1 for e in run.get("expressions", [])
                                     if isinstance(e, dict) and len(set(e.get("words") or [])) == 1)
        pairs = match(ge, re_)
        mg, mr = {gi for gi, _ in pairs}, {ri for _, ri in pairs}
        for gi, ri in pairs:
            g, r = ge[gi], re_[ri]
            ex[group(g)]["tp"] += 1
            same = norm_form(g["form"]) == norm_form(str(r.get("form", "")))
            c["form_pairs"] += group(g) != "collocation"
            c["form_ok"] += same and group(g) != "collocation"
            forms_by_gold[norm_form(g["form"])].append(norm_form(str(r.get("form", ""))))
            if not same and group(g) != "collocation":
                notes.append(f"- {bn} form: gold **{g['form']}**, run **{r.get('form')}**")
        for gi, g in enumerate(ge):
            if gi not in mg:
                ex[group(g)]["fn"] += 1
                notes.append(f"- {bn} MISSED {g['category']} **{g['form']}** ({g['gloss']}) "
                             f"`{' '.join(b['text'].get(str(i), '?') for i in g['words'])}`")
        for ri, r in enumerate(re_):
            if ri not in mr:
                ex[group(r)]["fp"] += 1
                notes.append(f"- {bn} EXTRA {r.get('category')} **{r.get('form')}** ({r.get('gloss')}) "
                             f"`{' '.join(b['text'].get(str(i), '?') for i in r['words'])}`")
        gg = {(e["feature"], frozenset(e["words"])) for e in gold.get("grammar", [])}
        rg = {(e.get("feature"), frozenset(e.get("words", []))) for e in run.get("grammar", [])
              if isinstance(e, dict)}
        hit = {x for x in gg if any(x[0] == y[0] and x[1] & y[1] for y in rg)}
        c["gram_tp"] += len(hit)
        c["gram_fn"] += len(gg) - len(hit)
        c["gram_fp"] += sum(1 for y in rg if not any(x[0] == y[0] and x[1] & y[1] for x in gg))
    multi = [set(v) for v in forms_by_gold.values() if len(v) >= 2]
    res = {
        "broken": broken,
        "lemma": c["lemma_ok"] / c["words"],
        "lemma_content": c["content_lemma_ok"] / c["content"],
        "pos": c["pos_ok"] / c["words"],
        "sense": prf(c["sense_tp"], c["sense_fp"], c["sense_fn"]),
        "grammar": prf(c["gram_tp"], c["gram_fp"], c["gram_fn"]),
        "single_word_expr": c["single_word_expr"],
        "form": c["form_ok"] / c["form_pairs"] if c["form_pairs"] else 0,
        "form_consistent": sum(len(v) == 1 for v in multi) / len(multi) if multi else 1,
        "expr": {},
        "flags": {f: prf(v["tp"], v["fp"], v["fn"]) + (v["tp"] + v["fn"],) for f, v in flags.items()},
    }
    tot = Counter()
    for gname in ["mexican", "other", "collocation"]:
        v = ex[gname]
        res["expr"][gname] = prf(v["tp"], v["fp"], v["fn"]) + (v["tp"] + v["fn"],)
        if gname != "collocation":
            tot.update(v)
    res["expr"]["all (no colloc.)"] = prf(tot["tp"], tot["fp"], tot["fn"]) + (tot["tp"] + tot["fn"],)
    (base / f"disagreements-{name}.md").write_text(f"# Disagreements: {name} vs gold\n\n" + "\n".join(notes) + "\n")
    return res


def pct(x):
    return f"{100 * x:5.1f}"


def main():
    base = Path(sys.argv[1])
    names = sys.argv[2:]
    res = {n: score(base, n) for n in names}
    w = max(len(n) for n in names) + 2
    head = "".ljust(30) + "".join(n.rjust(w) for n in names)
    print(head)
    rows = [("lemma accuracy", lambda r: r["lemma"]),
            ("lemma acc. (content words)", lambda r: r["lemma_content"]),
            ("POS accuracy", lambda r: r["pos"]),
            ("citation form match", lambda r: r["form"]),
            ("citation form consistent", lambda r: r["form_consistent"])]
    for g in ["all (no colloc.)", "mexican", "other", "collocation"]:
        for i, m in enumerate(["P", "R", "F1"]):
            rows.append((f"expr {g} {m}", lambda r, g=g, i=i: r["expr"][g][i]))
    for i, m in enumerate(["P", "R"]):
        rows.append((f"sense {m}", lambda r, i=i: r["sense"][i]))
        rows.append((f"grammar {m}", lambda r, i=i: r["grammar"][i]))
    for f in ["false_friend", "cognate", "vulgar", "informal", "mention"]:
        rows.append((f"flag {f} F1", lambda r, f=f: r["flags"][f][2]))
    for label, fn in rows:
        print(label.ljust(30) + "".join(pct(fn(res[n])).rjust(w) for n in names))
    print("single-word expressions".ljust(30) + "".join(str(res[n]["single_word_expr"]).rjust(w) for n in names))
    first = res[names[0]]
    print("\ngold counts: " + ", ".join(f"{g} {v[3]}" for g, v in first["expr"].items())
          + "; " + ", ".join(f"{f} {v[3]}" for f, v in first["flags"].items()))
    for n in names:
        if res[n]["broken"]:
            print(f"BROKEN {n}: " + "; ".join(res[n]["broken"]))
    (base / "scores.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
