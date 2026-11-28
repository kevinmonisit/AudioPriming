"""Hand the draft chunks to the prime writer, who may re-cut them, and take its chunks and primes back.

Usage:
  .venv/bin/python priming/tools/primes.py export <work dir> [--batch 60]
  .venv/bin/python priming/tools/primes.py apply  <work dir>
  .venv/bin/python priming/tools/primes.py check  <work dir>

export  saves the chunker's draft as chunks.draft.json and writes primes/in-NN.md, one file per
        batch: numbered draft chunks with speaker, mode, syllable count and Spanish text, pauses
        of 0.25 s or more shown inline as ‖0.4, the pause after each chunk, words Scribe was
        unsure of marked ⟨like this?⟩, and a few chunks of context on each side.
        The writer follows priming/prompts/primes.md: it may move, split or merge cuts inside its batch,
        then answers with primes/out-NN.json, the batch's Spanish copied word for word:
          [{"es": "Pero dices: \"Bueno, va\".", "mode": "P", "prime": "But you're like, \"Okay, fine.\""},
           {"es": "Ajá. Sí, sí.", "mode": "N", "prime": null}, ...]
apply   checks that each batch's "es" texts are exactly its words, in order, cut only between words;
        validates the primes; and rewrites chunks.json from the draft plus the answers.
check   validates episode.json (English summary, Spanish chapters) against the chunks.
Nothing here spends credits.
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from natural_interleave import LEVELS, syllables  # noqa: E402

UNSURE_LOGPROB = -1.0   # Scribe word log-probability below which a word is marked unsure
SHOW_PAUSE = 0.25       # pauses at least this long are shown inline
CONTEXT = 3             # chunks of context shown before and after each batch
MODES = {"P", "N", "S"}
MARK = re.compile(r"^‖\d+(\.\d+)?$")


def load(work: Path):
    # chunks.json is the chunker's draft until apply rewrites it (marked with "output"); then the draft is kept aside
    spec = json.loads((work / "chunks.json").read_text())
    if "output" in spec and (work / "chunks.draft.json").exists():
        spec = json.loads((work / "chunks.draft.json").read_text())
    items = [w for w in json.loads((work / "scribe.json").read_text())["words"] if w["type"] != "spacing"]
    return spec, items


def chunk_items(items, c) -> list[int]:
    return [k for k in range(c["i0"], c["i1"] + 1) if items[k]["type"] in ("word", "audio_event")]


def shown(items, ks, pauses=True) -> str:
    """Chunk text as the writer sees it: unsure words marked, long pauses shown inline."""
    out = []
    for n, k in enumerate(ks):
        w = items[k]
        if pauses and n:
            gap = w["start"] - items[ks[n - 1]]["end"]
            if gap >= SHOW_PAUSE:
                out.append(f"‖{gap:.1f}")
        unsure = w["type"] == "word" and w.get("logprob", 0) < UNSURE_LOGPROB
        out.append(f"⟨{w['text']}?⟩" if unsure else w["text"])
    return " ".join(out)


def plain(items, ks) -> str:
    return " ".join(items[k]["text"] for k in ks)


def speakers(spec) -> dict:
    """speaker_0 -> A, speaker_1 -> B, in order of appearance."""
    names = {}
    for c in spec["chunks"]:
        names.setdefault(c.get("speaker"), "ABCDEFGH"[len(names) % 8])
    return names


def batches(n: int, size: int) -> list[tuple[int, int]]:
    return [(lo, min(lo + size, n)) for lo in range(0, n, size)]


def export(work: Path, size: int):
    spec, items = load(work)
    (work / "chunks.draft.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1))
    chunks, who = spec["chunks"], speakers(spec)
    lo_b, target, hi_b = LEVELS[spec.get("level", "intermediate")]
    (work / "primes").mkdir(exist_ok=True)
    for old in list((work / "primes").glob("in-*.md")) + list((work / "primes").glob("out-*.json")):
        old.unlink()

    def line(k, prefix=""):
        c = chunks[k]
        ks = chunk_items(items, c)
        nxt = chunks[k + 1]["i0"] if k + 1 < len(chunks) else None
        after = f"   ‖{items[nxt]['start'] - items[ks[-1]]['end']:.1f} then" if nxt is not None else ""
        return f"{prefix}{k + 1:>4} [{who[c.get('speaker')]}] {c['mode']} {c['syllables']:>2}syl  {shown(items, ks)}{after}"

    plan = batches(len(chunks), size)
    (work / "primes" / "batches.json").write_text(json.dumps(plan))
    for b, (lo, hi) in enumerate(plan):
        before = [line(k, "  ctx") for k in range(max(0, lo - CONTEXT), lo)]
        after = [line(k, "  ctx") for k in range(hi, min(len(chunks), hi + CONTEXT))]
        body = [f"# Batch {b + 1} of {len(plan)}: draft chunks {lo + 1}–{hi}",
                "",
                f"Level: {spec.get('level')}, chunks of {lo_b}–{hi_b} Spanish syllables, about {target} ideal.",
                f"A sentence under {lo_b - 2} syllables is short enough to share a chunk; longer ones get their own.",
                "Follow priming/prompts/primes.md: fix the cuts where they're wrong, then write the primes.",
                f"Answer with primes/out-{b + 1:02d}.json. Its \"es\" texts, joined, must be exactly the words",
                "under Chunks below, in order (leave out the ‖ pause marks and the ⟨ ?⟩ unsure marks).",
                "Each line shows: number, [speaker], draft mode, syllables, the Spanish, and the pause before the next chunk.",
                "Lines marked ctx are context only: don't answer for them, and never use what comes after a chunk in its prime.",
                ""]
        body += (["Context before:"] + before + [""] if before else [])
        body += ["Chunks:"] + [line(k) for k in range(lo, hi)]
        body += ([""] + ["Context after (do not leak):"] + after if after else [])
        (work / "primes" / f"in-{b + 1:02d}.md").write_text("\n".join(body) + "\n")
    print(f"{len(chunks)} draft chunks in {len(plan)} batch(es): {work / 'primes'}/in-01.md …")


def tokens(text: str) -> list[str]:
    out = []
    for t in text.split():
        if MARK.match(t):
            continue
        m = re.fullmatch(r"⟨(.*)\?⟩", t)
        out.append(m.group(1) if m else t)
    return out


SPANISH_HINT = re.compile(r"\b(que|pero|porque|entonces|el|los|las|una|muy|también|está|estoy)\b", re.I)


def align(items, ks: list[int], answers: list[dict], label: str, problems: list) -> list[list[int]] | None:
    """Map each answer's "es" onto the batch's items. Cuts must fall between items, and the words must match."""
    expected = [(k, t) for k in ks for t in items[k]["text"].split()]
    pos, spans = 0, []
    for n, a in enumerate(answers, 1):
        got = tokens(a.get("es") or "")
        if not got:
            problems.append(f"{label} chunk {n}: empty \"es\"")
            return None
        want = [t for _, t in expected[pos: pos + len(got)]]
        if got != want:
            bad = next((i for i, (g, w) in enumerate(zip(got, want)) if g != w), min(len(got), len(want)))
            problems.append(f"{label} chunk {n}: Spanish doesn't match the transcript at word {bad + 1}: "
                            f"wrote {' '.join(got[bad:bad + 4])!r}, transcript has {' '.join(want[bad:bad + 4]) or '(end of batch)'!r}")
            return None
        end = pos + len(got)
        if end < len(expected) and expected[end][0] == expected[end - 1][0]:
            problems.append(f"{label} chunk {n}: cuts inside {items[expected[end][0]]['text']!r}")
            return None
        spans.append(sorted({k for k, _ in expected[pos:end]}))
        pos = end
    if pos < len(expected):
        rest = " ".join(t for _, t in expected[pos: pos + 6])
        problems.append(f"{label}: answer stops early; missing from {rest!r}")
        return None
    return spans


def check_prime(a, es_text, label, problems, warnings):
    mode, prime = a.get("mode"), a.get("prime")
    if mode not in MODES:
        problems.append(f"{label}: mode must be P, N or S, got {mode!r}")
    elif mode == "N" and prime:
        problems.append(f"{label}: mode N must have prime null")
    elif mode in ("P", "S"):
        if not isinstance(prime, str) or not prime.strip():
            problems.append(f"{label}: mode {mode} needs a prime")
            return
        if "\n" in prime or "⟨" in prime or "‖" in prime:
            problems.append(f"{label}: prime has a line break or a mark copied from the input")
        if len(prime) > 2.2 * len(es_text) + 20:
            problems.append(f"{label}: prime is much longer than the Spanish ({len(prime)} vs {len(es_text)} chars)")
        if len(SPANISH_HINT.findall(prime)) >= 2:
            problems.append(f"{label}: prime looks like Spanish: {prime!r}")
        for num in re.findall(r"\d+", prime):
            if num not in es_text:
                warnings.append(f"{label}: number {num} isn't written as digits in the Spanish (check it)")


def apply(work: Path):
    spec, items = load(work)
    draft = spec["chunks"]
    lo_b, _, hi_b = LEVELS[spec.get("level", "intermediate")]
    short = lo_b - 2   # a sentence shorter than this may share a chunk with its neighbour
    plan = json.loads((work / "primes" / "batches.json").read_text())
    problems, warnings, new = [], [], []
    for b, (lo, hi) in enumerate(plan):
        f = work / "primes" / f"out-{b + 1:02d}.json"
        if not f.exists():
            problems.append(f"{f.name} is missing")
            continue
        answers = json.loads(f.read_text())
        ks = [k for c in draft[lo:hi] for k in chunk_items(items, c)]
        spans = align(items, ks, answers, f.name, problems)
        if spans is None:
            continue
        for a, span in zip(answers, spans):
            label = f"{f.name} \"{plain(items, span)[:40]}…\""
            es = plain(items, span)
            check_prime(a, es, label, problems, warnings)
            words = [items[k] for k in span if items[k]["type"] == "word"]
            syl = sum(syllables(w["text"]) for w in words)
            if a.get("mode") != "N" and syl > hi_b:
                warnings.append(f"{label}: {syl} syllables, over the level's {hi_b}")
            for j, w in enumerate(words[:-1]):   # a sentence end inside, with both sides long enough to stand alone
                if re.search(r"[.?!][\"»”]?$", w["text"]):
                    left = sum(syllables(x["text"]) for x in words[:j + 1])
                    if left >= short and syl - left >= short:
                        warnings.append(f"{label}: two sentences that could each stand alone; cut after {w['text']!r}?")
            spk = Counter(w.get("speaker_id") for w in words).most_common(1)
            new.append({"i0": span[0], "i1": span[-1], "mode": a.get("mode"), "text": es, "syllables": syl,
                        "speaker": spk[0][0] if spk else None,
                        "prime": (a.get("prime") or "").strip() or None})
    for w in warnings:
        print("  note: " + w)
    if problems:
        print("Not applied. Fix these and run apply again:")
        for p in problems:
            print("  - " + p)
        raise SystemExit(1)
    moved = sum(1 for c in new if not any(c["i0"] == d["i0"] and c["i1"] == d["i1"] for d in draft))
    out = dict(spec, chunks=new, output="episode")
    (work / "chunks.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    primed = [c["prime"] for c in new if c["prime"]]
    print(f"applied: {len(new)} chunks ({len(draft)} in the draft, {moved} re-cut), {len(primed)} primes, "
          f"{len(new) - len(primed)} Spanish-only; {sum(len(p) for p in primed)} characters to voice")


def check(work: Path):
    spec = json.loads((work / "chunks.json").read_text())
    ep = json.loads((work / "episode.json").read_text())
    n, problems = len(spec["chunks"]), []
    if not (ep.get("summary_en") or "").strip():
        problems.append("summary_en is empty")
    ch = ep.get("chapters") or []
    if not ch:
        problems.append("no chapters")
    elif ch[0].get("chunk") != 1:
        problems.append("the first chapter must start at chunk 1")
    starts = [c.get("chunk") for c in ch]
    if any(not isinstance(s, int) or not 1 <= s <= n for s in starts) or starts != sorted(set(starts)):
        problems.append(f"chapter chunks must be increasing numbers within 1–{n}: {starts}")
    if any(not (c.get("title") or "").strip() for c in ch):
        problems.append("a chapter has no title")
    print("episode.json OK" if not problems else "episode.json problems:\n  - " + "\n  - ".join(problems))
    if problems:
        raise SystemExit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["export", "apply", "check"])
    ap.add_argument("work", type=Path)
    ap.add_argument("--batch", type=int, default=60)
    a = ap.parse_args()
    {"export": lambda: export(a.work, a.batch), "apply": lambda: apply(a.work), "check": lambda: check(a.work)}[a.cmd]()
