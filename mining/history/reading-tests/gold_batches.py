"""Cut transcript lines into ingest batches (the gold set's input).

Each batch is a Markdown file with a header (source, kind of speech, summary),
2 context lines before and after, and the lines to annotate with every word
numbered by its Scribe token index: the list without spacing, so words plus
audio events (chunks.json i0..i1, both inclusive). Audio events are shown
unnumbered and never annotated.

Usage (from the repo root):
  .venv/bin/python mining/history/reading-tests/gold_batches.py <out dir> <work slug>:<first>-<last>:<label> ...
Example:
  .venv/bin/python mining/history/reading-tests/gold_batches.py work/ingest-gold \
      "pgHs7-tnTbI-000_3000:100-249:Casual chat, two Mexican hosts" \
      "pod-8d624124a2:20-169:Narrated documentary with interviews"
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SIZE, CONTEXT = 30, 2


def load(slug):
    work = ROOT / "work" / slug
    chunks = json.loads((work / "chunks.json").read_text())
    chunks = chunks["chunks"] if isinstance(chunks, dict) else chunks
    scribe = json.loads((work / "scribe.json").read_text())
    words = [w for w in scribe["words"] if w.get("type") != "spacing"]
    meta = json.loads((work / "source.json").read_text())
    summary = json.loads((work / "episode.json").read_text()).get("summary_en", "")
    return chunks, words, meta, summary


def line(chunks, words, n, numbered):
    c = chunks[n]
    spk = c["speaker"].split("_")[-1]
    ws = words[c["i0"]:c["i1"] + 1]
    if numbered:
        body = " ".join(f"{c['i0'] + k}:{w['text'].strip()}" if w["type"] == "word" else w["text"].strip()
                        for k, w in enumerate(ws))
    else:
        body = c["text"]
    return f"L{n} (speaker {spk}): {body}"


def main():
    out = Path(sys.argv[1])
    (out / "batches").mkdir(parents=True, exist_ok=True)
    index, b = [], 0
    for spec in sys.argv[2:]:
        slug, span, label = spec.split(":", 2)
        first, last = map(int, span.split("-"))
        chunks, words, meta, summary = load(slug)
        for start in range(first, last + 1, SIZE):
            end = min(start + SIZE - 1, last)
            b += 1
            name = f"b{b:02d}"
            targets = list(range(start, end + 1))
            md = [f"# Batch {name}", "",
                  f"- **Source:** {meta.get('channel', '')}: \"{meta.get('title', '')}\"",
                  f"- **Kind of speech:** {label}",
                  f"- **Summary:** {summary}", "",
                  "## Context before (don't annotate)", ""]
            md += [line(chunks, words, n, False) for n in range(max(0, start - CONTEXT), start)]
            md += ["", "## Lines to annotate", ""]
            md += [line(chunks, words, n, True) for n in targets]
            md += ["", "## Context after (don't annotate)", ""]
            md += [line(chunks, words, n, False) for n in range(end + 1, min(len(chunks), end + 1 + CONTEXT))]
            (out / "batches" / f"{name}.md").write_text("\n".join(md) + "\n")
            ids = [i for n in targets for i in range(chunks[n]["i0"], chunks[n]["i1"] + 1)
                   if words[i]["type"] == "word"]
            index.append({"batch": name, "slug": slug, "lines": [start, end], "words": ids,
                          "text": {i: words[i]["text"].strip() for i in ids}})
    (out / "batches.json").write_text(json.dumps(index, ensure_ascii=False, indent=1))
    print(f"{b} batches, {sum(len(x['words']) for x in index)} words → {out}")


if __name__ == "__main__":
    main()
