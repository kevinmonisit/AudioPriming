"""Write a review sheet for the gold expressions: each one with how many runs
found it, plus expressions two or more runs found that gold lacks.

Usage: python3 mining/history/reading-tests/gold_review.py work/ingest-gold <run> ...
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from score_ingest import match  # noqa: E402


def multi(es):
    return [e for e in es if isinstance(e, dict) and len(set(e.get("words") or [])) > 1]


def main():
    base, runs = Path(sys.argv[1]), sys.argv[2:]
    batches = json.loads((base / "batches.json").read_text())
    out = ["# Gold expressions: review",
           "",
           "Mark each with **ok**, **wrong** (not an expression, or wrong form/meaning) or **fix: …**.",
           f"`n/{len(runs)}` is how many Sonnet runs also found it: low numbers are the ones to look at first.",
           "Collocations are listed last in each batch; they count less.", ""]
    for b in batches:
        bn = b["batch"]
        gold = multi(json.loads((base / "gold" / f"{bn}.json").read_text())["expressions"])
        found = defaultdict(int)
        extras = defaultdict(list)
        for r in runs:
            re_ = multi(json.loads((base / "runs" / r / f"{bn}.json").read_text()).get("expressions", []))
            pairs = match(gold, re_)
            for gi, _ in pairs:
                found[gi] += 1
            used = {ri for _, ri in pairs}
            for ri, e in enumerate(re_):
                if ri not in used:
                    extras[tuple(sorted(set(e["words"])))].append(e)
        text = lambda ws: " ".join(b["text"].get(str(i), "?") for i in sorted(set(ws)))
        out += [f"## {bn} (lines {b['lines'][0]}–{b['lines'][1]})", ""]
        order = sorted(range(len(gold)), key=lambda i: (gold[i]["category"] == "colocacion", found[i]))
        for gi in order:
            g = gold[gi]
            m = " (mention)" if g.get("mention") else ""
            out.append(f"- [ ] `{found[gi]}/{len(runs)}` **{g['form']}** · {g['category']} · {g['gloss']}{m} — “{text(g['words'])}”")
        extra = [v for v in extras.values() if len(v) >= 2]
        if extra:
            out += ["", "Not in gold, found by 2+ runs (should gold have it?):"]
            for v in extra:
                e = v[0]
                out.append(f"- [ ] `{len(v)}/{len(runs)}` **{e.get('form')}** · {e.get('category')} · {e.get('gloss')} — “{text(e['words'])}”")
        out.append("")
    (base / "review.md").write_text("\n".join(out))
    print(base / "review.md")


if __name__ == "__main__":
    main()
