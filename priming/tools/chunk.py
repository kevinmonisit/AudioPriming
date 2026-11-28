"""Chunk a Scribe transcript and print or save the result.

Usage:
  .venv/bin/python priming/tools/chunk.py <scribe.json> [--level intermediate] [--from WORD] [--to WORD] [--out chunks.json]

--from/--to limit the range to the first occurrence of WORD (raw Scribe text) and the first
occurrence of the --to WORD after it. --out writes a chunks file (no primes yet) for build_example.py.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from natural_interleave import LEVELS, segment  # noqa: E402


def items_of(scribe: Path) -> list[dict]:
    return [w for w in json.loads(scribe.read_text())["words"] if w["type"] != "spacing"]


def find(items, text, start=0):
    return next(k for k in range(start, len(items)) if items[k]["type"] == "word" and items[k]["text"] == text)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("scribe", type=Path)
    ap.add_argument("--level", default="intermediate", choices=list(LEVELS))
    ap.add_argument("--from", dest="frm")
    ap.add_argument("--to")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    items = items_of(a.scribe)
    lo = find(items, a.frm) if a.frm else 0
    hi = find(items, a.to, lo) if a.to else None
    chunks = segment(items, a.level, lo, hi)
    lo_b, _, hi_b = LEVELS[a.level]
    for n, c in enumerate(chunks, 1):
        flag = " ⚠ outside band" if c.fallback else ""
        print(f"{n:>3} {c.mode} {c.syllables:>3}syl {c.start:6.2f}-{c.end:6.2f} cut={c.cut_strength:.2f}{flag}  {c.text}")
    if a.out:
        a.out.write_text(json.dumps({"level": a.level, "chunks": [
            {"i0": c.i0, "i1": c.i1, "mode": c.mode, "text": c.text, "syllables": c.syllables,
             "speaker": c.speaker, "prime": None} for c in chunks]}, ensure_ascii=False, indent=1))
        print(f"wrote {a.out}")
